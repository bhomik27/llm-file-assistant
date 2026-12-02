"""File system tools for the LLM resume assistant.

Every tool returns a dict (list_files returns a list) with a "success" flag.
On failure, an "error" message is included. Exceptions never escape.
"""
import re
from datetime import datetime
from pathlib import Path

from docx import Document
from pypdf import PdfReader

MAX_CONTENT_CHARS = 10_000   # protects the LLM's context window
CONTEXT_CHARS = 50           # characters shown on each side of a search match


def _fail(message: str) -> dict:
    """Build a consistent failure response."""
    return {"success": False, "error": message}










def read_file(filepath: str) -> dict:
    """Read a PDF, TXT or DOCX file and return its text and metadata."""
    path = Path(filepath)
    if not path.exists():
        return _fail(f"File not found: {filepath}")
    if not path.is_file():
        return _fail(f"Not a file: {filepath}")

    ext = path.suffix.lower()
    metadata = {}
    try:
        if ext == ".txt":
            text = path.read_text(encoding="utf-8", errors="replace")
        elif ext == ".pdf":
            reader = PdfReader(str(path))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
            metadata["page_count"] = len(reader.pages)
        elif ext == ".docx":
            doc = Document(str(path))
            text = "\n".join(p.text for p in doc.paragraphs)
        else:
            return _fail(f"Unsupported file type: {ext or 'no extension'}")
    except Exception as e:
        return _fail(f"Could not read {path.name}: {e}")

    stat = path.stat()
    metadata.update({
        "filename": path.name,
        "extension": ext,
        "size_bytes": stat.st_size,
        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
        "char_count": len(text),
    })

    truncated = len(text) > MAX_CONTENT_CHARS
    if truncated:
        text = text[:MAX_CONTENT_CHARS]

    return {"success": True, "content": text, "metadata": metadata, "truncated": truncated}








def list_files(directory: str, extension: str = None) -> list:
    """List files in a directory, optionally filtered by extension.

    Returns a list of {"name", "size_bytes", "modified"} dicts sorted by name.
    If the directory is invalid, returns a one-item list containing a
    failure dict, so the return type is always a list.
    """
    path = Path(directory)
    if not path.exists() or not path.is_dir():
        return [_fail(f"Directory not found: {directory}")]

    if extension:
        extension = extension.lower()
        if not extension.startswith("."):
            extension = "." + extension

    results = []
    try:
        for item in sorted(path.iterdir(), key=lambda p: p.name.lower()):
            if not item.is_file():
                continue
            if extension and item.suffix.lower() != extension:
                continue
            stat = item.stat()
            results.append({
                "name": item.name,
                "size_bytes": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
            })
    except Exception as e:
        return [_fail(f"Could not list {directory}: {e}")]
    return results


def write_file(filepath: str, content: str) -> dict:
    """Write text to a file, creating parent directories if needed.

    Note: an existing file at the same path is overwritten.
    """
    path = Path(filepath)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    except Exception as e:
        return _fail(f"Could not write {filepath}: {e}")
    return {
        "success": True,
        "filepath": str(path),
        "bytes_written": len(content.encode("utf-8")),
    }


def search_in_file(filepath: str, keyword: str) -> dict:
    """Case-insensitive keyword search that returns each match with context."""
    if not keyword or not keyword.strip():
        return _fail("Keyword must not be empty")

    result = read_file(filepath)
    if not result["success"]:
        return result

    text = result["content"]
    matches = []
    for m in re.finditer(re.escape(keyword), text, re.IGNORECASE):
        start = max(0, m.start() - CONTEXT_CHARS)
        end = min(len(text), m.end() + CONTEXT_CHARS)
        context = " ".join(text[start:end].split())   # collapse newlines/spaces
        matches.append({"position": m.start(), "context": context})

    return {
        "success": True,
        "filepath": filepath,
        "keyword": keyword,
        "match_count": len(matches),
        "matches": matches,
    }


