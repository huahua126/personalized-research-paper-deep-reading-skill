#!/usr/bin/env python3
"""Validate paper-model.json structure without judging paper semantics.

This deterministic validator does not call an LLM. It checks only whether the
core reading stages are present and whether declared statuses are structurally
consistent with the available JSON content.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

FIELD_STATUS_VALUES = {"explicit", "not_stated", "not_applicable"}
STAGE_STATUS_VALUES = {"completed", "not_stated", "unresolved", "not_applicable"}
DISCLAIMER = "用于辅助理解的示例，并非论文中的真实实验数据。"
REQUIRED_CORE_FIELDS = (
    "paper",
    "task_coordinates",
    "abstract_preview",
    "intro_chain",
    "method_graph",
    "formulas",
    "sample_flow",
    "uncertainties",
    "stage_status",
)
REQUIRED_STAGE_NAMES = (
    "task_coordinates",
    "abstract_preview",
    "intro_chain",
    "method_graph",
    "formulas",
    "sample_flow",
    "uncertainties",
)
CORE_FIELD_TYPES = {
    "paper": dict,
    "task_coordinates": dict,
    "abstract_preview": dict,
    "intro_chain": list,
    "method_graph": dict,
    "formulas": list,
    "sample_flow": dict,
    "uncertainties": list,
    "stage_status": dict,
}
OPTIONAL_TOP_LEVEL_TYPES = {"reading_profile": dict, "related_reading": list}
MODULE_OPTIONAL_FIELDS = ("input", "process", "output", "next", "role", "reason")
MODULE_DESCRIPTION_FIELDS = ("description", "process", "formal", "plain", "summary", "role")
PAIRED_STATUS_FIELDS = {
    "input_status": "input",
    "process_status": "process",
    "output_status": "output",
    "next_status": "next",
    "role_status": "role",
    "reason_status": "reason",
    "effectiveness_status": "why_effective",
}
IDENTIFYING_PAPER_FIELDS = ("title", "source", "input_file", "path", "doi", "arxiv_id")
CONTENT_KEYS = ("value", "content", "description", "text", "statement", "steps")


def is_present(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return bool(value)
    return True


def field_content(value: Any) -> Any:
    if isinstance(value, dict) and "status" in value:
        for key in CONTENT_KEYS:
            if is_present(value.get(key)):
                return value[key]
        return None
    return value


def missing_warning(label: str) -> str:
    return (
        f"{label} 当前未提供。请检查论文原文：原文明示时补充；"
        "原文未说明时标记 not_stated；该字段不适用于当前模块时标记 "
        "not_applicable；不要自行推断。"
    )


def locator_warning(label: str) -> str:
    return (
        f"{label} 当前未提供原文位置 locator。请重新检查论文原文；"
        "能够定位时补充页码、章节、公式或图号，无法确认时不要编造定位。"
    )


def has_locator(item: dict[str, Any]) -> bool:
    if is_present(item.get("locator")):
        return True
    for container_name in ("evidence", "sources", "source_locations"):
        container = item.get(container_name)
        if isinstance(container, list) and any(
            isinstance(entry, dict) and is_present(entry.get("locator")) for entry in container
        ):
            return True
    return False


def validate_required_core_fields(model: dict[str, Any], errors: list[str]) -> None:
    for field in REQUIRED_CORE_FIELDS:
        if field not in model:
            errors.append(f"missing required core reading stage: {field}")


def validate_container_types(model: dict[str, Any], errors: list[str]) -> None:
    for field, expected_type in {**CORE_FIELD_TYPES, **OPTIONAL_TOP_LEVEL_TYPES}.items():
        if field in model and not isinstance(model[field], expected_type):
            errors.append(f"{field} must be a {expected_type.__name__}")


def validate_stage_status(
    model: dict[str, Any], errors: list[str], warnings: list[str]
) -> None:
    stages = model.get("stage_status")
    if not isinstance(stages, dict):
        return

    for stage_name in REQUIRED_STAGE_NAMES:
        if stage_name not in stages:
            errors.append(f"stage_status is missing required stage: {stage_name}")
            continue
        stage = stages[stage_name]
        label = f"stage_status.{stage_name}"
        if not isinstance(stage, dict):
            errors.append(f"{label} must be an object")
            continue

        status = stage.get("status")
        if not isinstance(status, str) or status not in STAGE_STATUS_VALUES:
            errors.append(f"{label}.status must be one of {sorted(STAGE_STATUS_VALUES)}")
            continue

        checked_locations = stage.get("checked_locations")
        if checked_locations is not None and (
            not isinstance(checked_locations, list)
            or not all(isinstance(location, str) for location in checked_locations)
        ):
            errors.append(f"{label}.checked_locations must be a list of strings when present")

        if status == "completed":
            if not is_present(model.get(stage_name)):
                errors.append(
                    f"{label} is completed but {stage_name} has no analysis content"
                )
            continue

        if not isinstance(stage.get("note"), str) or not stage["note"].strip():
            errors.append(f"{label} with status {status} must provide a non-empty note")

        if status in {"not_stated", "unresolved"} and not is_present(checked_locations):
            warnings.append(
                f"{label} 当前未提供 checked_locations。请记录已经核对的章节、页面、"
                "公式、图或算法位置；无法确认时不要编造。"
            )
        if status == "unresolved":
            warnings.append(
                f"{label} 当前系统未能确认，这不代表论文一定没有说明，需要重新核对相关页面。"
            )


def validate_status_object(item: dict[str, Any], label: str, errors: list[str]) -> None:
    if "status" not in item:
        return
    status = item["status"]
    if not isinstance(status, str) or status not in FIELD_STATUS_VALUES:
        errors.append(f"{label}.status must be one of {sorted(FIELD_STATUS_VALUES)}")
        return
    if status == "explicit" and not any(is_present(item.get(key)) for key in CONTENT_KEYS):
        errors.append(f"{label} is marked explicit but has no value or content")


def validate_field_statuses(value: Any, label: str, errors: list[str]) -> None:
    if isinstance(value, dict):
        validate_status_object(value, label, errors)
        for status_field, content_field in PAIRED_STATUS_FIELDS.items():
            if status_field not in value:
                continue
            status = value[status_field]
            if not isinstance(status, str) or status not in FIELD_STATUS_VALUES:
                errors.append(
                    f"{label}.{status_field} must be one of {sorted(FIELD_STATUS_VALUES)}"
                )
            elif status == "explicit" and not is_present(field_content(value.get(content_field))):
                errors.append(
                    f"{label}.{status_field} is explicit but {content_field} has no value or content"
                )
        for key, child in value.items():
            validate_field_statuses(child, f"{label}.{key}", errors)
    elif isinstance(value, list):
        for index, child in enumerate(value, 1):
            validate_field_statuses(child, f"{label}[{index}]", errors)


def validate_constructed_examples(value: Any, label: str, errors: list[str]) -> None:
    if isinstance(value, dict):
        if value.get("constructed") is True:
            disclaimer = value.get("disclaimer")
            if not isinstance(disclaimer, str) or DISCLAIMER not in disclaimer:
                errors.append(
                    f"{label} is constructed but disclaimer does not contain the required text: "
                    f"{DISCLAIMER}"
                )
        for key, child in value.items():
            validate_constructed_examples(child, f"{label}.{key}", errors)
    elif isinstance(value, list):
        for index, child in enumerate(value, 1):
            validate_constructed_examples(child, f"{label}[{index}]", errors)


def validate_paper(model: dict[str, Any], errors: list[str]) -> None:
    paper = model.get("paper")
    if not isinstance(paper, dict):
        return
    if not paper:
        errors.append("paper must be a non-empty object with basic paper information")
        return
    if not any(is_present(paper.get(field)) for field in IDENTIFYING_PAPER_FIELDS):
        errors.append(
            "paper must provide at least one identifying field: "
            + ", ".join(IDENTIFYING_PAPER_FIELDS)
        )
    for field in ("title", "authors", "venue", "source", "input_file", "path", "doi", "arxiv_id"):
        if field in paper and not isinstance(paper[field], (str, list)):
            errors.append(f"paper.{field} must be a string or list when present")
    if "year" in paper and not isinstance(paper["year"], (str, int)):
        errors.append("paper.year must be a string or integer when present")


def validate_modules(
    graph: dict[str, Any], errors: list[str], warnings: list[str]
) -> list[dict[str, Any]]:
    modules_value = graph.get("modules")
    if modules_value is None:
        return []
    if not isinstance(modules_value, list):
        errors.append("method_graph.modules must be a list")
        return []

    modules: list[dict[str, Any]] = []
    ids: set[str] = set()
    for index, module in enumerate(modules_value, 1):
        label = f"module[{index}]"
        if not isinstance(module, dict):
            errors.append(f"{label} must be an object")
            continue
        modules.append(module)
        module_id = module.get("id")
        if not isinstance(module_id, str) or not module_id.strip():
            errors.append(f"{label}.id must be a non-empty string")
        elif module_id in ids:
            errors.append(f"duplicate module id: {module_id}")
        else:
            ids.add(module_id)
        if not isinstance(module.get("name"), str) or not module.get("name", "").strip():
            errors.append(f"{label}.name must be a non-empty string")
        if not any(is_present(field_content(module.get(field))) for field in MODULE_DESCRIPTION_FIELDS):
            errors.append(
                f"{label} must provide description or an equivalent main explanation "
                f"({', '.join(MODULE_DESCRIPTION_FIELDS)})"
            )
        for field in MODULE_OPTIONAL_FIELDS:
            if field not in module:
                warnings.append(missing_warning(f"{label}.{field}"))
        if not has_locator(module):
            warnings.append(locator_warning(label))
        if "evidence" in module and not isinstance(module["evidence"], list):
            errors.append(f"{label}.evidence must be a list when present")
    return modules


def validate_method_graph(
    model: dict[str, Any], errors: list[str], warnings: list[str]
) -> list[dict[str, Any]]:
    graph = model.get("method_graph")
    if not isinstance(graph, dict):
        return []
    if not graph:
        errors.append("method_graph must be a non-empty object with core method content")
        return []
    if not any(
        is_present(graph.get(field))
        for field in ("overview", "summary", "description", "flow", "modules")
    ):
        errors.append("method_graph contains no usable core method content")

    modules = validate_modules(graph, errors, warnings)
    edges = graph.get("edges")
    if edges is not None:
        if not isinstance(edges, list):
            errors.append("method_graph.edges must be a list when present")
        else:
            for index, edge in enumerate(edges, 1):
                label = f"edge[{index}]"
                if not isinstance(edge, dict):
                    errors.append(f"{label} must be an object")
                    continue
                for field in ("from", "to", "payload"):
                    if field not in edge:
                        warnings.append(missing_warning(f"{label}.{field}"))
                if not has_locator(edge):
                    warnings.append(locator_warning(label))
    return modules


def validate_intro(model: dict[str, Any], errors: list[str], warnings: list[str]) -> None:
    intro = model.get("intro_chain")
    if not isinstance(intro, list):
        return
    for index, node in enumerate(intro, 1):
        label = f"intro_chain[{index}]"
        if not isinstance(node, dict):
            errors.append(f"{label} must be an object")
            continue
        if not any(is_present(node.get(field)) for field in ("statement", "value", "description")):
            warnings.append(missing_warning(f"{label}.statement"))
        if not has_locator(node):
            warnings.append(locator_warning(label))


def validate_formulas(model: dict[str, Any], errors: list[str], warnings: list[str]) -> int:
    formulas = model.get("formulas")
    if not isinstance(formulas, list):
        return 0
    for index, formula in enumerate(formulas, 1):
        label = f"formula[{index}]"
        if not isinstance(formula, dict):
            errors.append(f"{label} must be an object")
            continue
        if not any(
            is_present(formula.get(field))
            for field in ("expression", "description", "name", "process")
        ):
            warnings.append(missing_warning(f"{label}.description"))
        if "examples" in formula and not isinstance(formula["examples"], list):
            errors.append(f"{label}.examples must be a list when present")
        if not has_locator(formula):
            warnings.append(locator_warning(label))
    return len(formulas)


def build_report(model: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    validate_required_core_fields(model, errors)
    validate_container_types(model, errors)
    validate_paper(model, errors)
    validate_stage_status(model, errors, warnings)
    modules = validate_method_graph(model, errors, warnings)
    validate_intro(model, errors, warnings)
    formula_count = validate_formulas(model, errors, warnings)
    for key, value in model.items():
        if key != "stage_status":
            validate_field_statuses(value, f"model.{key}", errors)
    validate_constructed_examples(model, "model", errors)

    return {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "module_count": len(modules),
        "formula_count": formula_count,
    }


def emit_report(report: dict[str, Any], report_path: Path | None) -> None:
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if report_path:
        report_path.write_text(payload, encoding="utf-8")
    print(payload)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        model = json.loads(args.model.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        report = {
            "valid": False,
            "errors": [f"cannot read valid JSON: {exc}"],
            "warnings": [],
            "module_count": 0,
            "formula_count": 0,
        }
        emit_report(report, args.report)
        return 1
    if not isinstance(model, dict):
        report = {
            "valid": False,
            "errors": ["paper-model root must be a JSON object"],
            "warnings": [],
            "module_count": 0,
            "formula_count": 0,
        }
        emit_report(report, args.report)
        return 1

    report = build_report(model)
    emit_report(report, args.report)
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
