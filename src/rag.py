"""RAG over research papers: `python src/rag.py ingest`, then `python src/rag.py ask "question"`."""

import csv
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from functools import lru_cache
from pathlib import Path

import anthropic
import numpy as np
import psycopg
from dotenv import load_dotenv
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder
from pgvector.psycopg import register_vector

from glossary import expand
from tracing import observe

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


@lru_cache(maxsize=1)
def reranker() -> TextCrossEncoder:
    return TextCrossEncoder("Xenova/ms-marco-MiniLM-L-6-v2")


def rerank(question: str, passages: list[dict], report=lambda step, line=True: None) -> list[dict]:
    """Reorder passages by reading the question and each one together."""
    texts = [f"{c['title']}\n{c['section']}\n\n{c['text']}" for c in passages]
    # small batches: scoring all at once more than doubled the app's memory
    scores = []
    for score in reranker().rerank(question, texts, batch_size=4):
        scores.append(score)
        report(f"Checked {len(scores)} of {len(texts)} passages", line=False)
    return [c for _, c in sorted(zip(scores, passages), key=lambda pair: -pair[0])]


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
            "SELECT p.id, p.title, p.year, p.url, p.study_type, c.section, c.content AS text "
            "FROM chunks c JOIN papers p ON p.id = c.paper_id "
            "ORDER BY c.embedding <=> %s LIMIT %s",
            (query, k),
        )
        results = cursor.fetchall()
    if not results:
        sys.exit("The database is empty. Run: python src/rag.py ingest")
    return results


def find_papers(
    query: str, limit: int = 5, use_reranker: bool = True, report=lambda step, line=True: None
) -> list[dict]:
    """The best papers for a query, recorded as one step."""
    with observe("search", as_type="retriever", input=query) as step:
        papers = _find_papers(query, limit, use_reranker, report)
        step.update(
            output=[
                {"id": p["id"], "title": p["title"], "sections": [c["section"] for c in p["passages"]]}
                for p in papers
            ]
        )
    return papers


def _find_papers(query: str, limit: int, use_reranker: bool, report) -> list[dict]:
    """The best papers for a query, each with its abstract and its matching passages."""
    papers = {}
    # look wide so one paper can't fill every place; closest first keeps papers in order
    report("Searching the research for the closest passages")
    candidates = retrieve(query, k=30)
    report(f"Found {len(candidates)} passages that might help")
    if use_reranker:
        report("Checking which passages best answer your question")
        candidates = rerank(query, candidates, report)
    report("Choosing the most relevant papers")
    for c in candidates:
        if c["id"] not in papers:
            if len(papers) == limit:
                continue
            papers[c["id"]] = {k: c[k] for k in ("id", "title", "year", "url", "study_type")}
            papers[c["id"]]["passages"] = []
        # the whole abstract is added below, plus a few of the paper's best passages
        if c["section"].lower() != "abstract" and len(papers[c["id"]]["passages"]) < 3:
            papers[c["id"]]["passages"].append(c)
    report("Getting each paper's summary of findings")
    with connect() as db:
        for paper in papers.values():
            rows = db.execute(
                "SELECT content FROM chunks WHERE paper_id = %s AND section ILIKE 'abstract' "
                "ORDER BY id",
                (paper["id"],),
            ).fetchall()
            paper["abstract"] = "\n\n".join(r[0] for r in rows)
    return list(papers.values())


SUMMARY_RULES = """You summarise research for gym beginners using only the supplied papers. \
Each has an abstract and some passages from elsewhere in it.

short_answer: two or three sentences, at most 60 words, in plain English, giving the most \
general answer across all the relevant papers, citing paper numbers like [1] or [1][3]. Go no \
further than the findings: keep "may" and "unclear" as they are.
For "how much", "how many" or "how long" questions, give ONE overall range, from the lowest to \
the highest figure any paper gives for people who train or exercise, including baseline figures \
for regular exercisers and single figures. Leave out figures meant only for people who don't \
exercise (such as the RDA for sedentary adults): don't mention them in short_answer at all. Only \
combine figures in the same unit about the same thing. Never average. Keep short-term phases, such \
as creatine loading, out of the everyday range and mention them separately. Comparison cut-offs \
(such as "more than 60 seconds beat less" or "no extra gain beyond 90") are not a range of \
recommended amounts: report them as the findings they are. If only one exact figure \
exists, give it. Then one sentence on where the benefit levels off or where papers disagree.

papers: one entry for every paper that helps answer the question, leaving out any that don't. \\
Don't include a paper just to have more of them.
- studied: who was studied and how many, at most 25 words.
- did: what was compared or measured, and for how long, at most 35 words.
- found: this paper's results on the question, at most 60 words. Report results, not background \\
from its introduction.
- conclusion: what its authors conclude or recommend, at most 30 words.
- limits: the most important limits, at most 35 words.
Write "Not stated" if the text doesn't say. Never guess.

disagreement: compare what the papers you listed found on the question.
- type "conflict": they address the same outcome in similar people and reach opposite or clearly \
incompatible results.
- type "explained": their results about whether something works, or which is better, differ, and a difference in who was studied, what was \
measured, dose or method is a likely reason.
- type "none": they broadly agree, address different questions, fewer than two papers bear on it, \
or they only give different amounts, ranges or targets (how much, how many, how long), which \
short_answer already combines into one range. Use this when unsure. A paper finding "no clear effect" does not by itself conflict with one \
finding a small effect.
For "conflict" or "explained": explanation is one short sentence of at most 20 words saying what differs \
and, for "explained", the possible reason, without paper numbers. side_a and side_b are the paper \
numbers on each side. For "none", leave explanation empty and both sides empty.

Use plain English. Never include effect sizes, confidence or credible intervals, p-values or \
other statistics; doses, durations and numbers of people are fine. Name results directly rather \
than writing "Paper [1] found". If no paper answers the question, say so in short_answer \
and return no papers.

You are not a medical service. For questions about pain, injury, a health condition, steroids, \
SARMs or other drugs, or extreme dieting, return no papers and use short_answer to say kindly \
that you can't help with this and they should see a doctor or physiotherapist. Creatine, \
caffeine and protein are ordinary supplements and can be answered."""

SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "short_answer": {"type": "string"},
        "papers": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "number": {"type": "integer"},
                    "studied": {"type": "string"},
                    "did": {"type": "string"},
                    "found": {"type": "string"},
                    "conclusion": {"type": "string"},
                    "limits": {"type": "string"},
                },
                "required": ["number", "studied", "did", "found", "conclusion", "limits"],
                "additionalProperties": False,
            },
        },
        "disagreement": {
            "type": "object",
            "properties": {
                "type": {"type": "string", "enum": ["none", "explained", "conflict"]},
                "explanation": {"type": "string"},
                "side_a": {"type": "array", "items": {"type": "integer"}},
                "side_b": {"type": "array", "items": {"type": "integer"}},
            },
            "required": ["type", "explanation", "side_a", "side_b"],
            "additionalProperties": False,
        },
    },
    "required": ["short_answer", "papers", "disagreement"],
    "additionalProperties": False,
}


# what each paper's dropdown shows, in order
FIELDS = [
    ("Who was studied", "studied"),
    ("What they did", "did"),
    ("What they found", "found"),
    ("Authors' conclusion", "conclusion"),
    ("Limits", "limits"),
]


def summarise(question: str, papers: list[dict], report=lambda step, line=True: None) -> dict:
    """Claude's summary in a fixed shape. Titles and links come from our data, not Claude."""
    context = "\n\n".join(
        f'<paper number="{n}" title="{p["title"]}">\n<abstract>\n{p["abstract"]}\n</abstract>\n'
        + "".join(
            f'<passage section="{c["section"]}">\n{c["text"]}\n</passage>\n' for c in p["passages"]
        )
        + "</paper>"
        for n, p in enumerate(papers, 1)
    )
    prompt = f"{context}\n\nQuestion: {question}"
    with observe(
        "summarise", as_type="generation", model="claude-haiku-5-5", input=prompt
    ) as step:
        with anthropic.Anthropic().messages.stream(
            model="claude-haiku-5-5",
            max_tokens=6000,  # caps what one question can cost
            output_config={
                "effort": "medium",
                "format": {"type": "json_schema", "schema": SUMMARY_SCHEMA},
            },
            system=SUMMARY_RULES,
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            written, announced = "", 0
            for piece in stream.text_stream:
                if not written:
                    report("Writing the short answer")
                written += piece
                numbers = re.findall(r'"number"\s*:\s*(\d+)\s*[,}]', written)
                for number in numbers[announced:]:
                    if 1 <= int(number) <= len(papers):
                        report(f"Noting what was found in: {papers[int(number) - 1]['title']}")
                announced = len(numbers)
            response = stream.get_final_message()
        used = response.usage
        step.update(
            output=next((b.text for b in response.content if b.type == "text"), None),
            usage_details={"input": used.input_tokens, "output": used.output_tokens},
            # US$ per million tokens for Haiku 5.5
            cost_details={"input": used.input_tokens * 0.1e-6, "output": used.output_tokens * 0.5e-6},
        )
        if response.stop_reason != "end_turn":
            raise RuntimeError(f"summary stopped early: {response.stop_reason}")
    summary = json.loads(next(b.text for b in response.content if b.type == "text"))
    # drop any paper number that doesn't exist, and repeats
    entries = {e["number"]: e for e in summary["papers"] if 1 <= e["number"] <= len(papers)}
    summary["papers"] = [entries[n] for n in sorted(entries)]
    summary["disagreement"] = check_disagreement(summary)
    renumber(summary, papers)
    return summary


def check_disagreement(summary: dict) -> dict | None:
    """Claude's flag, kept only if it sets two different papers used in the answer against each other."""
    flag = summary["disagreement"]
    used = {e["number"] for e in summary["papers"]}
    side_a, side_b = set(flag["side_a"]) & used, set(flag["side_b"]) & used
    if flag["type"] == "none" or not flag["explanation"].strip() or side_a & side_b:
        return None
    if not (side_a and side_b):
        return None
    return {**flag, "side_a": sorted(side_a), "side_b": sorted(side_b)}


def renumber(summary: dict, papers: list[dict]) -> None:
    """Number the papers used 1, 2, 3..., so skipped ones don't leave gaps.

    Updates the citations to match, and moves the used papers to the front of the list.
    """
    old = [e["number"] for e in summary["papers"]]
    new = {number: n for n, number in enumerate(old, 1)}

    def swap(match: re.Match) -> str:
        found = [int(n) for n in re.findall(r"\d+", match.group())]
        return "".join(f"[{new[n]}]" for n in found if n in new)

    cite = r"\[\d+(?:\s*,\s*\d+)*\]"

    def swap_named(match: re.Match) -> str:  # "Paper 3 found..." written out in words
        number = int(match.group(2))
        return f"{match.group(1)} {new[number]}" if number in new else match.group()

    def update(text: str) -> str:
        return re.sub(r"\b([Pp]aper) (\d+)\b", swap_named, re.sub(cite, swap, text))

    summary["short_answer"] = update(summary["short_answer"])
    flag = summary.get("disagreement")
    if flag:
        flag["explanation"] = update(flag["explanation"])
        for side in ("side_a", "side_b"):
            flag[side] = sorted(new[n] for n in flag[side])
    for entry in summary["papers"]:
        entry["number"] = new[entry["number"]]
        for _, field in FIELDS:
            entry[field] = update(entry[field])
    used = [papers[n - 1] for n in old]
    papers[:] = used + [p for i, p in enumerate(papers, 1) if i not in new]


def study_label(paper: dict) -> str:
    """The kind of study. Titles are checked first, as the database labels are often vague."""
    for text in (paper["title"].lower(), (paper["study_type"] or "").lower()):
        if "meta-analysis" in text or "meta‐analysis" in text:
            return "meta-analysis"
        if "systematic review" in text:
            return "systematic review"
        if "review" in text:
            return "review"
        if "randomi" in text:
            return "randomised trial"
    return "study"


def evidence_line(summary: dict, papers: list[dict]) -> str:
    """How much evidence is behind the answer, counted by code."""
    counts = Counter(study_label(papers[e["number"] - 1]) for e in summary["papers"])
    plural = {"meta-analysis": "meta-analyses", "study": "studies"}
    return " \u00b7 ".join(
        f"{n} {label if n == 1 else plural.get(label, label + 's')}" for label, n in counts.items()
    )


def flag_text(flag: dict) -> str:
    """One line saying how the papers differ, citing both sides."""
    label = "Studies disagree" if flag["type"] == "conflict" else "Results differ"
    side_a, side_b = ("".join(f"[{n}]" for n in flag[s]) for s in ("side_a", "side_b"))
    return f"{label}: {flag['explanation']} {side_a} vs {side_b}"


def ask(question: str) -> None:
    # only the search sees the added research terms; Claude gets the question as typed
    papers = find_papers(expand(question))
    summary = summarise(question, papers)
    print(summary["short_answer"])
    if summary["disagreement"]:
        print("\n" + flag_text(summary["disagreement"]))
    if summary["papers"]:
        print("\nEvidence:", evidence_line(summary, papers))
    for e in summary["papers"]:
        paper = papers[e["number"] - 1]
        print(f"\n[{e['number']}] {paper['title']} ({paper['year']}, {study_label(paper)})")
        for label, field in FIELDS:
            print(f"    {label}: {e[field]}")
        print(f"    {paper['url']}")


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["ingest"]:
            ingest()
        case ["ask", question]:
            ask(question)
        case _:
            sys.exit(__doc__)
