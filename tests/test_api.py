"""API tests with the search, Claude and the daily limit faked: pytest tests/test_api.py"""

import sys
from pathlib import Path

import psycopg
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fastapi.testclient import TestClient

import api
import rag

KEY = {"X-API-Key": "test-key"}
BODY = {"question": "How long should I rest?"}


def paper() -> dict:
    return {
        "id": "PMC1",
        "title": "Rest intervals: a meta-analysis",
        "year": 2024,
        "url": "https://example.org/PMC1",
        "study_type": None,
        "abstract": "About rest.",
        "passages": [{"id": "PMC1", "section": "Results", "text": "Longer was better."}],
    }


@pytest.fixture
def client(monkeypatch):
    """No test here reaches the database, the models, Claude or Langfuse."""
    monkeypatch.setenv("API_KEY", "test-key")
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.setattr(rag, "find_papers", lambda query: [paper()])
    monkeypatch.setattr(rag, "claim_question", lambda limit: True)
    entry = dict.fromkeys(["studied", "did", "found", "conclusion", "limits"], "x")
    summary = {"short_answer": "Rest 2 minutes [1].", "papers": [{"number": 1, **entry}]}
    monkeypatch.setattr(rag, "summarise", lambda question, papers: summary)
    return TestClient(api.app, raise_server_exceptions=False)


def fail(*_):
    raise AssertionError("should not have been called")


def test_health_needs_no_key(client):
    assert client.get("/health").json() == {"status": "ok"}


@pytest.mark.parametrize("path", ["/search", "/ask"])
@pytest.mark.parametrize("headers", [{}, {"X-API-Key": "wrong"}])
def test_a_missing_or_wrong_key_is_refused(client, monkeypatch, path, headers):
    monkeypatch.setattr(rag, "find_papers", fail)
    assert client.post(path, json=BODY, headers=headers).status_code == 401


def test_with_no_key_set_the_server_stays_closed(client, monkeypatch):
    monkeypatch.delenv("API_KEY")
    assert client.post("/ask", json=BODY, headers=KEY).status_code == 503


@pytest.mark.parametrize("question", ["", "   ", "a" * 301])
def test_bad_questions_are_rejected_before_any_work(client, monkeypatch, question):
    monkeypatch.setattr(rag, "find_papers", fail)
    assert client.post("/ask", json={"question": question}, headers=KEY).status_code == 422


def test_search_returns_papers(client):
    [found] = client.post("/search", json=BODY, headers=KEY).json()
    assert found["study_type"] == "meta-analysis"
    assert found["passages"] == [{"section": "Results", "text": "Longer was better."}]


def test_ask_joins_each_source_to_its_title_and_link(client):
    answer = client.post("/ask", json=BODY, headers=KEY).json()
    assert answer["short_answer"] == "Rest 2 minutes [1]."
    assert answer["papers"][0]["url"] == "https://example.org/PMC1"


def test_at_the_daily_limit_claude_is_not_called(client, monkeypatch):
    monkeypatch.setattr(rag, "claim_question", lambda limit: False)
    monkeypatch.setattr(rag, "summarise", fail)
    assert client.post("/ask", json=BODY, headers=KEY).status_code == 429


@pytest.mark.parametrize("error", [SystemExit("DATABASE_URL is not set"), psycopg.OperationalError()])
def test_a_missing_database_gives_503(client, monkeypatch, error):
    def missing(query):
        raise error

    monkeypatch.setattr(rag, "find_papers", missing)
    assert client.post("/ask", json=BODY, headers=KEY).status_code == 503


def test_errors_do_not_leak_details(client, monkeypatch):
    def broken(question, papers):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(rag, "summarise", broken)
    response = client.post("/ask", json=BODY, headers=KEY)
    assert response.status_code == 500
    assert "secret detail" not in response.text
