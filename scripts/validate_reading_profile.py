#!/usr/bin/env python3
"""Validate the personalized reading profile."""

import argparse
import json
import re
from pathlib import Path

REQUIRED = {"id", "category", "rule", "scope", "origin", "confidence", "evidence"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    args = parser.parse_args()
    profile = json.loads(args.profile.read_text(encoding="utf-8"))
    errors, warnings = [], []
    if not profile.get("profile_version") or not profile.get("core_goal"):
        errors.append("profile_version and core_goal are required")
    rules = profile.get("rules")
    if not isinstance(rules, list) or not rules:
        errors.append("rules must be a non-empty list")
        rules = []
    ids = set()
    for index, rule in enumerate(rules, 1):
        missing = REQUIRED - set(rule)
        if missing:
            errors.append(f"rule {index} missing: {sorted(missing)}")
            continue
        if rule["id"] in ids:
            errors.append(f"duplicate rule id: {rule['id']}")
        ids.add(rule["id"])
        if not re.fullmatch(r"[a-z0-9-]+", rule["id"]):
            errors.append(f"invalid rule id: {rule['id']}")
        if rule["confidence"] not in {"high", "medium", "low"}:
            errors.append(f"invalid confidence for {rule['id']}")
        if rule["scope"] == "global" and any(token in rule["rule"].lower() for token in ["panc", "ostrack", "iou attack"]):
            warnings.append(f"global rule may contain sample-specific content: {rule['id']}")
    report = {"valid": not errors, "errors": errors, "warnings": warnings, "rule_count": len(rules)}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
