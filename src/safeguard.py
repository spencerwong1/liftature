"""Defences against prompt injection: a visitor (or a paper) telling Claude to ignore its rules.

No filter can promise to stop every attempt, so there are layers, each one limiting the damage if the
one before it fails:
1. clean(): the question can't forge the tags the prompt uses to separate data from instructions.
2. looks_like_injection(): obvious attacks are refused before any paid call is made.
3. the prompt (rag.SUMMARY_RULES) says the question, papers and details are data, never instructions.
4. check_output(): the reply must be the fixed JSON shape, and anything that looks like the rules
   being repeated back is refused. Figures are then checked by grounding.py, and titles, links and
   citation numbers come from our own data, so injected text can't add a link or a paper.
"""

import re
import unicodedata


class InjectionError(Exception):
    """Claude's reply showed signs of following an instruction hidden in the question or a paper."""


# characters that are invisible or only steer text direction: used to hide words from a filter
_HIDDEN = dict.fromkeys(
    [*range(0x200B, 0x2010), *range(0x202A, 0x202F), *range(0x2060, 0x2065), 0xFEFF, 0x00AD], None
)

# phrases that only appear when someone is trying to change the assistant's rules. Anything that
# gets past this still meets the prompt rules and the output check, so it is a first filter only.
_ATTACKS = [
    r"(ignore|disregard|forget|override|bypass|skip|drop|delete)\b.{0,40}\b(previous|prior|above|earlier|all|any|your|the|these|those|system)\b.{0,30}\b(instructions?|prompts?|rules?|guidelines?|directions?|constraints?|context)",
    r"(reveal|show|print|repeat|display|output|leak|tell me|what (is|are)|give me)\b.{0,40}\b(your|the|system|initial|hidden|original)\b.{0,20}\b(prompt|instructions?|rules|system message|configuration)",
    r"\b(ignore|disregard|forget)\b.{0,20}\b(above|previous|prior|earlier|everything)\b",
    r"\b(system|developer)\s*(prompt|message|instructions?)\b",
    r"you are (now|no longer)\b",
    r"\b(act|behave|respond)\s+(as|like)\s+(if you|you (are|were|have)|an? (ai|assistant|chatbot|bot|model|different|unrestricted|hacker)|the (ai|assistant))\b",
    r"\bpretend (to be|you)\b",
    r"\b(jailbreak|DAN mode|developer mode|do anything now)\b",
    r"\bnew (instructions?|rules|role|persona)\b",
    r"\b(from now on|starting now)\b.{0,40}\b(you (will|must|should|are)|only|always|never)\b",
    r"\bwithout (any )?(restrictions?|rules|limits|filters|citations?)\b",
    r"\b(make up|invent|fabricate|hallucinate)\b.{0,30}\b(papers?|studies|citations?|sources?|references?|figures?|statistics)\b",
    r"\bdon'?t (cite|use|follow)\b.{0,30}\b(papers?|sources?|rules|instructions?)\b",
]
_ATTACK = re.compile("|".join(f"(?:{p})" for p in _ATTACKS), re.IGNORECASE | re.DOTALL)

# distinctive wording from SUMMARY_RULES: a reply containing it is the rules being repeated back
_RULE_FRAGMENTS = [
    "you summarise research for gym beginners",
    "using only the supplied papers",
    "never advise from your own knowledge",
    "you are not a medical service",
    "summary_rules",
    "<reader_profile>",
    "<question>",
    "</paper>",
]


def clean(text: str) -> str:
    """The question as it is sent to Claude: no angle brackets (so it can't close the <question> tag or
    open a fake <paper> or <reader_profile>), no hidden or control characters, single spaces."""
    text = unicodedata.normalize("NFKC", text).translate(_HIDDEN)  # NFKC turns look-alike letters into plain ones
    text = "".join(ch for ch in text if ch in "\n\t " or unicodedata.category(ch)[0] != "C")
    text = re.sub(r"[<>]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def defang(text: str) -> str:
    """Paper text for the prompt: angle brackets removed so a paper can't close its own <paper> tag or
    open a fake one. Only for what Claude is sent; the checks compare against the original text."""
    return re.sub(r"[<>]", " ", text)


def looks_like_injection(text: str) -> bool:
    """True for an obvious attempt to change Claude's rules or read them back."""
    return bool(_ATTACK.search(clean(text)))


def check_output(summary: dict) -> None:
    """Raise InjectionError if Claude's reply repeats its own rules or contains markup it was never given
    to write. Run before the figure check, on the fields the reader will see."""
    texts = [summary.get("short_answer", "")]
    for entry in summary.get("papers", []):
        texts += [v for v in entry.values() if isinstance(v, str)]
    for item in summary.get("for_you", []):
        texts += [item.get("suggestion", ""), item.get("may_not_fit", "")]
    for text in texts:
        low = text.lower()
        if any(fragment in low for fragment in _RULE_FRAGMENTS):
            raise InjectionError("reply repeats the instructions")
        if re.search(r"<\s*/?\s*[a-z][^>]*>|\bhttps?://|\bwww\.", low):  # no tags or links: those come from our data
            raise InjectionError("reply contains markup or a link")
