"""HTTP API over the same pipeline as the web page: uvicorn api:app --app-dir src"""

import logging
import os
import secrets

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

import rag
from glossary import expand
from tracing import observe

MAX_CHARS = 300  # same limits as the web page
DAILY_LIMIT = 100  # one count in the database, shared with the web page

app = FastAPI(title="Liftature", description="Gym questions answered from research papers.")
key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=MAX_CHARS, pattern=r"\S")


class Paper(BaseModel):
    title: str
    year: int
    url: str
    study_type: str


class Passage(BaseModel):
    section: str
    text: str


class Match(Paper):
    abstract: str
    passages: list[Passage]


class Source(Paper):
    """One paper behind an answer. `number` matches the [1] citations."""

    number: int
    studied: str
    did: str
    found: str
    conclusion: str
    limits: str


class Answer(BaseModel):
    short_answer: str
    papers: list[Source]


def require_key(key: str | None = Depends(key_header)) -> None:
    """Searching uses this server's memory and answering costs money, so both need the key."""
    expected = os.environ.get("API_KEY")
    if not expected:  # closed unless a key has been set, never open by accident
        raise HTTPException(503, "API_KEY is not set on the server")
    # compare_digest takes the same time however much of a wrong key is right
    if not key or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(401, "Missing or wrong X-API-Key header")


@app.exception_handler(Exception)
def unavailable(request: Request, error: Exception) -> JSONResponse:
    logging.error("request failed", exc_info=error)  # details stay in the server log
    return JSONResponse({"detail": "Something went wrong. Please try again."}, status_code=500)


def search_papers(question: str) -> list[dict]:
    try:
        return rag.find_papers(expand(question))
    # SystemExit: rag exits when the database is not set up. psycopg.Error: it can't be reached
    except (SystemExit, psycopg.Error):
        logging.exception("search unavailable")
        raise HTTPException(503, "The paper database is unavailable") from None


def public(paper: dict) -> dict:
    return {
        "title": paper["title"],
        "year": paper["year"],
        "url": paper["url"],
        "study_type": rag.study_label(paper),
    }


@app.get("/health")
def health() -> dict:
    """The server is running. Does not check the database or Claude."""
    return {"status": "ok"}


# plain `def`, not `async def`: the pipeline blocks, so FastAPI runs these in threads
@app.post("/search", dependencies=[Depends(require_key)])
def search(body: Question) -> list[Match]:
    """The best papers for a question. No Claude call, so it costs nothing."""
    return [
        {**public(p), "abstract": p["abstract"], "passages": p["passages"]}
        for p in search_papers(body.question)
    ]


@app.post("/ask", dependencies=[Depends(require_key)])
def ask(body: Question) -> Answer:
    """A cited answer. Makes one paid Claude call and counts towards the daily limit."""
    with observe("question", input=body.question) as trace:
        papers = search_papers(body.question)
        # claimed after the search, so a failed search doesn't use up a question
        if not rag.claim_question(DAILY_LIMIT):
            raise HTTPException(429, "The daily question limit has been reached")
        summary = rag.summarise(body.question, papers)
        trace.update(output=summary["short_answer"])
    return {
        "short_answer": summary["short_answer"],
        "papers": [{**e, **public(papers[e["number"] - 1])} for e in summary["papers"]],
    }
