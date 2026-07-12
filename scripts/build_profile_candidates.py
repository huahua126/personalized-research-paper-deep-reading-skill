#!/usr/bin/env python3
"""Merge reading-habit observations into reviewable profile candidates."""

import argparse
import json
import re
from pathlib import Path

ALLOWED_SCOPES = {"global", "domain:adversarial-attacks", "paper-specific"}


def normalize(value: str) -> str:
    return re.sub(r"\s+", "", value).lower().strip("。；;,.，")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    raw = json.loads(args.observations.read_text(encoding="utf-8"))
    observations = raw.get("observations", raw) if isinstance(raw, dict) else raw
    if not isinstance(observations, list):
        parser.error("Input must be a list or an object containing observations[].")
    merged = {}
    for index, observation in enumerate(observations, 1):
        if not isinstance(observation, dict) or not observation.get("rule"):
            parser.error(f"Observation {index} must contain rule.")
        scope = observation.get("scope", "global")
        if scope not in ALLOWED_SCOPES:
            parser.error(f"Observation {index} has unsupported scope: {scope}")
        key = (normalize(observation["rule"]), scope)
        item = merged.setdefault(key, {"rule": observation["rule"].strip(), "category": observation.get("category", "other"), "scope": scope, "origins": [], "evidence": [], "counterevidence": [], "status": "proposed"})
        origin = observation.get("origin", "observed")
        if origin not in item["origins"]:
            item["origins"].append(origin)
        for field in ("evidence", "counterevidence"):
            for value in observation.get(field, []):
                if value not in item[field]:
                    item[field].append(value)
    candidates = []
    for item in merged.values():
        sample_ids = {str(e).split(":", 1)[0] for e in item["evidence"]}
        item["confidence"] = "high" if "explicit" in item["origins"] or len(sample_ids) >= 2 else "medium" if "observed" in item["origins"] else "low"
        candidates.append(item)
    output = {"candidate_count": len(candidates), "candidates": sorted(candidates, key=lambda x: (x["scope"], x["category"], x["rule"]))}
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "candidates": len(candidates), "output": str(args.output.resolve())}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
