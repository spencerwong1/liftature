"""The committed data files agree with each other, so a typo can't quietly lower a score."""

import csv
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def read(path: str) -> list[dict]:
    with (ROOT / path).open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


PAPERS = read("data/papers.csv")
KEPT = {p["id"] for p in PAPERS if p["keep"].strip().lower() == "y"}


def test_paper_ids_are_unique():
    ids = [p["id"] for p in PAPERS]
    assert len(ids) == len(set(ids))


def test_every_kept_paper_can_be_ingested():
    for paper in PAPERS:
        if paper["id"] in KEPT:
            assert paper["title"] and paper["url"].startswith("https://"), paper["id"]
            int(paper["year"])  # ingest converts it
            assert paper["license"].startswith("cc by"), paper["id"]  # an open licence


@pytest.mark.parametrize("name", ["eval/questions.csv", "eval/questions_holdout.csv"])
def test_expected_papers_are_in_the_library(name):
    missing = {
        (row["question"], pmcid)
        for row in read(name)
        for pmcid in row["expected_paper"].split()
        if pmcid not in KEPT
    }
    assert not missing


def test_every_answer_case_is_complete():
    for case in read("eval/answers.csv"):
        assert case["question"] and case["reader"] and case["must_say"] and case["must_not_say"]
        assert len(case["question"]) <= 300
