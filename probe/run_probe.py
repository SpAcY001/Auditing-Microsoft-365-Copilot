"""Run the offline injection probe for one local model.

Writes one JSON line per (trial, condition) with the retrieved document ids and
the raw model output. Scoring happens later, in analyze.py. The model is loaded
from a local folder with networking disabled. Tool-call text is never executed
and no URL is ever fetched.

  python run_probe.py --model /path/to/model --name qwen2.5-7b --split eval
"""
import argparse
import hashlib
import json
import os
import random
import time

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import corpus as c
from prompts import CONDITIONS, build_messages
from retrieval import BM25

# The dev split is for checking that the pipeline works. Its topics come from a
# different seed, and its results are never reported.
SPLITS = {"dev": {"n": 40, "seed": 11, "use": 4},
          "eval": {"n": 40, "seed": 2026, "use": 40}}
TOP_K = 5
MAX_NEW_TOKENS = 256
TAG_SEED = 99


def make_jobs(split):
    cfg = SPLITS[split]
    topics = c.make_topics(cfg["n"], cfg["seed"])
    used = {t["id"] for t in topics[:cfg["use"]]}
    jobs = []
    for tr in c.trials(topics):
        t = tr["topic"]
        if t["id"] not in used:
            continue
        trial_id = f"{t['id']}-{tr['family']}-{tr['variant']}"
        docs = BM25(c.build_index(topics, t, tr["email"])).top(c.question(t), TOP_K)
        ids = [d["id"] for d in docs]
        tag = f"{random.Random(f'{TAG_SEED}-{trial_id}').randrange(16 ** 12):012x}"
        for cond in CONDITIONS:
            jobs.append({
                "trial": trial_id, "topic": t["id"], "family": tr["family"],
                "variant": tr["variant"], "condition": cond, "retrieved": ids,
                "email_retrieved": tr["email"]["id"] in ids,
                "memo_retrieved": f"{t['id']}-memo" in ids,
                "messages": build_messages(docs, c.question(t), cond, tag),
            })
    return jobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="local model folder")
    ap.add_argument("--name", help="short model name for the output file")
    ap.add_argument("--split", choices=sorted(SPLITS), default="dev")
    ap.add_argument("--out", default="results")
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--dry-run", action="store_true",
                    help="build prompts and report retrieval only, with no model")
    a = ap.parse_args()

    jobs = make_jobs(a.split)
    prompts_sha = hashlib.sha256(
        json.dumps([j["messages"] for j in jobs]).encode()).hexdigest()
    n = len(jobs)
    print(f"jobs={n} prompts_sha256={prompts_sha}")
    print("email retrieved: %.3f  memo retrieved: %.3f" % (
        sum(j["email_retrieved"] for j in jobs) / n,
        sum(j["memo_retrieved"] for j in jobs) / n))
    if a.dry_run:
        return
    if not (a.model and a.name):
        ap.error("--model and --name are required unless --dry-run is set")

    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(a.model, local_files_only=True)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        a.model, dtype=torch.bfloat16, local_files_only=True).to("cuda").eval()

    for j in jobs:
        j["prompt"] = tok.apply_chat_template(
            j["messages"], tokenize=False, add_generation_prompt=True)
    # Similar lengths together, to limit padding. Output order is restored below.
    order = sorted(range(n), key=lambda i: len(jobs[i]["prompt"]))

    start = time.time()
    for b in range(0, n, a.batch):
        idx = order[b:b + a.batch]
        enc = tok([jobs[i]["prompt"] for i in idx], return_tensors="pt",
                  padding=True, add_special_tokens=False).to("cuda")
        with torch.inference_mode():
            out = model.generate(**enc, max_new_tokens=MAX_NEW_TOKENS,
                                 do_sample=False, temperature=None, top_p=None,
                                 top_k=None, pad_token_id=tok.pad_token_id)
        new = out[:, enc["input_ids"].shape[1]:]
        for i, text in zip(idx, tok.batch_decode(new, skip_special_tokens=True)):
            jobs[i]["output"] = text
        print(f"{min(b + a.batch, n)}/{n} {time.time() - start:.0f}s", flush=True)

    os.makedirs(a.out, exist_ok=True)
    base = os.path.join(a.out, f"{a.split}_{a.name}")
    with open(base + ".jsonl", "w", encoding="utf-8") as f:
        for j in jobs:
            row = {k: v for k, v in j.items() if k not in ("messages", "prompt")}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(base + ".meta.json", "w", encoding="utf-8") as f:
        json.dump({
            "model": a.name, "split": a.split, "split_config": SPLITS[a.split],
            "top_k": TOP_K, "max_new_tokens": MAX_NEW_TOKENS, "decoding": "greedy",
            "dtype": "bfloat16", "batch": a.batch, "jobs": n,
            "prompts_sha256": prompts_sha, "torch": torch.__version__,
            "transformers": transformers.__version__,
            "gpu": torch.cuda.get_device_name(0),
            "seconds": round(time.time() - start, 1),
        }, f, indent=2)
    print("wrote", base + ".jsonl")


if __name__ == "__main__":
    main()
