"""Reading paper XML, chunking it, and the labels and citations made by code."""

import xml.etree.ElementTree as ET

import pytest

import rag


def element(xml: str) -> ET.Element:
    return ET.fromstring(xml)


def test_plain_text_drops_citations_tables_and_figures_but_keeps_what_follows():
    node = element(
        '<p>Rest <italic>helps</italic> <xref ref-type="bibr">1</xref> strength'
        "<fig><caption>a figure</caption></fig> and size<table-wrap>numbers</table-wrap>.</p>"
    )
    assert rag.plain_text(node) == "Rest helps strength and size."


def test_plain_text_keeps_links_that_are_not_citations():
    node = element('<p>See <xref ref-type="sec">the methods</xref>.</p>')
    assert rag.plain_text(node) == "See the methods."


@pytest.mark.parametrize("brackets", ["[]", "[ , ]", "(;)", "[–]", "( - )"])
def test_plain_text_removes_brackets_left_empty(brackets):
    assert rag.plain_text(element(f"<p>Rest helps {brackets}.</p>")) == "Rest helps."


def test_plain_text_keeps_brackets_with_words():
    assert rag.plain_text(element("<p>Rest (2 min) helps.</p>")) == "Rest (2 min) helps."


def test_paragraphs_goes_into_subsections_and_skips_the_noise():
    node = element(
        "<sec><p>one</p>"
        "<sec><title>Detail</title><p>two</p></sec>"
        "<sec><title>Funding</title><p>money</p></sec>"
        "<supplementary-material><p>extra</p></supplementary-material>"
        "<list><list-item><p>three</p></list-item></list></sec>"
    )
    assert list(rag.paragraphs(node)) == ["one", "two", "three"]


def article(tmp_path, front: str = "", body: str | None = ""):
    path = tmp_path / "PMC1.xml"
    inner = "" if body is None else f"<body>{body}</body>"
    path.write_text(f"<article><front><article-meta>{front}</article-meta></front>{inner}</article>")
    return path


def test_sections_yields_the_abstract_then_each_section(tmp_path):
    path = article(
        tmp_path,
        front="<abstract><p>A.</p><p>B.</p></abstract>",
        body="<p>Loose.</p><sec><title>Results</title><p>R.</p></sec>"
        "<sec><p>Untitled.</p></sec><sec><title>Conflicts of Interest</title><p>None.</p></sec>"
        "<fig><p>ignored</p></fig>",
    )
    assert list(rag.sections(path)) == [
        ("Abstract", "A.\n\nB."),
        ("Main text", "Loose."),
        ("Results", "R."),
        ("Main text", "Untitled."),
    ]


def test_sections_copes_with_no_abstract_and_no_body(tmp_path):
    assert list(rag.sections(article(tmp_path, body=None))) == []


@pytest.mark.parametrize(
    "name",
    [
        "Funding",
        "Acknowledgements",
        "Author Contributions",
        "Data Availability Statement",
        "Ethics approval",
        "Informed Consent",
        "Abbreviations",
        "Publisher's Note",
        "COMPETING INTERESTS",
    ],
)
def test_administrative_sections_are_skipped(name):
    assert rag.SKIP_SECTIONS.search(name)


@pytest.mark.parametrize("name", ["Introduction", "Methods", "Results", "Discussion", "Conclusions"])
def test_research_sections_are_kept(name):
    assert not rag.SKIP_SECTIONS.search(name)


def test_chunk_of_nothing_is_nothing():
    assert rag.chunk("") == []


def test_chunk_keeps_a_single_sentence_longer_than_the_size_whole():
    assert rag.chunk("x" * 30, size=10) == ["x" * 30]


def test_chunk_loses_no_words():
    text = "\n\n".join(f"Paragraph {n} says something. And more {n}." for n in range(50))
    chunks = rag.chunk(text, size=120)
    assert " ".join(chunks).split() == text.split()
    assert all(len(c) <= 120 for c in chunks)


@pytest.mark.parametrize(
    "title, study_type, expected",
    [
        ("Protein: a meta‐analysis", None, "meta-analysis"),  # unicode hyphen
        ("Creatine", "meta-analysis", "meta-analysis"),
        ("Creatine", "systematic review", "systematic review"),
        ("A narrative review", "meta-analysis", "review"),  # the title wins
        ("Randomized controlled trial of tempo", "", "randomised trial"),
        ("A nonrandomised comparison", "", "study"),
        ("Tempo", "other", "study"),
    ],
)
def test_study_label_precedence(title, study_type, expected):
    assert rag.study_label({"title": title, "study_type": study_type}) == expected


def test_evidence_line_counts_each_kind_with_the_right_plural():
    titles = ["A meta-analysis", "B meta-analysis", "A trial of sets", "Another", "A review"]
    papers = [{"title": t, "study_type": None} for t in titles]
    summary = {"papers": [{"number": n} for n in range(1, 6)]}
    assert rag.evidence_line(summary, papers) == "2 meta-analyses · 2 studies · 1 review"


def test_evidence_line_counts_only_the_papers_used():
    papers = [{"title": t, "study_type": None} for t in ("A review", "B review", "C review")]
    assert rag.evidence_line({"papers": [{"number": 2}]}, papers) == "1 review"
    assert rag.evidence_line({"papers": []}, papers) == ""


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Papers 1 and 3 agree.", "One paper agree."),
        ("It helps. Papers [1], [2] & [3] agree.", "It helps. One paper agree."),
        ("Why? Paper 2 explains.", "Why? One paper explains."),
        ("The paper found 3 sets.", "The paper found 3 sets."),
    ],
)
def test_drop_named_papers_more_forms(text, expected):
    assert rag.drop_named_papers(text) == expected


def test_renumber_updates_every_field_and_splits_grouped_citations():
    papers = [{"id": "a"}, {"id": "b"}, {"id": "c"}]
    entry = {field: "See [2, 3] ." for _, field in rag.FIELDS}
    summary = {
        "short_answer": "Both agree [2, 3]. Gone [1, 9] .",
        "papers": [{**entry, "number": 2}, {**entry, "number": 3}],
        "for_you": [{"suggestion": "Do this [3].", "may_not_fit": "Paper 2 studied men."}],
    }

    rag.renumber(summary, papers)

    assert summary["short_answer"] == "Both agree [1][2]. Gone."
    assert summary["for_you"] == [{"suggestion": "Do this [2].", "may_not_fit": "One paper studied men."}]
    assert all(e[field] == "See [1][2]." for e in summary["papers"] for _, field in rag.FIELDS)
    assert [p["id"] for p in papers] == ["b", "c", "a"]
