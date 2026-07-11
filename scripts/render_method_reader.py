#!/usr/bin/env python3
"""Render a self-contained interactive HTML reader from paper-model.json."""

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    base = Path(__file__).resolve().parent.parent / "assets" / "method-reader"
    template = (base / "reader.html").read_text(encoding="utf-8")
    css = (base / "reader.css").read_text(encoding="utf-8")
    javascript = (base / "reader.js").read_text(encoding="utf-8")
    model = json.loads(args.model.read_text(encoding="utf-8"))
    payload = json.dumps(model, ensure_ascii=False).replace("</script>", "<\\/script>")
    rendered = template.replace("/*__CSS__*/", css).replace("/*__JS__*/", javascript).replace("__PAPER_DATA__", payload)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(rendered, encoding="utf-8")
    print(json.dumps({"status": "ok", "output": str(args.output.resolve())}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
