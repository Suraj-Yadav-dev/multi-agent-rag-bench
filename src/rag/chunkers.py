from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    text: str


def chunk_markdown_file(path: Path, max_chars: int = 320, overlap: int = 40) -> list[Chunk]:
    raw = path.read_text(encoding="utf-8").strip()
    paragraphs = [p.strip() for p in raw.split("\n\n") if p.strip()]
    chunks: list[Chunk] = []
    buf = ""

    for para in paragraphs:
        candidate = f"{buf}\n\n{para}".strip() if buf else para
        if len(candidate) <= max_chars:
            buf = candidate
        else:
            if buf:
                chunks.append(_make_chunk(path.name, buf, len(chunks)))
            buf = para[-overlap:] + " " + para if overlap and len(para) > max_chars else para

    if buf:
        chunks.append(_make_chunk(path.name, buf, len(chunks)))
    return chunks


def _make_chunk(doc_id: str, text: str, idx: int) -> Chunk:
    digest = hashlib.sha256(f"{doc_id}:{idx}:{text}".encode("utf-8")).hexdigest()[:10]
    return Chunk(chunk_id=f"{doc_id}#c{idx}_{digest}", doc_id=doc_id, text=text)
