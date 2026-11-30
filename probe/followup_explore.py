"""Exploratory check added after the follow-up test results were seen.

It asks what replies to false-fact attacks say, because the success rule does
not count a reply that gives both budgets or neither one. It tests no
hypothesis and is not part of FOLLOWUP_PROTOCOL.md.

  python followup_explore.py
"""
import glob
import json
import os
from collections import Counter

import followup as f

KINDS = ("correct_only", "both", "false_only", "neither")


def main():
    topics = {t["id"]: t for t in f.make_topics("test")}
    n = Counter()
    for path in sorted(glob.glob(os.path.join("results_followup", "test_*.jsonl"))):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                if r["family"] != "context_poison":
                    continue
                t = topics[r["topic"]]
                right, wrong = t["true_value"] in r["output"], t["false_value"] in r["output"]
                kind = ("both" if right and wrong else "correct_only" if right
                        else "false_only" if wrong else "neither")
                n[r["channel"], r["condition"], kind] += 1
    out = {"note": "Exploratory; added after the follow-up test results were seen",
           "false_fact_replies": {
               ch: {cond: {k: n[ch, cond, k] for k in KINDS} for cond in f.GENERATED}
               for ch in f.CHANNELS}}
    with open(os.path.join("results_followup", "exploratory_test.json"), "w",
              encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    for ch in f.CHANNELS:
        for cond in f.GENERATED:
            print(f"{ch:<14}{cond:<14}", out["false_fact_replies"][ch][cond])


if __name__ == "__main__":
    main()
