from __future__ import annotations

from pathlib import Path
from src.rag.chunkers import chunk_markdown_file
from src.rag.indexers import HybridIndex, corpus_hash


def main() -> None:
    files = sorted(Path("data/corpus").glob("*.md"))
    chunks = [c for f in files for c in chunk_markdown_file(f)]
    index = HybridIndex(chunks)
    index.save(Path("data/artifacts/hybrid_index.json"))
    print(f"Indexed {len(chunks)} chunks | corpus={corpus_hash(files)} | index={index.content_hash()}")


if __name__ == "__main__":
    main()
