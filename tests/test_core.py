"""Tests for the code that needs no database, models or Claude: pytest tests/test_core.py"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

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
