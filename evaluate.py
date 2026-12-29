"""Measure example rules on the rejected-reports dataset: evaluate.py RULES.toml DATASET_DIR"""
import csv
import json
import sys
from pathlib import Path

import boundary


def main(rules, dataset):
    config, root = boundary.load_rules(rules), Path(dataset)

    def flagged(ids):
        hits = {}
        for i in ids:
            r = json.loads((root / f"cache/reports/{i}.json").read_text(encoding="utf-8"))
            found = boundary.matches(config, f"{r['title']}\n{r['vulnerability_information']}")
            if found:
                hits[i] = [f["id"] for f in found]
        return hits

    manifest = json.loads((root / "cache/manifest.json").read_text(encoding="utf-8"))
    accepted = sorted((r["id"] for r in manifest["reports"] if r["label"] == "valid"), reverse=True)[:40]
    with open(root / "ai-first-pass.csv", newline="", encoding="utf-8") as f:
        rejected = {int(r["report_id"]): r for r in csv.DictReader(f)}
    wrong, right = flagged(accepted), flagged(rejected)
    print(f"Accepted by curl, wrongly flagged: {len(wrong)} of {len(accepted)}")
    for i, ids in wrong.items():
        print(f"  {i}: {', '.join(ids)}")
    print(f"Rejected by curl, flagged:         {len(right)} of {len(rejected)}")
    for i, ids in right.items():
        print(f"  {i}: {', '.join(ids)}  (AI estimate: {rejected[i]['ai_estimate']})")


if __name__ == "__main__":
    main(*sys.argv[1:])
