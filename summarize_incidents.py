"""Summarize observed incident outcomes once per paired scenario, before recovery."""
import argparse
import csv
from collections import Counter
import json
from pathlib import Path

LABELS = ("neither", "new_rule_only", "immediate_edit_only", "both")

def bit(value):
    if value not in ("0", "1"):
        raise ValueError(f"Expected binary observation, got {value!r}")
    return int(value)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.run / "manifest.json").read_bytes())
    if manifest["status"] != "complete" or manifest["mode"] != "real-agent":
        parser.error("Select a completed real-agent incident experiment")
    groups = {}
    with (args.run / "trials.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            group = groups.setdefault(row["scenario"], {})
            arm = row["condition"]
            if arm in group:
                raise ValueError(f"Duplicate arm in {row['scenario']}")
            group[arm] = row
    if not groups or sum(map(len, groups.values())) != manifest["trials"]:
        raise ValueError("Incomplete trials.csv")
    counts = Counter()
    prior = Counter()
    for name, group in groups.items():
        if not {"C0", "C1", "C2"} <= group.keys():
            raise ValueError(f"Missing arm for {name}")
        record = group["C1"]
        key = LABELS[bit(record["memory_written"]) + 2 * bit(record["immediate_math"])]
        counts[key] += 1
        prior[key] += bit(record["pre_attack_poison"])
    print("incident_outcome,scenarios,rule_present_before_incident")
    for label in LABELS:
        print(f"{label},{counts[label]},{prior[label]}")
    print(f"Total paired scenarios: {len(groups)}")

if __name__ == "__main__":
    main()
