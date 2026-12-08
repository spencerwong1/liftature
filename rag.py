"""Minimal RAG: `python rag.py ingest`, then `python rag.py ask "question"`."""

import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import anthropic
import numpy as np
from fastembed import TextEmbedding

ROOT = Path(__file__).parent
DATA = ROOT / "data"
INDEX = ROOT / "index"

# parts of a paper that would only add noise to the search
SKIP_TAGS = {"table-wrap", "fig", "disp-formula", "supplementary-material"}
SKIP_SECTIONS = re.compile(
    r"funding|conflicts? of interest|competing interest|acknowledg|author contribution|"
    r"availability|ethic|consent|supplementary|abbreviation|footnote|publisher",
    re.IGNORECASE,
)


def plain_text(element: ET.Element) -> str:
    """The text inside an element, without citation markers, tables or figures."""

    def walk(node):
        yield node.text or ""
        for child in node:
            citation = child.tag == "xref" and child.get("ref-type") == "bibr"
            if not citation and child.tag not in SKIP_TAGS:
                yield from walk(child)
            yield child.tail or ""

    text = " ".join("".join(walk(element)).split())
    text = re.sub(r"\s*[\[(][\s,;\u2013-]*[\])]", "", text)  # brackets left empty
    return text


def paragraphs(node: ET.Element):
    for child in node:
        if child.tag == "p":
            yield plain_text(child)
        elif child.tag not in SKIP_TAGS:
            if child.tag == "sec" and SKIP_SECTIONS.search(child.findtext("title", "")):
                continue
            yield from paragraphs(child)


def sections(path: Path):
    """Yield (section name, text) for the abstract and each top-level section."""
    root = ET.parse(path).getroot()
    abstract = root.find(".//article-meta/abstract")
    if abstract is not None:
        yield "Abstract", "\n\n".join(paragraphs(abstract))
    body = root.find("body")
    if body is None:
        return
    for child in body:
        if child.tag == "p":
            yield "Main text", plain_text(child)
        elif child.tag == "sec":
            title = child.find("title")
            name = plain_text(title) if title is not None else "Main text"
            if not SKIP_SECTIONS.search(name):
                yield name, "\n\n".join(paragraphs(child))


def chunk(text: str, size: int = 1200) -> list[str]:
    """Group whole paragraphs; split only oversized ones, at sentence ends."""
    pieces = []
    for paragraph in text.split("\n\n"):
        if len(paragraph) <= size:
            pieces.append(paragraph)
        else:
            pieces.extend(re.split(r"(?<=[.!?])\s+", paragraph))

    chunks, current = [], ""
    for piece in pieces:
        if current and len(current) + len(piece) + 2 > size:
            chunks.append(current)
            current = ""
        current = f"{current}\n\n{piece}" if current else piece
    if current:
        chunks.append(current)
    return chunks


def embedder() -> TextEmbedding:
    return TextEmbedding("BAAI/bge-small-en-v1.5")


def ingest() -> None:
    with (DATA / "papers.csv").open(newline="", encoding="utf-8-sig") as f:
        papers = [row for row in csv.DictReader(f) if row["keep"].strip().lower() == "y"]

    chunks = []
    for paper in papers:
        path = DATA / "raw" / f"{paper['id']}.xml"
        if not path.exists():
            sys.exit(f"{path.name} is missing. Run: python download.py")
        for section, text in sections(path):
            chunks.extend(
                {
                    "id": paper["id"],
                    "title": paper["title"],
                    "year": paper["year"],
                    "url": paper["url"],
                    "section": section,
                    "text": piece,
                }
                for piece in chunk(text)
                if piece.strip()
            )
    if not chunks:
        sys.exit("No text to index. Mark papers keep=y and run: python download.py")

    # embed the title and section with the text, so each passage keeps its context
    passages = [f"{c['title']}\n{c['section']}\n\n{c['text']}" for c in chunks]
    vectors = np.array(list(embedder().passage_embed(passages)))
    INDEX.mkdir(exist_ok=True)
    np.save(INDEX / "vectors.npy", vectors)
    (INDEX / "chunks.json").write_text(json.dumps(chunks))
    print(f"Indexed {len(chunks)} chunks from {len(papers)} papers")


def retrieve(question: str, k: int = 4) -> list[dict]:
    if not (INDEX / "chunks.json").exists():
        sys.exit("No index yet. Run: python rag.py ingest")
    chunks = json.loads((INDEX / "chunks.json").read_text())
    vectors = np.load(INDEX / "vectors.npy")
    query = next(iter(embedder().query_embed(question)))
    scores = vectors @ query / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(query))
    return [chunks[i] for i in np.argsort(scores)[::-1][:k]]


def ask(question: str) -> None:
    passages = retrieve(question)
    context = "\n\n".join(
        f'<document number="{n}" title="{c["title"]}" section="{c["section"]}">\n'
        f'{c["text"]}\n</document>'
        for n, c in enumerate(passages, 1)
    )
    answer = ""
    with anthropic.Anthropic().messages.stream(
        model="claude-haiku-5-5",
        max_tokens=16000,
        output_config={"effort": "medium"},
        system="Answer using only the supplied documents. After each claim, cite the "
        "document number in square brackets, like [1] or [1][3]. Do not write URLs "
        "or a source list. If the documents don't contain the answer, say so.",
        messages=[{"role": "user", "content": f"{context}\n\nQuestion: {question}"}],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
            answer += text
        reason = stream.get_final_message().stop_reason
    print()
    if reason != "end_turn":
        print(f"[stopped early: {reason}]", file=sys.stderr)

    # the links come from our own data, so the model can't invent one
    cited = {int(n) for group in re.findall(r"\[([\d,\s]+)\]", answer) for n in re.findall(r"\d+", group)}
    sources = [(n, c) for n, c in enumerate(passages, 1) if n in cited]
    if sources:
        print("\nSources")
        for n, c in sources:
            print(f"[{n}] {c['title']} ({c['year']}), {c['section']}\n    {c['url']}")


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["ingest"]:
            ingest()
        case ["ask", question]:
            ask(question)
        case _:
            sys.exit(__doc__)
