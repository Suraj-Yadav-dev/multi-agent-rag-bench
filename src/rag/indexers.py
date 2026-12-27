from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Iterable

from src.core.schemas import RetrievedChunk
from src.rag.chunkers import Chunk

_TOKEN_RE = re.compile(r"[a-z0-9_]+")


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def _dense_vec(text: str, dim: int = 64) -> list[float]:
    vec = [0.0] * dim
    for tok in _tokenize(text):
        h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
        vec[h % dim] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def _cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


class HybridIndex:
    """Deterministic lexical + hashed dense vector index."""

    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.tokens = [_tokenize(c.text) for c in chunks]
        self.vecs = [_dense_vec(c.text) for c in chunks]
        self.df: Counter[str] = Counter()
        for toks in self.tokens:
            self.df.update(set(toks))
        self.n_docs = max(1, len(chunks))

    def _lexical_scores(self, query_tokens: list[str]) -> list[float]:
        scores: list[float] = []
        for toks in self.tokens:
            tf = Counter(toks)
            score = 0.0
            for qt in query_tokens:
                if qt in tf:
                    idf = math.log((self.n_docs + 1) / (self.df[qt] + 0.5)) + 1.0
                    score += tf[qt] * idf
            scores.append(score)
        mx = max(scores) if scores else 1.0
        return [s / mx if mx > 0 else 0.0 for s in scores]

    def search(self, query: str, top_k: int = 3, alpha: float = 0.5) -> list[RetrievedChunk]:
        q_tokens = _tokenize(query)
        q_vec = _dense_vec(query)
        lex = self._lexical_scores(q_tokens)
        dense = [max(0.0, _cosine(q_vec, v)) for v in self.vecs]

        scored: list[tuple[float, Chunk]] = []
        for chunk, l_score, d_score in zip(self.chunks, lex, dense):
            combined = alpha * d_score + (1.0 - alpha) * l_score
            scored.append((combined, chunk))

        scored.sort(key=lambda item: (-item[0], item[1].chunk_id))
        return [
            RetrievedChunk(chunk_id=c.chunk_id, doc_id=c.doc_id, text=c.text, score=round(score, 4))
            for score, c in scored[:top_k]
        ]

    def content_hash(self) -> str:
        payload = [{"chunk_id": c.chunk_id, "text": c.text} for c in self.chunks]
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:12]

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        data = [{"chunk_id": c.chunk_id, "doc_id": c.doc_id, "text": c.text} for c in self.chunks]
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "HybridIndex":
        raw = json.loads(path.read_text(encoding="utf-8"))
        chunks = [Chunk(**item) for item in raw]
        return cls(chunks)


def corpus_hash(files: Iterable[Path]) -> str:
    h = hashlib.sha256()
    for p in sorted(files):
        h.update(p.name.encode("utf-8"))
        h.update(p.read_bytes())
    return h.hexdigest()[:12]
