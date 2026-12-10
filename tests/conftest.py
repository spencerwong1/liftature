"""Shared by every test. Nothing here may reach Claude, the real database or the internet."""

import urllib.request

import anthropic
import psycopg
import pytest

import rag  # imported first: it loads .env.local, which the fixture below then removes
import tracing

SECRETS = (
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
    "DATABASE_URL",
    "LANGFUSE_PUBLIC_KEY",
    "LANGFUSE_SECRET_KEY",
    "COUNT_VISITS",
    "API_KEY",
)


def blocked(name: str):
    def refuse(*args, **kwargs):
        raise AssertionError(f"a test tried to use the real {name}")

    return refuse


@pytest.fixture(autouse=True)
def isolated(monkeypatch, request):
    """A test that forgets a fake fails here instead of spending money or changing live data."""
    for name in SECRETS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(anthropic, "Anthropic", blocked("Claude API"))
    monkeypatch.setattr(urllib.request, "urlopen", blocked("network"))
    monkeypatch.setattr(rag, "TextEmbedding", blocked("embedding model"))
    monkeypatch.setattr(rag, "TextCrossEncoder", blocked("reranking model"))
    if not request.node.get_closest_marker("database"):
        monkeypatch.setattr(psycopg, "connect", blocked("database"))
    for cached in (rag.embedder, rag.reranker, tracing._client):
        cached.cache_clear()


class FakeDB:
    """Stands in for a connection and its cursor: records the SQL and returns canned rows."""

    def __init__(self):
        self.calls = []  # (sql, parameters)
        self.rows = lambda sql, params: []

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def cursor(self, **_):
        return self

    def execute(self, sql, params=None):
        self.calls.append((sql, params))
        self._result = self.rows(sql, params)
        return self

    def executemany(self, sql, params):
        self.calls.append((sql, list(params)))

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


@pytest.fixture
def db(monkeypatch):
    fake = FakeDB()
    monkeypatch.setattr(rag, "connect", lambda: fake)
    return fake
