#!/usr/bin/env python3
"""Safely verify arithmetic checks embedded in formula examples."""

import argparse
import ast
import json
import math
from pathlib import Path

DISCLAIMER = "用于辅助理解的示例，并非论文中的真实实验数据。"
BINOPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b, ast.Pow: lambda a, b: a ** b, ast.Mod: lambda a, b: a % b}
UNARY = {ast.UAdd: lambda a: a, ast.USub: lambda a: -a}


def evaluate(expression: str) -> float:
    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in BINOPS:
            return BINOPS[type(node.op)](walk(node.left), walk(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
            return UNARY[type(node.op)](walk(node.operand))
        raise ValueError(f"Unsupported expression node: {type(node).__name__}")
    return walk(ast.parse(expression, mode="eval"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    args = parser.parse_args()
    model = json.loads(args.model.read_text(encoding="utf-8"))
    errors, checked = [], 0
    for fi, formula in enumerate(model.get("formulas", []), 1):
        for ei, example in enumerate(formula.get("examples", []), 1):
            label = f"formula {fi} example {ei}"
            if example.get("constructed") and DISCLAIMER not in example.get("disclaimer", ""):
                errors.append(f"{label}: missing required disclaimer")
            for ci, check in enumerate(example.get("checks", []), 1):
                checked += 1
                try:
                    actual = evaluate(str(check["expression"]))
                    expected = float(check["expected"])
                    tolerance = float(check.get("tolerance", 1e-9))
                    if not math.isclose(actual, expected, rel_tol=tolerance, abs_tol=tolerance):
                        errors.append(f"{label} check {ci}: expected {expected}, got {actual}")
                except (KeyError, ValueError, ZeroDivisionError, SyntaxError) as exc:
                    errors.append(f"{label} check {ci}: {exc}")
    print(json.dumps({"valid": not errors, "checks": checked, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
