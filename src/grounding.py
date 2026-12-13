"""Check the figures in Claude's answer against the papers it was given. No model, no network.

The rule: a sentence stays only if every figure in it can be found in the text of the paper(s) it
cites, or comes from the reader's own details. A figure with a unit ("12 weeks", "2.2 g") must be
found with that unit. Any other sentence is removed, never repaired, so a made-up figure can't reach
the page. This catches invented and wrongly attributed figures. It does not check that a sentence's
meaning is right, and a small whole number with no unit can still match by chance: see plan.md.
"""

import math
import re

CITE = r"\[\d+(?:\s*,\s*\d+)*\]"
UNITS = {w: n for n, w in enumerate(
    "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen".split(), 1)}
TENS = {w: n * 10 for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
WORD = re.compile(
    rf"\b(?:(?P<tens>{'|'.join(TENS)})(?:[- ](?P<unit>{'|'.join(list(UNITS)[:9])}))?|(?P<single>{'|'.join(UNITS)}))\b",
    re.I,
)
NUM = r"\d+(?:,\d{3})*(?:\.\d+)?"
# a number, or a range of them, then the word after it: "1.6-2.2 g/kg", "12-week", "90 seconds"
WITH_UNIT = re.compile(rf"({NUM}(?:\s*(?:–|-|—|to|and|or)\s*{NUM})*)(\s*-?\s*)([A-Za-z%]+)")
# only doses, times and percentages: wording for counts varies too much ("reps", "RIR", "repetitions")
UNIT_NAMES = {
    "g": "g", "gram": "g", "grams": "g", "kg": "kg", "mg": "mg",
    "s": "s", "sec": "s", "secs": "s", "second": "s", "seconds": "s",
    "min": "min", "mins": "min", "minute": "min", "minutes": "min",
    "h": "h", "hr": "h", "hrs": "h", "hour": "h", "hours": "h",
    "day": "day", "days": "day", "week": "week", "weeks": "week", "month": "month", "months": "month",
    "%": "%", "percent": "%",
}
# "1.6-2.2 g/kg", "0.4 g per kg": the figures that are worked out for the reader's weight
PER_KG = re.compile(rf"({NUM}(?:\s*(?:–|-|—|to)\s*{NUM})*)\s*g(?:\s+of)?(?:\s+protein)?\s*(?:/|·|per\s+)\s*kg", re.I)
GAP = "Left out: its figures could not be checked against the paper."
CAVEAT = "A note on how well this fits you was left out because its figures could not be checked."


class GroundingError(Exception):
    """Nothing in the short answer could be checked against the papers."""


def key(x: float) -> float:
    return round(float(x), 4)


def nearby(x: float) -> set[float]:
    """x and x rounded to a whole number: "38.5" may be written "39"."""
    return {key(x), key(math.floor(x + 0.5))}


def digits(text: str, skip_one: bool = False) -> str:
    """The text with number words written as digits ("forty-five" -> "45"). "one" can be left alone: it
    usually counts papers ("one review"), not a figure."""

    def swap(m: re.Match) -> str:
        if m["tens"]:
            return str(TENS[m["tens"].lower()] + (UNITS[m["unit"].lower()] if m["unit"] else 0))
        value = UNITS[m["single"].lower()]
        return m.group() if skip_one and value == 1 else str(value)

    return WORD.sub(swap, re.sub(CITE, " ", text))


def figures(text: str, skip_one: bool = False) -> set[float]:
    """Every number in `text`, written as digits or words. Citations are not figures."""
    return {key(m.group().replace(",", "")) for m in re.finditer(NUM, digits(text, skip_one))}


def with_units(text: str, skip_one: bool = False) -> set[tuple[float, str]]:
    """(number, unit) for each number followed by a unit, with a range sharing its unit."""
    found = set()
    for m in WITH_UNIT.finditer(digits(text, skip_one)):
        unit = UNIT_NAMES.get(m.group(3).lower())
        if unit == "s" and not m.group(2):  # "20s" is a decade ("men in their 20s"), "20 s" is seconds
            continue
        if unit:  # not years such as "1990s"
            found |= {(key(n.replace(",", "")), unit) for n in re.findall(NUM, m.group(1)) if float(n.replace(",", "")) < 1000}
    return found


class Source:
    """What a paper's text supports: its figures, its figures with units, and roundings."""

    def __init__(self, text: str):
        self.plain = set()
        for x in figures(text):
            self.plain |= nearby(x) | {key(x * 60), key(x / 60)}
        self.per_kg = {
            float(n.replace(",", "")) for m in PER_KG.finditer(digits(text)) for n in re.findall(NUM, m.group(1))
        }
        self.united = set()
        for x, unit in with_units(text):
            self.united |= {(n, unit) for n in nearby(x)}
            if unit == "min":
                self.united |= {(key(x * 60), "s")}
            if unit == "s":
                self.united |= {(key(x / 60), "min")}


def paper_text(paper: dict) -> str:
    return " ".join([paper["title"], paper["abstract"], *(c["text"] for c in paper["passages"])])


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"(\[])", text.strip()) if s]


def enforce(summary: dict, papers: list[dict], profile: str | None = None) -> int:
    """Remove every sentence with a figure the papers don't support. Returns how many were removed.

    Run before renumber(), while citations still use the numbers Claude saw."""
    known = {n: Source(paper_text(p)) for n, p in enumerate(papers, 1)}
    reader = figures(profile or "")
    weight = re.search(r"(\d+(?:\.\d+)?) kg", profile or "")
    removed = 0

    def supported(sentence: str, cited: set[int]) -> bool:
        sources = [known[n] for n in cited if n in known] or list(known.values())
        in_papers = set().union(*(s.plain for s in sources))
        united = set().union(*(s.united for s in sources))
        worked_out = set()  # a per-kg figure worked out for the reader: "1.6 g/kg x 70 kg = 112 g"
        if weight:
            for x in set().union(*(s.per_kg for s in sources)):
                worked_out |= nearby(x * float(weight.group(1)))
        exempt = reader | worked_out  # figures that need not be in the papers, or have their unit there
        if not figures(sentence, skip_one=True) <= in_papers | exempt:
            return False
        # a dose, time or percentage needs its unit in the paper
        return all(n in exempt or (n, unit) in united for n, unit in with_units(sentence, skip_one=True))

    def vet(text: str, only: set[int] | None = None) -> str:
        nonlocal removed
        kept = []
        for sentence in sentences(text):
            cited = only or {int(n) for n in re.findall(r"\d+", " ".join(re.findall(CITE, sentence)))}
            if supported(sentence, cited):
                kept.append(sentence)
            else:
                removed += 1
        return " ".join(kept)

    summary["short_answer"] = vet(summary["short_answer"])
    if not summary["short_answer"]:
        raise GroundingError("no sentence of the short answer could be checked against the papers")
    for item in summary["for_you"]:
        item["suggestion"] = vet(item["suggestion"])
        before = item["may_not_fit"]  # an empty caveat means "fits you", so a removed one must not look empty
        item["may_not_fit"] = vet(before) or (CAVEAT if before.strip() else before)
    for entry in summary["papers"]:
        for field in ("studied", "did", "found", "conclusion", "limits"):
            before = entry[field]
            entry[field] = vet(before, {entry["number"]}) or (GAP if before.strip() else before)
    summary["for_you"] = [i for i in summary["for_you"] if i["suggestion"].strip()]
    return removed
