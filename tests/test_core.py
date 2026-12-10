"""Tests for the code that needs no database, models or Claude: pytest tests/test_core.py"""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import agent
import rag
from glossary import expand
from reader import Profile


def test_chunk_groups_whole_paragraphs_up_to_the_size():
    assert rag.chunk("aaaa\n\nbbbb\n\ncccc", size=10) == ["aaaa\n\nbbbb", "cccc"]


def test_chunk_splits_a_long_paragraph_at_sentence_ends():
    assert rag.chunk("One two. Three four. Five six.", size=12) == [
        "One two.",
        "Three four.",
        "Five six.",
    ]


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Paper [3] says rest helps.", "One paper says rest helps."),
        ("As seen in paper 4, it helps.", "As seen in one paper, it helps."),
        ("Rest helps [1][2].", "Rest helps [1][2]."),
    ],
)
def test_drop_named_papers(text, expected):
    assert rag.drop_named_papers(text) == expected


def test_renumber_keeps_citations_matched_to_papers():
    papers = [{"id": "a"}, {"id": "b"}, {"id": "c"}]
    entry = {field: "Not stated" for _, field in rag.FIELDS}
    summary = {
        "short_answer": "Longer rest helps [3]. Unused [2].",
        "papers": [{**entry, "number": 1}, {**entry, "number": 3}],
        "for_you": [],
    }

    rag.renumber(summary, papers)

    # paper "c" was cited as 3 and is now 2; the unused "b" moves to the end
    assert [e["number"] for e in summary["papers"]] == [1, 2]
    assert summary["short_answer"] == "Longer rest helps [2]. Unused."
    assert [p["id"] for p in papers] == ["a", "c", "b"]


@pytest.mark.parametrize(
    "title, study_type, expected",
    [
        ("Protein: a systematic review and meta-analysis", None, "meta-analysis"),
        ("Sleep and strength: a systematic review", "journal article", "systematic review"),
        ("Creatine for lifters", "review-article", "review"),
        ("A randomised trial of rest intervals", None, "randomised trial"),
        ("A non-randomised trial of rest intervals", None, "study"),
    ],
)
def test_study_label(title, study_type, expected):
    assert rag.study_label({"title": title, "study_type": study_type}) == expected


def test_expand_adds_research_terms_after_the_question():
    assert expand("Do ice baths help?") == "Do ice baths help? (cold water immersion)"


def test_expand_leaves_other_questions_alone():
    assert expand("How much protein do I need?") == "How much protein do I need?"


@pytest.mark.parametrize("weight_kg, underweight", [(50, True), (70, False)])
def test_underweight_readers_get_the_safety_limit(weight_kg, underweight):
    reader = Profile(weight_kg, 175, 21, "Female", "Very active", "Under 1 year", "Strength", "Cut")
    assert ("UNDERWEIGHT" in reader.describe()) is underweight


def papers(*ids):
    return [{"id": i, "title": i, "year": 2026, "abstract": "text"} for i in ids]


def reply(stop_reason, *queries):
    content = [
        SimpleNamespace(type="tool_use", id=f"call-{n}", input={"query": q}) for n, q in enumerate(queries)
    ]
    usage = SimpleNamespace(input_tokens=1, output_tokens=1)
    return SimpleNamespace(stop_reason=stop_reason, content=content, usage=usage)


@pytest.fixture
def fake_agent(monkeypatch):
    """Run agent.research with made-up searches and made-up Claude replies: no database, no cost."""

    def run(*replies, question="q"):
        calls, waiting = [], list(replies)

        def create(**request):
            calls.append(request)
            answer = waiting.pop(0)
            if isinstance(answer, Exception):
                raise answer
            return answer

        client = SimpleNamespace(messages=SimpleNamespace(create=create))
        monkeypatch.setattr(agent.anthropic, "Anthropic", lambda **_: client)
        monkeypatch.setattr(
            rag, "find_papers", lambda query, **_: papers(*(f"{query}{n}" for n in range(1, 6)))
        )
        monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
        return agent.research(question), calls

    return run


def ids(result):
    return [p["id"] for p in result.papers]


def test_agent_keeps_the_first_search_when_claude_is_satisfied(fake_agent):
    result, calls = fake_agent(reply("end_turn"))
    assert ids(result) == ["q1", "q2", "q3", "q4", "q5"]
    assert (result.queries, result.failed, len(calls)) == ([], False, 1)


def test_agent_searches_again_and_takes_papers_from_each_search(fake_agent):
    result, calls = fake_agent(reply("tool_use", "b"), reply("end_turn"))
    assert ids(result) == ["q1", "b1", "q2", "b2", "q3"]
    assert result.queries == ["b"]
    assert calls[1]["messages"][-1]["content"][0]["tool_use_id"] == "call-0"


def test_agent_stops_at_the_search_limit(fake_agent):
    result, calls = fake_agent(reply("tool_use", "b", "c", "d"))
    assert result.queries == ["b", "c"]
    assert ids(result) == ["q1", "b1", "c1", "q2", "b2"]
    assert len(calls) == 1


def test_agent_stops_at_the_call_limit(fake_agent):
    result, calls = fake_agent(reply("tool_use", ""), reply("tool_use", ""))
    assert (result.queries, len(calls)) == ([], 2)


def test_agent_failure_still_returns_the_first_search(fake_agent):
    result, _ = fake_agent(RuntimeError("down"))
    assert result.failed
    assert ids(result) == ["q1", "q2", "q3", "q4", "q5"]
