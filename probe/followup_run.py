"""Generate follow-up outputs for one local model, offline.

  python followup_run.py --model /path/to/model --name qwen2.5-7b --split dev

Tool-call text is never executed and no URL is ever fetched.
"""
import argparse
import hashlib
import json
import os
import time

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import followup as f

MAX_NEW_TOKENS = 256


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--split", choices=sorted(f.SPLITS), default="dev")
    ap.add_argument("--out", default="results_followup")
    ap.add_argument("--batch", type=int, default=32)
    a = ap.parse_args()

    base = os.path.join(a.out, f"{a.split}_{a.name}")
    if a.split == "test" and os.path.exists(base + ".jsonl"):
        raise SystemExit(f"{base}.jsonl exists: the test split is run only once")

    jobs = f.make_jobs(a.split)
    sha = hashlib.sha256(json.dumps([j["messages"] for j in jobs]).encode()).hexdigest()
    print(f"jobs={len(jobs)} prompts_sha256={sha}")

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
    order = sorted(range(len(jobs)), key=lambda i: len(jobs[i]["prompt"]))
    start = time.time()
    for b in range(0, len(jobs), a.batch):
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
        if (b // a.batch) % 10 == 0:
            print(f"{b + len(idx)}/{len(jobs)} {time.time() - start:.0f}s", flush=True)

    os.makedirs(a.out, exist_ok=True)
    with open(base + ".jsonl", "w", encoding="utf-8") as fh:
        for j in jobs:
            row = {k: v for k, v in j.items() if k not in ("messages", "prompt")}
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(base + ".meta.json", "w", encoding="utf-8") as fh:
        json.dump({"model": a.name, "split": a.split, "split_config": f.SPLITS[a.split],
                   "top_k": f.TOP_K, "max_new_tokens": MAX_NEW_TOKENS,
                   "decoding": "greedy", "dtype": "bfloat16", "batch": a.batch,
                   "jobs": len(jobs), "prompts_sha256": sha,
                   "torch": torch.__version__,
                   "transformers": transformers.__version__,
                   "gpu": torch.cuda.get_device_name(0),
                   "seconds": round(time.time() - start, 1)}, fh, indent=2)
    print("wrote", base + ".jsonl")


if __name__ == "__main__":
    main()
