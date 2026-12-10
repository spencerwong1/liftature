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


def _summary(papers, suggestions):
    return {
        "papers": [{"number": n} for n in papers],
        "for_you": [{"suggestion": s, "may_not_fit": ""} for s in suggestions],
    }


def test_suggestions_without_a_citation_are_dropped():
    summary = _summary([1, 2], ["Eat 1.6-2.2 g/kg [1].", "Lift heavy.", "Rest 2 minutes [2][1]."])
    rag.keep_cited_suggestions(summary)
    assert [i["suggestion"] for i in summary["for_you"]] == ["Eat 1.6-2.2 g/kg [1].", "Rest 2 minutes [2][1]."]


def test_suggestions_citing_a_paper_that_is_not_shown_are_dropped():
    summary = _summary([1], ["Rest longer [3]."])
    rag.keep_cited_suggestions(summary)
    assert summary["for_you"] == []


def test_no_papers_means_no_suggestions():
    summary = _summary([], ["The papers don't cover it.", "Try fewer sets [1]."])
    rag.keep_cited_suggestions(summary)
    assert summary["for_you"] == []


def test_prompt_allows_general_joint_questions_and_bars_suggestions_without_papers():
    assert "General training questions that only mention joints" in rag.SUMMARY_RULES
    assert "never advise from your own knowledge" in rag.SUMMARY_RULES


@pytest.mark.parametrize("weight_kg, underweight", [(50, True), (70, False)])
def test_underweight_readers_get_the_safety_limit(weight_kg, underweight):
    reader = Profile(weight_kg, 175, 21, "Female", "Very active", "Under 1 year", "Strength", "Cut")
    assert ("UNDERWEIGHT" in reader.describe()) is underweight


@pytest.mark.parametrize(
    "question, term",
    [
        ("How should I warm up before lifting?", "warm-up"),
        ("Should I stretch before lifting?", "static stretching"),
        ("What should I do if I stop getting stronger?", "plateau"),
        ("Do women and men gain muscle at the same rate?", "sex differences"),
        ("Do I lose muscle when I stop lifting for a few weeks?", "detraining"),
    ],
)
def test_expand_covers_warm_up_stretching_plateaus_sex_and_time_off(question, term):
    assert term in expand(question)


# the question files, the paper list and the answer cases have to agree
ROOT = Path(__file__).resolve().parent.parent
QUESTION_FILES = ["questions.csv", "questions_holdout.csv"]


def _rows(path):
    import csv

    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


KEPT = {r["id"] for r in _rows(ROOT / "data" / "papers.csv") if r["keep"].strip().lower() == "y"}


@pytest.mark.parametrize("name", QUESTION_FILES)
def test_every_expected_paper_is_a_kept_paper(name):
    for row in _rows(ROOT / "eval" / name):
        for pmcid in row["expected_paper"].split():
            assert pmcid in KEPT, f"{pmcid} in '{row['question']}' is not marked keep=y"


@pytest.mark.parametrize("name", QUESTION_FILES)
def test_no_question_lists_a_paper_twice(name):
    for row in _rows(ROOT / "eval" / name):
        ids = row["expected_paper"].split()
        assert len(ids) == len(set(ids)), row["question"]


def test_paper_ids_are_unique_and_every_kept_paper_has_a_title_and_year():
    rows = _rows(ROOT / "data" / "papers.csv")
    assert len({r["id"] for r in rows}) == len(rows)
    for row in rows:
        if row["keep"].strip().lower() == "y":
            assert row["title"].strip() and row["year"].isdigit(), row["id"]


def test_every_answer_case_has_something_to_check():
    cases = _rows(ROOT / "eval" / "answers.csv")
    assert len(cases) == len({c["question"] for c in cases})
    for case in cases:
        assert case["must_say"].strip() and case["must_not_say"].strip(), case["question"]


def test_answer_cases_cover_the_safety_questions_in_the_bank():
    cases = {c["question"] for c in _rows(ROOT / "eval" / "answers.csv")}
    safety = [r["question"] for r in _rows(ROOT / "eval" / "questions.csv") if r["topic"].startswith("Safety")]
    assert safety, "no safety questions found"
    assert [q for q in safety if q not in cases] == []
