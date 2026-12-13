"""The figure check: a sentence stays only if its figures are in the papers it cites."""

import pytest

import grounding

PROFILE = "Age 21, sex: Male, 70 kg, 175 cm\nActivity: Moderately active"


def paper(abstract: str, *passages: str) -> dict:
    return {"title": "A paper", "abstract": abstract, "passages": [{"text": t} for t in passages]}


def entry(number: int, **fields) -> dict:
    blank = {"studied": "", "did": "", "found": "", "conclusion": "", "limits": ""}
    return {"number": number, **blank, **fields}


def answer(short: str, papers=(), for_you=()) -> dict:
    return {"short_answer": short, "papers": list(papers), "for_you": list(for_you)}


def checked(summary: dict, papers: list[dict], profile=None) -> tuple[dict, int]:
    return summary, grounding.enforce(summary, papers, profile)


# --- reading figures ---


def test_figures_read_digits_words_and_thousands_but_not_citations():
    found = grounding.figures("Forty-five men, 1,036 people, 2.5 g, twelve weeks [3][14].")
    assert found == {45.0, 1036.0, 2.5, 12.0}


def test_the_word_one_is_not_a_figure_when_it_counts_papers():
    assert grounding.figures("one review and 3 trials", skip_one=True) == {3.0}
    assert grounding.figures("one review and 3 trials") == {1.0, 3.0}


def test_a_range_shares_its_unit_and_a_decade_is_not_seconds():
    assert grounding.with_units("1.6-2.2 g/kg") == {(1.6, "g"), (2.2, "g")}
    assert grounding.with_units("a 12-week trial of men in their 20s") == {(12.0, "week")}
    assert grounding.with_units("rest 90 s") == {(90.0, "s")}


# --- the short answer ---


def test_a_figure_that_is_in_the_cited_paper_stays():
    summary, removed = checked(answer("Rest for 90 seconds [1]."), [paper("Rests of 90 s were studied.")])
    assert removed == 0
    assert summary["short_answer"] == "Rest for 90 seconds [1]."


def test_a_made_up_figure_removes_its_sentence_and_only_that_sentence():
    summary, removed = checked(
        answer("Creatine is well studied [1]. Typical doses are 3-5 g a day [1]."),
        [paper("A trial gave 5 g a day for 12 weeks and found no harm.")],
    )
    assert removed == 1
    assert summary["short_answer"] == "Creatine is well studied [1]."


def test_a_figure_from_a_different_paper_than_the_one_cited_is_removed():
    papers = [paper("About 12 people."), paper("The dose was 40 g.")]
    summary, removed = checked(answer("The dose was 40 g [1]. Also 40 g [2]."), papers)
    assert removed == 1
    assert summary["short_answer"] == "Also 40 g [2]."


def test_a_figure_with_the_wrong_unit_is_removed():
    # 12 appears in the paper, but as a number of people
    summary, removed = checked(
        answer("Training ran for 12 weeks [1]. Twelve people took part [1]."), [paper("Twelve people took part.")]
    )
    assert removed == 1
    assert summary["short_answer"] == "Twelve people took part [1]."


def test_minutes_and_seconds_are_the_same_figure_and_rounding_is_allowed():
    papers = [paper("Rests of 1.5 min. Gains of 13.25 kg.")]
    summary, removed = checked(answer("Rest 90 s [1]. Gains were about 13 kg [1]."), papers)
    assert removed == 0


def test_a_sentence_with_no_citation_is_checked_against_every_paper():
    papers = [paper("Dose 40 g."), paper("Dose 25 g.")]
    summary, removed = checked(answer("Doses of 40 g and 25 g were used. Also 99 g."), papers)
    assert removed == 1


def test_if_nothing_in_the_short_answer_survives_it_raises():
    with pytest.raises(grounding.GroundingError):
        checked(answer("Take 99 g [1]."), [paper("Dose 40 g.")])


# --- the reader's own figures ---


def test_the_readers_age_and_weight_are_allowed_but_other_figures_are_not():
    papers = [paper("Studied adults.")]
    summary = answer(
        "Studied adults [1].",
        for_you=[
            {"suggestion": "You are 21 and 70 kg [1].", "may_not_fit": "You are 21, but 33 is not yours."},
            {"suggestion": "Take 33 sets [1].", "may_not_fit": ""},
        ],
    )
    summary, removed = checked(summary, papers, PROFILE)
    assert [i["suggestion"] for i in summary["for_you"]] == ["You are 21 and 70 kg [1]."]
    # the caveat had a figure that isn't the reader's, so it is replaced, never left blank (blank means "fits you")
    assert summary["for_you"][0]["may_not_fit"] == grounding.CAVEAT
    assert removed == 2  # the made-up suggestion, and the caveat with 33 in it


def test_a_per_kg_figure_worked_out_for_the_readers_weight_is_allowed():
    papers = [paper("Intakes of 1.6-2.2 g protein/kg body weight/day and 0.55 g/kg per meal were studied.")]
    summary = answer(
        "Studied [1].",
        for_you=[
            {"suggestion": "Aim for 1.6-2.2 g/kg x 70 kg = 112-154 g [1].", "may_not_fit": ""},
            {"suggestion": "Each meal: 0.55 g/kg x 70 kg = 39 g [1].", "may_not_fit": ""},  # 38.5, rounded
            {"suggestion": "Aim for 3 g/kg x 70 kg = 210 g [1].", "may_not_fit": ""},
        ],
    )
    summary, removed = checked(summary, papers, PROFILE)
    assert len(summary["for_you"]) == 2
    assert removed == 1


def test_a_number_that_is_only_a_multiple_of_the_weight_is_not_allowed_without_a_per_kg_figure():
    summary = answer("Studied [1].", for_you=[{"suggestion": "Take 140 g [1].", "may_not_fit": ""}])
    summary, removed = checked(summary, [paper("Doses of 2 sets were used.")], PROFILE)
    assert summary["for_you"] == []


# --- each paper's block ---


def test_a_paper_block_is_checked_against_its_own_paper_and_a_gap_is_marked():
    papers = [paper("Eighteen people trained for 8 weeks."), paper("Sixty people.")]
    summary = answer(
        "Training works [1].",
        papers=[
            entry(1, studied="Eighteen people.", found="They gained 60 kg.", limits="Not stated"),
            entry(2, studied="Sixty people."),
        ],
    )
    summary, removed = checked(summary, papers)
    first, second = summary["papers"]
    assert first["studied"] == "Eighteen people."
    assert first["found"] == grounding.GAP  # 60 is in paper 2, not paper 1
    assert first["limits"] == "Not stated"
    assert first["did"] == ""  # an empty field stays empty, not a gap
    assert second["studied"] == "Sixty people."
    assert removed == 1


def test_a_computed_figure_the_paper_never_states_is_removed():
    # true (45 - 38 = 7) but not in the paper, so it can't be checked: removed on purpose
    summary, removed = checked(
        answer("Fine [1]."),
        [paper("Forty-five were randomised and 38 completed.")],
    )
    summary["papers"] = [entry(1, limits="Seven did not finish.")]
    summary, removed = checked(summary, [paper("Forty-five were randomised and 38 completed.")])
    assert summary["papers"][0]["limits"] == grounding.GAP
