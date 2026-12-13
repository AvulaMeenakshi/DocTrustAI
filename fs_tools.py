"""Milestone 1 filesystem contract, extended with structured extraction for RAG."""
from __future__ import annotations
from datetime import datetime
from pathlib import Path
from typing import Any

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
WRITABLE_EXTENSIONS = {".txt", ".md", ".json", ".csv"}

H1_MIN_PT = 17   # PDF font size >= 17pt -> '# '
H2_MIN_PT = 13   # PDF font size >= 13pt -> '## '


def _read_pdf(p):
    import fitz  # PyMuPDF
    lines_out = []
    with fitz.open(p) as doc:
        for page in doc:
            for block in page.get_text("dict")["blocks"]:
                if "lines" not in block:
                    continue
                paragraph = []

                def flush():
                    if paragraph:
                        lines_out.append(" ".join(paragraph))
                        paragraph.clear()

                for line in block["lines"]:
                    text = "".join(s["text"] for s in line["spans"]).strip()
                    if not text:
                        continue
                    size = max(s["size"] for s in line["spans"])
                    if size >= H1_MIN_PT:
                        flush(); lines_out.append("# " + text)
                    elif size >= H2_MIN_PT:
                        flush(); lines_out.append("## " + text)
                    elif text.startswith("|"):          # table row (kept on its own line)
                        flush(); lines_out.append(text)
                    elif text.startswith("- "):         # bullet
                        flush(); paragraph.append(text)
                    else:
                        paragraph.append(text)
                flush()
    return "\n".join(lines_out)


def _read_docx(p):
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    d = Document(p)
    blocks = []
    for node in d.element.body:
        if node.tag.endswith("}p"):
            para = Paragraph(node, d)
            style = para.style.name if para.style is not None else ""
            text = para.text.strip()
            if not text:
                continue
            if style == "Title":
                blocks.append("# " + text)
            elif style.startswith("Heading "):
                blocks.append("#" * (int(style.split()[-1]) + 1) + " " + text)
            elif style.startswith("List"):
                blocks.append("- " + text)
            else:
                blocks.append(text)
        elif node.tag.endswith("}tbl"):
            table = Table(node, d)
            blocks.append("\n".join("| " + " | ".join(c.text.strip() for c in r.cells) + " |" for r in table.rows))
    return "\n".join(blocks)


def _extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8-sig")
    if suffix == ".pdf":
        try:
            import pymupdf
        except ImportError:
            import fitz as pymupdf
        with pymupdf.open(path) as document:
            return "\n".join(page.get_text("text") for page in document)
    if suffix == ".docx":
        from docx import Document
        document = Document(path)
        chunks = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                chunks.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(part for part in chunks if part)
    raise ValueError(f"Unsupported file type: {suffix or '(no extension)'}")


def read_file(filepath: str, *, structured: bool = False) -> dict[str, Any]:
    """Original plain-text contract; opt into heading/table-aware RAG extraction."""
    path = Path(filepath).expanduser()
    try:
        if not path.exists():
            return {"success": False, "error": "File not found", "filepath": str(path)}
        if not path.is_file():
            return {"success": False, "error": "Path is not a file", "filepath": str(path)}
        if path.stat().st_size > 10 * 1024 * 1024:
            return {"success": False, "error": "File exceeds 10 MiB", "filepath": str(path)}
        if structured and path.suffix.lower() == ".pdf":
            content = _read_pdf(path)
        elif structured and path.suffix.lower() == ".docx":
            content = _read_docx(path)
        else:
            content = _extract_text(path)
        stat = path.stat()
        return {"success": True, "filepath": str(path.resolve()), "filename": path.name,
                "extension": path.suffix.lower(), "content": content,
                "metadata": {"size_bytes": stat.st_size,
                             "modified": datetime.fromtimestamp(stat.st_mtime).astimezone().isoformat(),
                             "character_count": len(content)}}
    except (OSError, ValueError, ImportError) as exc:
        return {"success": False, "filepath": str(path), "error": str(exc)}
    except Exception as exc:
        return {"success": False, "filepath": str(path), "error": f"Could not parse file: {exc}"}


def list_files(directory: str, extension: str | None = None) -> list[dict[str, Any]]:
    path = Path(directory).expanduser()
    if not path.exists() or not path.is_dir():
        return [{"success": False, "error": "Directory not found or is not a directory", "directory": str(path)}]
    ext = extension.lower() if extension else None
    if ext and not ext.startswith("."):
        ext = "." + ext
    results = []
    try:
        for item in sorted(path.iterdir(), key=lambda p: p.name.lower()):
            if item.is_symlink() or not item.is_file() or (ext and item.suffix.lower() != ext):
                continue
            stat = item.stat()
            results.append({"name": item.name, "filepath": str(item.resolve()), "extension": item.suffix.lower(),
                            "size_bytes": stat.st_size, "modified": datetime.fromtimestamp(stat.st_mtime).astimezone().isoformat()})
        return results
    except OSError as exc:
        return [{"success": False, "error": str(exc), "directory": str(path)}]


def write_file(filepath: str, content: str) -> dict[str, Any]:
    path = Path(filepath).expanduser()
    if not isinstance(content, str):
        return {"success": False, "filepath": str(path), "error": "Content must be a string"}
    if path.suffix.lower() not in WRITABLE_EXTENSIONS:
        return {"success": False, "filepath": str(path), "error": f"Cannot write '{path.suffix or '(no extension)'}' files. Writable types: {', '.join(sorted(WRITABLE_EXTENSIONS))}"}
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return {"success": True, "filepath": str(path.resolve()), "bytes_written": path.stat().st_size, "message": "File written successfully"}
    except OSError as exc:
        return {"success": False, "filepath": str(path), "error": str(exc)}


def search_in_file(filepath: str, keyword: str) -> dict[str, Any]:
    if not keyword:
        return {"success": False, "error": "Keyword cannot be empty", "filepath": filepath}
    result = read_file(filepath)
    if not result.get("success"):
        return result
    content = result["content"]
    lower_content, lower_keyword = content.lower(), keyword.lower()
    matches = []
    start = 0
    while True:
        index = lower_content.find(lower_keyword, start)
        if index < 0:
            break
        left, right = max(0, index - 80), min(len(content), index + len(keyword) + 80)
        matches.append({"match": content[index:index + len(keyword)], "position": index,
                        "context": content[left:right].replace("\n", " ").strip()})
        start = index + max(1, len(keyword))
    return {"success": True, "filepath": result["filepath"], "filename": result["filename"],
            "keyword": keyword, "match_count": len(matches), "matches": matches}
