from __future__ import annotations

from pathlib import Path


def extract_pdf_text(path: Path, max_chars: int = 120_000) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as e:
        raise RuntimeError("pypdf is required for PDF extraction") from e
    reader = PdfReader(str(path))
    chunks: list[str] = []
    for page in reader.pages:
        t = page.extract_text()
        if t:
            chunks.append(t)
    text = "\n\n".join(chunks).strip()
    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n[... truncated for context limit ...]"
    return text
