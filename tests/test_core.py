"""Tests for the code that needs no database, models or Claude: pytest tests/test_core.py"""

import json
import sys
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import rag
from glossary import expand
from reader import Profile


def feed(pieces, count=5):
    read = rag.thinking_progress(count)
    return [read(piece) for piece in pieces]


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Paper 2 is a trial.", [2]),
        ("Papers 1, 3, and 4 are reviews.", [1, 3, 4]),
        ("Rest helps [2][5].", [2, 5]),
        ("See [1, 3] here.", [1, 3]),
        ("The fourth paper's findings, then for the Second paper, more.", [4, 2]),
        ("The first sentence of the sixth paper.", []),
        ("Paper 0, paper 9 and [30] do not exist.", []),
        ("They ate 1.6 g per kg for 12 weeks.", []),
    ],
)
def test_thinking_names_papers(text, expected):
    assert feed([text])[0][0] == expected


def test_thinking_announces_each_paper_once():
    found = feed(["Paper 1 is a trial. ", "Back to paper 1 and [1]. ", "Paper 2 too."])
    assert [new for new, _ in found] == [[1], [], [2]]


def test_thinking_waits_for_the_whole_number():
    found = feed(["Paper 1", "2 is long. ", "Paper [", "3] agrees."], count=12)
    assert [new for new, _ in found] == [[], [12], [], [3]]


def test_comparing_starts_once_when_a_paragraph_names_no_paper():
    found = feed(["The first pa", "per is a trial.\n", "\nSettling the range", ".\n\n", "More.\n\n"])
    assert [started for _, started in found] == [False, False, False, True, False]


def test_one_paper_is_never_compared():
    assert not any(started for _, started in feed(["Settling the range.\n\n"], count=1))


class FakeStream:
    """Stands in for the Claude client and its stream, so no call is made."""

    def __init__(self, events, text):
        self.events, self.text, self.requests = events, text, []

    def stream(self, **request):
        self.requests.append(request)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *error):
        return False

    def __iter__(self):
        return iter(self.events)

    def get_final_message(self):
        return SimpleNamespace(
            content=[SimpleNamespace(type="thinking"), SimpleNamespace(type="text", text=self.text)],
            usage=SimpleNamespace(input_tokens=1, output_tokens=1),
            stop_reason="end_turn",
        )


def test_summarise_reports_thinking_steps_without_the_thinking(monkeypatch, caplog, capsys):
    entry = {field: "Not stated" for _, field in rag.FIELDS}
    text = json.dumps({"short_answer": "It helps [1].", "papers": [{"number": 1, **entry}], "for_you": []})
    events = [
        SimpleNamespace(type="thinking", thinking="The SECRET reader. The second paper is a review.\n\n"),
        SimpleNamespace(type="thinking", thinking="Paper 1 is a trial, paper 7 is not here.\n\n"),
        SimpleNamespace(type="thinking", thinking="I'm settling the range.\n\n"),
        SimpleNamespace(type="text", text=text),
    ]
    fake = FakeStream(events, text)
    monkeypatch.setattr(rag.anthropic, "Anthropic", lambda: SimpleNamespace(messages=fake))
    logged = []

    @contextmanager
    def record(name, **details):
        logged.append(details)
        yield SimpleNamespace(update=lambda **more: logged.append(more))

    monkeypatch.setattr(rag, "observe", record)
    papers = [{"title": title, "abstract": "", "passages": []} for title in ("First", "Second")]
    steps = []

    rag.summarise("Does it help?", papers, report=lambda step, line=True: steps.append(step), profile="SECRET")

    assert steps == [
        "Weighing: Second",
        "Weighing: First",
        "Comparing what the studies found",
        "Drafting the short answer",
        "Extracting findings from: First",
    ]
    assert len(fake.requests) == 1
    assert fake.requests[0]["thinking"] == {"type": "adaptive", "display": "summarized"}
    printed = capsys.readouterr()
    assert "SECRET" not in str(steps) + str(logged) + caplog.text + printed.out + printed.err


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
