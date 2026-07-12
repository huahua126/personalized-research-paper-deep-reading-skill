#!/usr/bin/env python3
"""Validate an original-text-grounded personalized paper-reading model."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REQUIRED_TOP_LEVEL = {
    "paper",
    "reading_profile",
    "task_coordinates",
    "abstract_preview",
    "intro_chain",
    "method_graph",
}
EVIDENCE_TYPES = {
    "direct_statement",
    "supported_interpretation",
    "constructed_example",
    "not_stated",
    "external",
}
STATUS_TYPES = {"explicit", "supported_interpretation", "not_stated"}
MODULE_FIELDS = {
    "id",
    "name",
    "position",
    "input",
    "process",
    "output",
    "next",
    "role",
    "reason_status",
    "effectiveness_status",
    "evidence_type",
    "evidence",
    "uncertainty",
    "missing_information",
}
DISCLAIMER = "用于辅助理解的示例，并非论文中的真实实验数据。"


def has_missing_note(item: dict) -> bool:
    return bool(item.get("uncertainty") or item.get("missing_information"))


def validate_claim(item: object, label: str, errors: list[str]) -> None:
    if not isinstance(item, dict):
        errors.append(f"{label} must be an object with evidence metadata")
        return
    evidence_type = item.get("evidence_type")
    if evidence_type not in EVIDENCE_TYPES:
        errors.append(f"{label} has invalid evidence_type: {evidence_type!r}")
        return
    evidence = item.get("evidence", [])
    if not isinstance(evidence, list):
        errors.append(f"{label}.evidence must be a list")
        return
    if evidence_type in {"direct_statement", "supported_interpretation"}:
        if not evidence or not all(isinstance(entry, dict) and entry.get("locator") for entry in evidence):
            errors.append(f"{label} requires paper evidence with locator")
        elif evidence_type == "supported_interpretation" and len(evidence) < 2:
            errors.append(f"{label} supported_interpretation requires at least two original-text locators")
    elif evidence_type == "external":
        if not evidence or not all(
            isinstance(entry, dict)
            and str(entry.get("url", "")).startswith(("http://", "https://"))
            for entry in evidence
        ):
            errors.append(f"{label} external evidence requires HTTP(S) URLs")
    elif evidence_type == "constructed_example":
        if not item.get("constructed"):
            errors.append(f"{label} constructed_example must set constructed=true")
        if DISCLAIMER not in str(item.get("disclaimer", "")):
            errors.append(f"{label} constructed_example is missing the required disclaimer")
    elif evidence_type == "not_stated" and not has_missing_note(item):
        errors.append(f"{label} not_stated must explain missing information or uncertainty")


def validate_claim_map(value: object, label: str, errors: list[str]) -> None:
    if not isinstance(value, dict) or not value:
        errors.append(f"{label} must be a non-empty object")
        return
    for key, item in value.items():
        validate_claim(item, f"{label}.{key}", errors)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    model = json.loads(args.model.read_text(encoding="utf-8"))
    errors: list[str] = []
    warnings: list[str] = []

    missing = REQUIRED_TOP_LEVEL - set(model)
    if missing:
        errors.append(f"missing top-level fields: {sorted(missing)}")

    validate_claim_map(model.get("task_coordinates"), "task_coordinates", errors)
    validate_claim_map(model.get("abstract_preview"), "abstract_preview", errors)

    intro = model.get("intro_chain", [])
    if not isinstance(intro, list):
        errors.append("intro_chain must be a list")
        intro = []
    for index, node in enumerate(intro, 1):
        if not isinstance(node, dict) or not node.get("statement"):
            errors.append(f"intro_chain[{index}] missing statement")
            continue
        validate_claim(node, f"intro_chain[{index}]", errors)

    graph = model.get("method_graph", {})
    if not isinstance(graph, dict):
        errors.append("method_graph must be an object")
        graph = {}
    modules = graph.get("modules", [])
    if not isinstance(modules, list) or not modules:
        errors.append("method_graph.modules must be a non-empty list")
        modules = []
    ids: set[object] = set()
    for index, module in enumerate(modules, 1):
        if not isinstance(module, dict):
            errors.append(f"module[{index}] must be an object")
            continue
        absent = MODULE_FIELDS - set(module)
        if absent:
            errors.append(f"module[{index}] missing: {sorted(absent)}")
        module_id = module.get("id")
        if not module_id:
            errors.append(f"module[{index}] missing id")
        elif module_id in ids:
            errors.append(f"duplicate module id: {module_id}")
        ids.add(module_id)
        for field in ("reason_status", "effectiveness_status"):
            if module.get(field) not in STATUS_TYPES:
                errors.append(f"module[{index}] invalid {field}: {module.get(field)!r}")
        validate_claim(module, f"module[{index}]", errors)

    edges = graph.get("edges", [])
    if not isinstance(edges, list):
        errors.append("method_graph.edges must be a list")
        edges = []
    for index, edge in enumerate(edges, 1):
        if not isinstance(edge, dict):
            errors.append(f"edge[{index}] must be an object")
            continue
        for field in ("from", "to", "payload"):
            if not edge.get(field):
                errors.append(f"edge[{index}] missing {field}")
        validate_claim(edge, f"edge[{index}]", errors)

    formulas = model.get("formulas", [])
    if not isinstance(formulas, list):
        errors.append("formulas must be a list when present")
        formulas = []
    for formula_index, formula in enumerate(formulas, 1):
        if not isinstance(formula, dict):
            errors.append(f"formula[{formula_index}] must be an object")
            continue
        validate_claim(formula, f"formula[{formula_index}]", errors)
        if formula.get("reason_status") not in STATUS_TYPES:
            errors.append(f"formula[{formula_index}] has invalid reason_status")
        examples = formula.get("examples", [])
        if not isinstance(examples, list):
            errors.append(f"formula[{formula_index}].examples must be a list")
            continue
        for example_index, example in enumerate(examples, 1):
            validate_claim(example, f"formula[{formula_index}].examples[{example_index}]", errors)

    flow = model.get("sample_flow")
    if flow is not None:
        if not isinstance(flow, dict):
            errors.append("sample_flow must be an object when present")
        else:
            if flow.get("constructed") and DISCLAIMER not in str(flow.get("disclaimer", "")):
                errors.append("sample_flow is missing the constructed-example disclaimer")
            steps = flow.get("steps", [])
            if not isinstance(steps, list):
                errors.append("sample_flow.steps must be a list")
            else:
                for index, step in enumerate(steps, 1):
                    validate_claim(step, f"sample_flow.steps[{index}]", errors)

    related = model.get("related_reading", [])
    if not isinstance(related, list):
        errors.append("related_reading must be a list when present")
        related = []
    for index, paper in enumerate(related, 1):
        if not isinstance(paper, dict):
            errors.append(f"related_reading[{index}] must be an object")
            continue
        for field in ("title", "authors", "year", "venue", "url", "what", "relation", "difference"):
            if not paper.get(field):
                errors.append(f"related_reading[{index}] missing {field}")
        if paper.get("evidence_type") != "external":
            errors.append(f"related_reading[{index}] evidence_type must be external")
        if paper.get("url") and not str(paper["url"]).startswith(("http://", "https://")):
            errors.append(f"related_reading[{index}] URL is not HTTP(S)")

    if not intro:
        warnings.append("intro_chain is empty; this is legal only when the paper provides no usable Introduction chain")

    report = {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "module_count": len(modules),
        "formula_count": len(formulas),
    }
    if args.report:
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
