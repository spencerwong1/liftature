"""The command-line scripts: collecting, downloading, scoring the search and saving answers."""

import csv
import io
import json
import urllib.request
import xml.etree.ElementTree as ET

import pytest

import collect
import download
import evaluate
import rag
import test_answers as answers_script  # src/test_answers.py: a script, not a test file


@pytest.fixture
def web(monkeypatch):
    """Fake urlopen: each request takes the next reply (bytes, or an error to raise)."""
    replies, requested, waits = [], [], []

    def urlopen(url, timeout):
        requested.append(url)
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return io.BytesIO(reply)

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    monkeypatch.setattr("time.sleep", waits.append)
    return replies, requested, waits


# --- collect ---


def results(*papers) -> bytes:
    return json.dumps({"resultList": {"result": list(papers)}}).encode()


def test_search_retries_with_longer_waits(web):
    replies, requested, waits = web
    replies += [OSError(), b"not json", results({"pmcid": "PMC1"})]
    assert collect.search("creatine", size=3) == [{"pmcid": "PMC1"}]
    assert waits == [5, 10]
    assert "query=creatine" in requested[0] and "pageSize=3" in requested[0]


def test_search_gives_up_after_four_tries(web):
    replies, requested, waits = web
    replies += [b"{}"] * 4
    with pytest.raises(KeyError):
        collect.search("q")
    assert len(requested) == 4 and waits == [5, 10, 15]


@pytest.mark.parametrize(
    "types, expected",
    [
        (["Review", "Meta-Analysis"], "meta-analysis"),
        (["Systematic Review"], "systematic review"),
        (["review-article"], "review"),
        (["Journal Article"], "other"),
    ],
)
def test_collect_study_type(types, expected):
    assert collect.study_type({"pubTypeList": {"pubType": types}}) == expected
    assert collect.study_type({}) == "other"


def read(path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_collect_keeps_existing_marks_and_adds_each_new_paper_once(monkeypatch, tmp_path, capsys):
    path = tmp_path / "data" / "papers.csv"
    monkeypatch.setattr(collect, "CSV", path)
    new = {"pmcid": "PMC2", "pubYear": "2025", "title": "New", "authorString": "A", "license": "cc by"}
    monkeypatch.setattr(collect, "search", lambda query, size: [new, {"title": "no full text"}])

    collect.main()
    [first] = read(path)
    assert (first["id"], first["keep"], first["url"]) == (
        "PMC2",
        "",
        "https://europepmc.org/article/PMC/PMC2",
    )

    # mark it, then run again: the mark must not be lost
    path.write_text(path.read_text().replace("\n,", "\ny,"))
    collect.main()
    assert [r["keep"] for r in read(path)] == ["y"]
    assert "1 papers in" in capsys.readouterr().out


# --- download ---


def test_fetch_returns_valid_xml_and_retries_broken_xml(web):
    replies, requested, waits = web
    replies += [b"<article>", b"<article/>"]
    assert download.fetch("PMC9") == b"<article/>"
    assert requested[0].endswith("/PMC9/fullTextXML") and waits == [5]


def test_fetch_gives_up_after_four_tries(web):
    replies, _, waits = web
    replies += [b"<cut off"] * 4
    with pytest.raises(ET.ParseError):
        download.fetch("PMC9")
    assert waits == [5, 10, 15]


def test_download_skips_what_it_has_and_reports_failures(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(download, "DATA", tmp_path)
    monkeypatch.setattr(download, "RAW", tmp_path / "raw")
    (tmp_path / "papers.csv").write_text("keep,id\ny,PMC1\nY,PMC2\ny,PMC3\nn,PMC4\n")
    (tmp_path / "raw").mkdir()
    (tmp_path / "raw" / "PMC1.xml").write_text("<old/>")

    def fetch(pmcid):
        if pmcid == "PMC3":
            raise OSError("offline")
        return b"<article/>"

    monkeypatch.setattr(download, "fetch", fetch)
    download.main()

    assert (tmp_path / "raw" / "PMC1.xml").read_text() == "<old/>"
    assert sorted(p.name for p in (tmp_path / "raw").iterdir()) == ["PMC1.xml", "PMC2.xml"]
    out = capsys.readouterr().out
    assert "2 of 3 papers" in out and "Run again to retry: PMC3" in out


# --- evaluate ---


@pytest.fixture
def questions(monkeypatch, tmp_path):
    path = tmp_path / "questions.csv"
    path.write_text(
        "question,expected_paper\ncardio?,a b\nrest?,c\nnothing?,z\nunlabelled?,\n",
        encoding="utf-8-sig",
    )
    monkeypatch.setattr(evaluate, "QUESTIONS", path)
    found = {"cardio?": ["a", "x"], "rest?": ["x", "c"], "nothing?": ["x", "y"], "warm up": []}
    calls = []

    def find(query, use_reranker):
        calls.append((query, use_reranker))
        return [{"id": i} for i in found[query.split(" (")[0].removeprefix("reworded ")]]

    monkeypatch.setattr(rag, "find_papers", find)
    return calls


def test_evaluate_scores_ranks_precision_and_recall(questions, capsys):
    evaluate.main([])
    out = capsys.readouterr().out
    assert "Questions scored: 3  (with reranker)" in out
    assert "Right paper first:        33%" in out
    assert "Right paper in top 3:     67%" in out
    assert "MRR:                      0.50" in out
    assert "Relevant papers found:    50%" in out  # 1/2, 1/1 and 0/1
    assert "Share of 3 that's useful: 33%" in out
    assert "not first: rest? (rank 2)" in out and "not first: nothing? (rank None)" in out
    assert questions[1] == ("cardio? (aerobic exercise, concurrent training)", True)


def test_evaluate_flags_turn_off_the_glossary_and_reranker(questions):
    evaluate.main(["--no-rerank", "--no-glossary"])
    assert questions[1] == ("cardio?", False)


def test_evaluate_only_calls_claude_when_asked_to_rewrite(monkeypatch, questions):
    asked = []
    monkeypatch.setattr(rag, "rewrite", lambda q: asked.append(q) or f"reworded {q}")
    evaluate.main([])
    assert asked == []
    evaluate.main(["--rewrite", "--no-glossary"])
    assert asked == ["cardio?", "rest?", "nothing?"]


# --- saved answers ---


def test_answers_report_lists_each_case_with_its_checks(monkeypatch, tmp_path):
    monkeypatch.setattr(answers_script, "EVAL", tmp_path)
    (tmp_path / "answers.csv").write_text(
        "question,reader,must_say,must_not_say\nHow much protein?,beginner,a range,statistics\n"
    )
    paper = {"title": "Protein: a review", "study_type": None}
    monkeypatch.setattr(rag, "find_papers", lambda query: [paper])
    entry = {"number": 1, **{field: f"the {field}" for _, field in rag.FIELDS}}
    monkeypatch.setattr(
        rag,
        "summarise",
        lambda q, p, profile: {
            "short_answer": "Plenty [1].",
            "for_you": [{"suggestion": "Eat 112 g [1].", "may_not_fit": ""}],
            "papers": [entry],
        },
    )

    answers_script.main()

    [report] = (tmp_path / "reports").iterdir()
    text = report.read_text(encoding="utf-8")
    assert "## 1. How much protein? (beginner)" in text
    assert "**Must say:** a range" in text and "**Must not say:** statistics" in text
    assert "**For you:** Eat 112 g [1].  *(might not fit: n/a)*" in text
    assert "**[1] Protein: a review** (review)" in text and "- Limits: the limits" in text
    assert "- [1] Protein: a review" in text
