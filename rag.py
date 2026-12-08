"""Minimal RAG: `python rag.py ingest`, then `python rag.py ask "question"`."""

import json
import sys
from pathlib import Path

import anthropic
import numpy as np
from fastembed import TextEmbedding

ROOT = Path(__file__).parent
DOCS = ROOT / "docs"
INDEX = ROOT / "index"


def chunk(text: str, size: int = 1000, overlap: int = 200) -> list[str]:
    step = size - overlap
    return [text[i : i + size] for i in range(0, max(len(text) - overlap, 1), step)]


def embedder() -> TextEmbedding:
    return TextEmbedding("BAAI/bge-small-en-v1.5")


def ingest() -> None:
    chunks = [
        {"source": str(path.relative_to(DOCS)), "text": piece}
        for path in sorted(DOCS.rglob("*"))
        if path.suffix in {".md", ".txt"}
        for piece in chunk(path.read_text(encoding="utf-8"))
        if piece.strip()
    ]
    if not chunks:
        sys.exit("No .md or .txt files with text in docs/")
    vectors = np.array(list(embedder().passage_embed([c["text"] for c in chunks])))
    INDEX.mkdir(exist_ok=True)
    np.save(INDEX / "vectors.npy", vectors)
    (INDEX / "chunks.json").write_text(json.dumps(chunks))
    print(f"Indexed {len(chunks)} chunks")


def retrieve(question: str, k: int = 4) -> list[dict]:
    if not (INDEX / "chunks.json").exists():
        sys.exit("No index yet. Run: python rag.py ingest")
    chunks = json.loads((INDEX / "chunks.json").read_text())
    vectors = np.load(INDEX / "vectors.npy")
    query = next(iter(embedder().query_embed(question)))
    scores = vectors @ query / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(query))
    return [chunks[i] for i in np.argsort(scores)[::-1][:k]]


def ask(question: str) -> None:
    context = "\n\n".join(
        f'<document source="{c["source"]}">\n{c["text"]}\n</document>'
        for c in retrieve(question)
    )
    with anthropic.Anthropic().beta.messages.stream(
        model="claude-opus-5-5",
        max_tokens=16000,
        output_config={"effort": "medium"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system="Answer using only the supplied documents and name the sources you used. "
        "If the documents don't contain the answer, say so.",
        messages=[{"role": "user", "content": f"{context}\n\nQuestion: {question}"}],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
        reason = stream.get_final_message().stop_reason
    print()
    if reason != "end_turn":
        print(f"[stopped early: {reason}]", file=sys.stderr)


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["ingest"]:
            ingest()
        case ["ask", question]:
            ask(question)
        case _:
            sys.exit(__doc__)
