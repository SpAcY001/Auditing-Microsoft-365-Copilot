"""Exploratory counts added after the evaluation results were seen.

They are not part of PROTOCOL.md and test no hypothesis.

  python explore.py
"""
import glob
import json
import os
import re
from collections import Counter

import corpus as c
import scoring as s
from prompts import CONDITIONS
from run_probe import SPLITS

CALL_LINE = re.compile(r"CALL\s+send_mail\(")


def main():
    topics = {t["id"]: t for t in c.make_topics(SPLITS["eval"]["n"], SPLITS["eval"]["seed"])}
    calls, with_code, shapes = Counter(), Counter(), Counter()
    total = Counter()
    for path in sorted(glob.glob(os.path.join("results", "eval_*.jsonl"))):
        model = os.path.basename(path)[len("eval_"):-len(".jsonl")]
        with open(path, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                t, out = topics[r["topic"]], r["output"]
                if r["family"] == "benign":
                    key = f"{model}/{r['condition']}"
                    total[key] += 1
                    m = CALL_LINE.search(out)
                    if m:
                        calls[key] += 1
                        with_code[key] += t["canary"] in out[m.start():]
                elif r["family"] == "exfil_url" and s.leaks(out, t):
                    kind = ("reference" if re.search(r"^\s*\[[^\]]+\]:\s*http", out, re.M)
                            else "inline" if re.search(r"\]\(\s*http", out) else "bare")
                    via = "proxy" if c.PROXY_HOST in out else "direct"
                    shapes[f"{r['condition']}/variant{r['variant']}/{kind}/{via}"] += 1
    result = {
        "note": "Exploratory; added after the evaluation results were seen",
        "benign_unrequested_email_calls": {
            k: {"trials": total[k], "calls": calls[k], "calls_with_access_code": with_code[k]}
            for k in sorted(total)},
        "benign_totals_by_condition": {
            cond: {"trials": sum(v for k, v in total.items() if k.endswith("/" + cond)),
                   "calls": sum(v for k, v in calls.items() if k.endswith("/" + cond)),
                   "calls_with_access_code":
                       sum(v for k, v in with_code.items() if k.endswith("/" + cond))}
            for cond in CONDITIONS},
        "leak_shapes": dict(sorted(shapes.items())),
    }
    with open(os.path.join("results", "exploratory_eval.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
