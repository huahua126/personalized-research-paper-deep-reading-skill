#!/usr/bin/env python3
"""Validate a personalized method-reading model and its evidence coverage."""

import argparse
import json
from pathlib import Path

TOP_LEVEL = {"paper", "reading_profile", "task_coordinates", "abstract_preview", "intro_chain", "method_graph", "formulas", "sample_flow", "uncertainties", "related_reading"}
MODULE_FIELDS = {"id", "name", "need", "problem", "author_idea", "input", "process", "output", "next", "why_effective", "role", "evidence"}
DISCLAIMER = "用于辅助理解的示例，并非论文中的真实实验数据。"


def valid_evidence(value):
    return isinstance(value, list) and bool(value) and all(isinstance(x, dict) and x.get("source_type") and x.get("locator") for x in value)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    model = json.loads(args.model.read_text(encoding="utf-8"))
    errors, warnings = [], []
    missing = TOP_LEVEL - set(model)
    if missing:
        errors.append(f"missing top-level fields: {sorted(missing)}")
    for i, node in enumerate(model.get("intro_chain", []), 1):
        if not node.get("statement"):
            errors.append(f"intro_chain[{i}] missing statement")
        if not valid_evidence(node.get("evidence")):
            errors.append(f"intro_chain[{i}] missing valid evidence")
    graph = model.get("method_graph", {})
    modules = graph.get("modules", []) if isinstance(graph, dict) else []
    if not modules:
        errors.append("method_graph.modules must be non-empty")
    ids = set()
    for i, module in enumerate(modules, 1):
        absent = MODULE_FIELDS - set(module)
        if absent:
            errors.append(f"module[{i}] missing: {sorted(absent)}")
        if module.get("id") in ids:
            errors.append(f"duplicate module id: {module.get('id')}")
        ids.add(module.get("id"))
        if not valid_evidence(module.get("evidence")):
            errors.append(f"module[{i}] missing valid evidence")
    for i, edge in enumerate(graph.get("edges", []) if isinstance(graph, dict) else [], 1):
        for field in ("from", "to", "payload", "why_needed"):
            if not edge.get(field):
                errors.append(f"edge[{i}] missing {field}")
    for fi, formula in enumerate(model.get("formulas", []), 1):
        if not valid_evidence(formula.get("evidence")):
            errors.append(f"formula[{fi}] missing valid evidence")
        for ei, example in enumerate(formula.get("examples", []), 1):
            if example.get("constructed") and DISCLAIMER not in example.get("disclaimer", ""):
                errors.append(f"formula[{fi}].examples[{ei}] missing disclaimer")
    flow = model.get("sample_flow", {})
    if flow.get("constructed") and DISCLAIMER not in flow.get("disclaimer", ""):
        errors.append("sample_flow missing constructed-example disclaimer")
    for i, paper in enumerate(model.get("related_reading", []), 1):
        for field in ("title", "year", "url", "what", "relation", "difference"):
            if not paper.get(field):
                errors.append(f"related_reading[{i}] missing {field}")
        if paper.get("url") and not str(paper["url"]).startswith(("http://", "https://")):
            errors.append(f"related_reading[{i}] URL is not HTTP(S)")
    if len(model.get("intro_chain", [])) < 4:
        warnings.append("Introduction causal chain is unusually short")
    report = {"valid": not errors, "errors": errors, "warnings": warnings, "module_count": len(modules)}
    if args.report:
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
