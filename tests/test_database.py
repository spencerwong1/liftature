"""The real SQL, against a throwaway Postgres with pgvector.

These DELETE rows, so they only run when TEST_DATABASE_URL points at a local database.
DATABASE_URL (the live one) is never used.

    docker run --rm -d -p 5433:5432 -e POSTGRES_PASSWORD=test pgvector/pgvector:pg17
    TEST_DATABASE_URL=postgresql://postgres:test@localhost:5433/postgres pytest tests/test_database.py
"""

import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import psycopg
import pytest

import feedback
import rag

URL = os.environ.get("TEST_DATABASE_URL")
SCHEMA = Path(__file__).resolve().parent.parent / "schema.sql"

pytestmark = [
    pytest.mark.database,
    pytest.mark.skipif(not URL, reason="TEST_DATABASE_URL is not set"),
]


@pytest.fixture
def database(monkeypatch):
    """An empty database with the project's schema."""
    host = psycopg.conninfo.conninfo_to_dict(URL).get("host", "")
    if not (host in ("", "localhost", "127.0.0.1") or host.startswith("/")):
        pytest.fail("TEST_DATABASE_URL must be a local database: these tests delete data")
    with psycopg.connect(URL) as db:
        db.execute("DROP TABLE IF EXISTS chunks, papers, daily_usage, daily_visits, feedback")
        db.execute(SCHEMA.read_text())
    monkeypatch.setenv("DATABASE_URL", URL)

    def query(sql, params=None):
        with psycopg.connect(URL) as db:
            return db.execute(sql, params).fetchall()

    return query


def vector(position: int) -> np.ndarray:
    v = np.zeros(384)
    v[position] = 1.0
    return v


def test_ingest_then_search_finds_the_closest_paper(monkeypatch, database, tmp_path):
    (tmp_path / "raw").mkdir()
    rows = ["keep,id,year,study_type,title,authors,license,url"]
    for n, topic in enumerate(["rest", "sleep"]):
        rows.append(f"y,PMC{n},2024,review,About {topic},A,cc by,https://example.org/{n}")
        (tmp_path / "raw" / f"PMC{n}.xml").write_text(
            f"<article><front><article-meta><abstract><p>Abstract on {topic}.</p></abstract>"
            f"</article-meta></front><body><sec><title>Results</title><p>{topic} helps.</p></sec></body></article>"
        )
    (tmp_path / "papers.csv").write_text("\n".join(rows) + "\n")
    monkeypatch.setattr(rag, "DATA", tmp_path)
    monkeypatch.setattr(
        rag,
        "embedder",
        lambda: SimpleNamespace(
            passage_embed=lambda texts, batch_size: [vector("sleep" in t) for t in texts],
            query_embed=lambda q: [vector("sleep" in q)],
        ),
    )

    rag.ingest()
    rag.ingest()  # running it again replaces the data instead of doubling it

    assert database("SELECT count(*) FROM chunks") == [(4,)]
    [first, second] = rag.find_papers("sleep", use_reranker=False)
    assert (first["id"], first["abstract"]) == ("PMC1", "Abstract on sleep.")
    assert [c["text"] for c in first["passages"]] == ["sleep helps."]
    assert second["id"] == "PMC0"


def test_the_daily_limit_holds_when_visitors_arrive_together(database):
    with ThreadPoolExecutor(8) as pool:
        claimed = list(pool.map(lambda _: rag.claim_question(5), range(20)))
    assert claimed.count(True) == 5
    assert database("SELECT questions FROM daily_usage") == [(5,)]


def test_visits_add_up(monkeypatch, database):
    monkeypatch.setenv("COUNT_VISITS", "1")
    rag.count_visit()
    rag.count_visit()
    assert database("SELECT visits FROM daily_visits") == [(2,)]


def test_reports_are_saved_and_read_back_newest_first(database):
    with psycopg.connect(URL) as db:
        db.execute("DROP TABLE feedback")  # save creates the table on first use
    first = feedback.save("Slow or stuck", "first", "", "", "", "", "")
    second = feedback.save("Something else", "'; DROP TABLE feedback; --", "a@b.co", "q", "a", "p", "answer")
    newest, oldest = feedback.latest(10)
    assert (newest[0], oldest[0]) == (second, first)
    assert newest[3] == "'; DROP TABLE feedback; --"
    assert oldest[4:] == (None, None, None, None, None)
