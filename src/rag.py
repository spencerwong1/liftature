"""RAG over research papers: `python src/rag.py ingest`, then `python src/rag.py ask "question"`."""

import csv
import os
import re
import sys
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

import anthropic
import numpy as np
import psycopg
from dotenv import load_dotenv
from fastembed import TextEmbedding
from pgvector.psycopg import register_vector

from glossary import expand

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
load_dotenv(ROOT / ".env.local")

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


@lru_cache(maxsize=1)  # load the model once, not on every question
def embedder() -> TextEmbedding:
    return TextEmbedding("BAAI/bge-small-en-v1.5")


def connect() -> psycopg.Connection:
    url = os.environ.get("DATABASE_URL")
    if not url:
        sys.exit("DATABASE_URL is not set. Run: neon env pull")
    # prepare_threshold=None because Neon's pooled connections are shared
    db = psycopg.connect(url, prepare_threshold=None)
    register_vector(db)
    return db


def ingest() -> None:
    with (DATA / "papers.csv").open(newline="", encoding="utf-8-sig") as f:
        papers = [row for row in csv.DictReader(f) if row["keep"].strip().lower() == "y"]

    chunks = []
    for paper in papers:
        path = DATA / "raw" / f"{paper['id']}.xml"
        if not path.exists():
            sys.exit(f"{path.name} is missing. Run: python src/download.py")
        for section, text in sections(path):
            chunks.extend(
                {
                    "id": paper["id"],
                    "title": paper["title"],
                    "section": section,
                    "text": piece,
                }
                for piece in chunk(text)
                if piece.strip()
            )
    if not chunks:
        sys.exit("No text to index. Mark papers keep=y and run: python src/download.py")

    # embed the title and section with the text, so each passage keeps its context
    passages = [f"{c['title']}\n{c['section']}\n\n{c['text']}" for c in chunks]
    vectors = np.array(list(embedder().passage_embed(passages)))

    # one transaction: if anything fails, the old data stays as it was
    with connect() as db, db.cursor() as cursor:
        cursor.execute("DELETE FROM papers")  # also deletes their chunks
        cursor.executemany(
            "INSERT INTO papers (id, title, authors, year, study_type, license, url) "
            "VALUES (%(id)s, %(title)s, %(authors)s, %(year)s, %(study_type)s, "
            "%(license)s, %(url)s)",
            [{**paper, "year": int(paper["year"])} for paper in papers],
        )
        cursor.executemany(
            "INSERT INTO chunks (paper_id, section, content, embedding) "
            "VALUES (%s, %s, %s, %s)",
            [(c["id"], c["section"], c["text"], v) for c, v in zip(chunks, vectors)],
        )
    print(f"Indexed {len(chunks)} chunks from {len(papers)} papers")


def claim_question(daily_limit: int) -> bool:
    """Count one question towards today's total. False once the limit is reached."""
    # a single statement, so visitors arriving together can't slip past the limit
    with connect() as db:
        row = db.execute(
            "INSERT INTO daily_usage (day, questions) VALUES (current_date, 1) "
            "ON CONFLICT (day) DO UPDATE SET questions = daily_usage.questions + 1 "
            "WHERE daily_usage.questions < %s RETURNING questions",
            (daily_limit,),
        ).fetchone()
    return row is not None


def rewrite(question: str) -> str:
    """Reword a beginner's question in the language research papers use."""
    response = anthropic.Anthropic().messages.create(
        model="claude-haiku-5-5",
        max_tokens=2000,
        output_config={"effort": "low"},
        system="Rewrite the gym question as a search query using the terminology of "
        "sports science research papers. Keep the same meaning. Reply with the query only.",
        messages=[{"role": "user", "content": question}],
    )
    text = " ".join(b.text for b in response.content if b.type == "text").strip()
    return text if response.stop_reason == "end_turn" and text else question


def retrieve(question: str, k: int = 4) -> list[dict]:
    query = np.array(next(iter(embedder().query_embed(question))))
    with connect() as db, db.cursor(row_factory=psycopg.rows.dict_row) as cursor:
        # <=> is cosine distance: the smaller it is, the closer the meaning
        cursor.execute(
            "SELECT p.id, p.title, p.year, p.url, c.section, c.content AS text "
            "FROM chunks c JOIN papers p ON p.id = c.paper_id "
            "ORDER BY c.embedding <=> %s LIMIT %s",
            (query, k),
        )
        results = cursor.fetchall()
    if not results:
        sys.exit("The database is empty. Run: python src/rag.py ingest")
    return results


ANSWER_RULES = """You summarise research for gym beginners using only the supplied documents.

Write a section headed "### What the research found". Report what the studies found and the \
limits of the evidence. No recommendations or verdicts of your own there; if the authors make a \
recommendation, say it is theirs. Be brief: the main findings and the most important limits, in \
plain English rather than statistics. If the documents don't contain the answer, say so.

If a reader profile is supplied, add a second section headed "### What this could mean for you" \
with at most three short suggestions suited to their goals. Each must follow from a finding in \
the first section, cite it, and go no further than it does: don't turn "unclear" into advice or \
add numbers the documents don't state. Where a document gives a figure per kg of body weight, \
work it out for the reader's weight (the per-kg figure times their weight, once) and show the \
figure it came from. If the research gives a range, always give the whole range, never a single \
number picked from it; if it gives one exact number, give that number. Say when the people studied differ from this reader. If \
the evidence can't support a suggestion, say that instead. Where the research may not fit this \
reader (age, sex, experience, goal, health), still give the suggestion but say so plainly next \
to it. Without a profile, omit this section.

After each claim from a document, cite its number in square brackets, like [1] or [1][3]. Don't \
refer to documents by number in your sentences, and don't write URLs or a source list.

You are not a medical service. For questions about pain, injury, a health condition, steroids, \
SARMs or other drugs, or extreme dieting, don't diagnose, plan or add the second section: say so \
kindly and tell them to see a doctor or physiotherapist. Creatine, caffeine and protein are \
ordinary supplements and can be answered from the documents. For underweight readers, never \
suggest losing weight or a calorie deficit: point them to a professional."""


def stream_answer(question: str, passages: list[dict], profile: str | None = None):
    """Yield Claude's answer, a piece at a time, using only these passages."""
    context = "\n\n".join(
        f'<document number="{n}" title="{c["title"]}" section="{c["section"]}">\n'
        f'{c["text"]}\n</document>'
        for n, c in enumerate(passages, 1)
    )
    if profile:
        context += f"\n\n<reader_profile>\n{profile}\n</reader_profile>"
    with anthropic.Anthropic().messages.stream(
        model="claude-haiku-5-5",
        max_tokens=4000,  # caps what one question can cost
        output_config={"effort": "medium"},
        system=ANSWER_RULES,
        messages=[{"role": "user", "content": f"{context}\n\nQuestion: {question}"}],
    ) as stream:
        yield from stream.text_stream
        reason = stream.get_final_message().stop_reason
    if reason != "end_turn":
        yield f"\n\n[stopped early: {reason}]"


def cited_sources(answer: str, passages: list[dict]) -> list[tuple[int, dict]]:
    """The passages the answer cites. Links come from our data, so none are invented."""
    groups = re.findall(r"\[([\d,\s]+)\]", answer)
    cited = {int(n) for group in groups for n in re.findall(r"\d+", group)}
    return [(n, c) for n, c in enumerate(passages, 1) if n in cited]


def ask(question: str) -> None:
    # only the search sees the added research terms; Claude gets the question as typed
    passages = retrieve(expand(question))
    answer = ""
    for text in stream_answer(question, passages):
        print(text, end="", flush=True)
        answer += text
    print()

    sources = cited_sources(answer, passages)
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
