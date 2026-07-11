#!/usr/bin/env python3
"""Extract PDF, DOCX, or text documents into an evidence-oriented JSON map."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


def find_tool(name: str) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    candidates = [Path("D:/texlive/2025/bin/windows") / f"{name}.exe"]
    return str(next((p for p in candidates if p.exists()), "")) or None


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def parse_page_spec(spec: str, page_count: int) -> list[int]:
    if spec.lower() == "all":
        return list(range(1, page_count + 1))
    result: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = (int(x) for x in part.split("-", 1))
            result.update(range(start, end + 1))
        else:
            result.add(int(part))
    invalid = [p for p in result if p < 1 or p > page_count]
    if invalid:
        raise ValueError(f"Page numbers outside 1..{page_count}: {invalid}")
    return sorted(result)


def extract_pdf(source: Path, output: Path, render_pages: str | None, dpi: int) -> dict:
    pdftotext = find_tool("pdftotext")
    if not pdftotext:
        raise RuntimeError("pdftotext was not found. Install Poppler or TeX Live and retry.")
    text_path = output / "text.txt"
    run([pdftotext, "-layout", "-enc", "UTF-8", "-eol", "unix", str(source), str(text_path)])
    raw = text_path.read_text(encoding="utf-8", errors="replace")
    page_texts = raw.split("\f")
    if page_texts and not page_texts[-1].strip():
        page_texts.pop()
    pages = [{"page_index": i, "locator": f"PDF page {i}", "text": text.rstrip()} for i, text in enumerate(page_texts, 1)]
    metadata: dict[str, str] = {}
    pdfinfo = find_tool("pdfinfo")
    if pdfinfo:
        for line in run([pdfinfo, str(source)]).stdout.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                metadata[key.strip()] = value.strip()
    rendered: list[dict] = []
    if render_pages:
        pdftoppm = find_tool("pdftoppm")
        if not pdftoppm:
            raise RuntimeError("pdftoppm is required by --render-pages but was not found.")
        page_dir = output / "pages"
        page_dir.mkdir(exist_ok=True)
        for page in parse_page_spec(render_pages, len(pages)):
            stem = page_dir / f"page-{page:04d}"
            run([pdftoppm, "-f", str(page), "-l", str(page), "-png", "-r", str(dpi), "-singlefile", str(source), str(stem)])
            rendered.append({"page_index": page, "path": str(stem.with_suffix(".png").relative_to(output))})
    model = {"format": "pdf", "source": str(source.resolve()), "metadata": metadata, "page_count": len(pages), "pages": pages, "rendered_pages": rendered}
    write_json(output / "document.json", model)
    write_json(output / "evidence-index.json", [{"locator": p["locator"], "characters": len(p["text"]), "preview": p["text"][:180].replace("\n", " ")} for p in pages])
    return model


def qn(namespace: str, tag: str) -> str:
    return f"{{{namespace}}}{tag}"


def paragraph_record(element: ET.Element, block_index: int, relationships: dict[str, str]) -> dict:
    text = "".join(node.text or "" for node in element.iter(qn(W_NS, "t")))
    style_node = element.find(f"./{qn(W_NS, 'pPr')}/{qn(W_NS, 'pStyle')}")
    style = style_node.get(qn(W_NS, "val"), "") if style_node is not None else ""
    images = []
    for blip in element.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}blip"):
        relation_id = blip.get(qn(R_NS, "embed"))
        if relation_id:
            images.append({"relationship_id": relation_id, "target": relationships.get(relation_id)})
    return {"block_index": block_index, "type": "paragraph", "style": style, "text": text, "images": images}


def table_record(element: ET.Element, block_index: int) -> dict:
    rows = []
    for row in element.findall(f"./{qn(W_NS, 'tr')}"):
        cells = []
        for cell in row.findall(f"./{qn(W_NS, 'tc')}"):
            paragraphs = cell.findall(f".//{qn(W_NS, 'p')}")
            cells.append("\n".join("".join(t.text or "" for t in p.iter(qn(W_NS, "t"))) for p in paragraphs))
        rows.append(cells)
    return {"block_index": block_index, "type": "table", "rows": rows}


def extract_docx(source: Path, output: Path) -> dict:
    with zipfile.ZipFile(source) as archive:
        document = ET.fromstring(archive.read("word/document.xml"))
        relationships: dict[str, str] = {}
        rel_path = "word/_rels/document.xml.rels"
        if rel_path in archive.namelist():
            rel_root = ET.fromstring(archive.read(rel_path))
            for rel in rel_root.findall(qn(REL_NS, "Relationship")):
                relationships[rel.get("Id", "")] = rel.get("Target", "")
        media_dir = output / "media"
        media = []
        for name in archive.namelist():
            if name.startswith("word/media/") and not name.endswith("/"):
                media_dir.mkdir(exist_ok=True)
                target = media_dir / Path(name).name
                target.write_bytes(archive.read(name))
                media.append(str(target.relative_to(output)))
    body = document.find(qn(W_NS, "body"))
    blocks = []
    if body is not None:
        for index, child in enumerate(list(body), 1):
            if child.tag == qn(W_NS, "p"):
                record = paragraph_record(child, index, relationships)
                if record["text"] or record["images"]:
                    blocks.append(record)
            elif child.tag == qn(W_NS, "tbl"):
                blocks.append(table_record(child, index))
    text_lines = []
    for block in blocks:
        if block["type"] == "paragraph":
            text_lines.append(f"[block {block['block_index']:04d}] {block['text']}")
        else:
            text_lines.append(f"[block {block['block_index']:04d} table] " + " | ".join(" / ".join(row) for row in block["rows"]))
    (output / "text.txt").write_text("\n".join(text_lines), encoding="utf-8")
    model = {"format": "docx", "source": str(source.resolve()), "block_count": len(blocks), "blocks": blocks, "media": media}
    write_json(output / "document.json", model)
    write_json(output / "evidence-index.json", [{"locator": f"DOCX block {b['block_index']}", "type": b["type"], "preview": (b.get("text") or str(b.get("rows", "")))[:180]} for b in blocks])
    return model


def extract_text(source: Path, output: Path) -> dict:
    text = source.read_text(encoding="utf-8", errors="replace")
    (output / "text.txt").write_text(text, encoding="utf-8")
    model = {"format": source.suffix.lower().lstrip("."), "source": str(source.resolve()), "text": text}
    write_json(output / "document.json", model)
    write_json(output / "evidence-index.json", [{"locator": "document", "characters": len(text), "preview": text[:180]}])
    return model


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--render-pages", help="PDF pages such as 1,3-5 or all")
    parser.add_argument("--dpi", type=int, default=140)
    args = parser.parse_args()
    source = args.source.expanduser().resolve()
    if not source.exists():
        parser.error(f"Source does not exist: {source}")
    args.output.mkdir(parents=True, exist_ok=True)
    try:
        if source.suffix.lower() == ".pdf":
            model = extract_pdf(source, args.output, args.render_pages, args.dpi)
        elif source.suffix.lower() == ".docx":
            model = extract_docx(source, args.output)
        elif source.suffix.lower() in {".txt", ".md", ".html", ".htm"}:
            model = extract_text(source, args.output)
        else:
            raise RuntimeError(f"Unsupported format: {source.suffix}")
    except (RuntimeError, subprocess.CalledProcessError, zipfile.BadZipFile, ET.ParseError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"status": "ok", "format": model["format"], "output": str(args.output.resolve())}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
