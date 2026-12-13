"""Web page for the gym research assistant: streamlit run src/app.py"""

import html
import importlib
import logging
import re
import threading
import time
from pathlib import Path

import streamlit as st

import feedback
import safeguard
import storage
from glossary import expand
from reader import ACTIVITY, DIET_GOALS, EXPERIENCE, SEXES, TRAINING_GOALS, Profile


class _OnFirstUse:
    """Stands in for a module and imports it the first time something is read from it.

    rag and tracing pull in the Claude, embedding and logging libraries, about a second of imports that
    the first screen never uses. Loading them on first use, and in the background from the start of a
    visit (see below), lets the page appear without waiting for them.
    """

    def __init__(self, name: str):
        self._name = name

    def __getattr__(self, attr: str):
        return getattr(importlib.import_module(self._name), attr)


rag = _OnFirstUse("rag")
tracing = _OnFirstUse("tracing")


def observe(*args, **kwargs):
    return tracing.observe(*args, **kwargs)


def start_background() -> None:
    """Once per session, after the first screen is drawn: count the visit, load rag and tracing, and warm the search.

    The page is already on screen, so this costs the visitor nothing, and the libraries are ready by the
    time a question is sent. Started earlier it competed with the page for the processor and made the
    first screen about 150 ms slower.
    """
    if st.session_state.get("counted"):
        return
    st.session_state.counted = True

    def work() -> None:
        rag.count_visit()
        rag.warm()
        tracing.observe  # noqa: B018 (reading it is what imports the module)

    threading.Thread(target=work, daemon=True).start()

# shown to a new visitor under the form's heading, so they know what the details are for before giving them
WHY_WE_ASK = (
    "Why we ask: so answers can be worked out for you, such as protein per kg of your body weight, "
    "and so you can see whether a study's participants look like you. Weight, height and age are needed; "
    "the rest start with a default."
)
MAX_CHARS = 300  # limits keep one visitor from running up the bill
MAX_QUESTIONS = 10  # per session: until the page is closed or refreshed
DAILY_LIMIT = 100  # all visitors together
WORD_SECONDS = 0.02  # gap between one word of a new answer appearing and the next

EXAMPLES = [
    "How much protein do I need?",
    "Is creatine worth taking?",
    "How long should I rest between sets?",
]

# what a technical study label means; shown under the evidence line the first time it appears
GLOSSES = {
    "meta-analysis": "A meta-analysis pools the results of several papers.",
    "systematic review": "A systematic review collects and judges all the papers it can find on one question.",
    "review": "A review sums up what earlier papers found.",
    "randomised trial": "A randomised trial puts people into groups by chance so the groups can be compared.",
}

ABOUT_URL = "https://spencerwong1.github.io/"
INTRO = (
    "Lifting advice is full of baseless claims. Ask a question here and get an answer pulled from "
    "published research, with links to the studies so you can fact-check it yourself."
)

FOOTER = (
    "Answers come from free-to-read (open-access) research, with a link to each paper. "
    "This is general information, not medical advice. "
    "For pain, injury, a medical condition, drugs or extreme dieting, see a health professional. "
    "Your question and details are sent to Claude, an AI model made by Anthropic, to write the answer. "
    "Your question, the search terms we add, and the answers are logged to improve the app. "
    "Your details are not stored with logged questions. "
    "Your details are saved in this browser, not in our database."
)

def _mark() -> str:
    """The barbell mark from the wordmark SVG, drawn with spans: st.html strips inline SVG."""
    parts = [(0, 10.5, 48, 3, 1.5, "currentColor")] + [
        (x, y, w, h, 1, "var(--lf-accent)")
        for x, y, w, h in ((2, 1, 5, 22), (9, 5, 3.5, 14), (35.5, 5, 3.5, 14), (41, 1, 5, 22))
    ]
    bars = "".join(
        f'<i style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
        f'border-radius:{r}px;background:{fill}"></i>'
        for x, y, w, h, r, fill in parts
    )
    # drawn at 48x24 and scaled up 1.3x (62.4x31.2) so the mark keeps its proportions beside the larger name
    return (
        '<span aria-hidden="true" style="position:relative;flex:none;width:62.4px;height:31.2px">'
        f'<span style="position:absolute;left:0;top:0;width:48px;height:24px;transform:scale(1.3);'
        f'transform-origin:0 0">{bars}</span></span>'
    )


WORDMARK = f'<h1 class="lf-wordmark">{_mark()}<span>Liftature</span></h1>'

# the one approved script (DESIGN.md, Interaction spec): a click on a citation also opens its source.
# A fixed string, never built from user or model text, and the only thing passed unsafe_allow_javascript.
CITATION_SCRIPT = """<script>
(function () {
  if (window.__lfCite) return;
  window.__lfCite = true;
  document.addEventListener('click', function (e) {
    try {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var a = e.target.closest && e.target.closest('a[href^="#source-"]');
      if (!a) return;
      var id = a.getAttribute('href').slice(1);
      if (!/^source-[0-9]+$/.test(id)) return;
      var anchor = document.getElementById(id);
      var box = anchor && anchor.closest('[class*="st-key-source-"]');
      var summary = box && box.querySelector('summary');
      var body = box && box.querySelector('[data-testid="stExpanderDetails"]');
      if (!summary || !body) return;
      if (body.hasAttribute('inert')) summary.click();
      window.requestAnimationFrame(function () { summary.focus({ preventScroll: true }); });
    } catch (err) { /* never block the browser's own scroll */ }
  });
})();
</script>"""


def link_citations(answer: str, numbers: set[int]) -> str:
    """Turn [1] or [1, 3] into small raised links that jump to that paper (named "Source 1" for screen readers)."""

    def link(match: re.Match) -> str:
        found = [int(n) for n in re.findall(r"\d+", match.group(1))]
        return "".join(
            f'<sup><a href="#source-{n}"><span class="lf-sr">Source </span>{n}</a></sup>'
            if n in numbers
            else f"<sup>{n}</sup>"
            for n in found
        )

    # the result is shown as HTML, so first neutralise any HTML in Claude's text
    return re.sub(r"\s*\[(\d+(?:\s*,\s*\d+)*)\]", link, html.escape(answer, quote=False))


CALC = re.compile(
    r"(=\s*)(\d[\d.,]*(?:\s*(?:-|\u2013|\u2014|to)\s*\d[\d.,]*)?"
    r"(?:\s*(?:%|(?:kcal|calories|grams?|kg|mg|ml|lbs?|g|l|hours?|hrs?|minutes?|mins?|sets?|reps?)\b(?:/[a-zA-Z]+)?))?)",
    re.IGNORECASE,
)


def mark_calculations(text: str) -> str:
    """Wrap the result of a worked-out figure ("1.6-2.2 g/kg x 82 kg = 131-180 g") so it can be coloured.
    Works on text that is already HTML-escaped; only digits, a range and one unit are ever wrapped."""
    return CALC.sub(r'\1<span class="lf-calc">\2</span>', text)


def reveal(markup: str, start: float) -> tuple[str, float]:
    """Make a new answer appear one word at a time: each word gets its own fade, starting `start` seconds in.
    Takes HTML that is already safe; tags pass through and a citation mark counts as one word. Returns the
    markup and when the next word would start."""
    parts = []
    for token in re.findall(r"(?:<sup>.*?</sup>)+|<[^>]+>|\s+|[^<\s]+|<", markup):
        if token.isspace() or (token.startswith("<") and len(token) > 1 and not token.startswith("<sup>")):
            parts.append(token)
        else:
            parts.append(f'<span class="lf-w" style="animation-delay:{start:.2f}s">{token}</span>')
            start += WORD_SECONDS
    return "".join(parts), start


def notice(text: str, colour: str) -> None:
    """A message that opens with its state in words ("Note:"), so colour is never the only cue."""
    lead, rest = text.split(":", 1)
    st.markdown(f":{colour}[**{lead}:**]{rest}")


HAIRLINE = '<div style="border-top: 1px solid color-mix(in srgb, currentColor 18%, transparent)"></div>'


def send_report() -> None:
    """Check and save the report form. A callback, so the form can be cleared once it is sent."""
    state = st.session_state
    kind, message, contact = state.report_kind, state.report_message.strip(), state.report_contact.strip()
    if state.get("reports_sent", 0) >= feedback.MAX_REPORTS:
        state.report_status = ("blue", "Note: you have sent the most reports allowed in one session. Thank you.")
    elif kind is None:
        state.report_status = ("blue", "Note: choose what kind of problem it is.")
    elif len(message) < feedback.MIN_MESSAGE:
        state.report_status = ("blue", "Note: tell us a little more about what happened.")
    elif contact and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", contact):
        state.report_status = ("blue", "Note: that email address does not look right. Fix it, or clear it to send without one.")
    else:
        attach = bool(state.get("last_question")) and state.get("report_attach", False)
        result = state.result or {}
        summary = result.get("summary") or {}
        try:
            feedback.save(
                kind, message, contact,
                state.last_question if attach else "",
                summary.get("short_answer", "") if attach else "",
                "; ".join(f"{p['title']} ({p['year']})" for p in result.get("papers", [])) if attach else "",
                result.get("kind", "") if attach else "",
            )
        except Exception:
            logging.exception("report not saved")  # details go to the server log only
            state.report_status = ("red", "Not sent: something went wrong while saving it. Try again in a moment.")
            return
        state.reports_sent = state.get("reports_sent", 0) + 1
        state.update(report_kind=None, report_message="", report_contact="", report_attach=False, report_done=True)


def report_another() -> None:
    st.session_state.report_done = False


def pop_head(title: str, note: str) -> None:
    """The title and one-line note at the top of every popover, so they all look the same."""
    st.html(f'<p class="lf-pop-title">{html.escape(title)}</p><p class="lf-pop-note">{html.escape(note)}</p>')


def pick_report_kind() -> None:
    """Attach the last question and answer by default when the problem is likely about them."""
    st.session_state.report_attach = st.session_state.report_kind in feedback.ANSWER_KINDS


def bug_report() -> None:
    """A round button fixed at the bottom right that opens the report form."""
    state = st.session_state
    state.setdefault("report_kind", None)
    state.setdefault("report_message", "")
    state.setdefault("report_contact", "")
    state.setdefault("report_attach", False)
    with st.container(key="bugreport"):
        with st.popover("Report a problem", icon=":material/bug_report:", help="Report a problem"):
            if state.get("report_done"):
                # the form is replaced, not extended, so the confirmation is always in view and nothing scrolls
                st.html(
                    '<div class="lf-sent" role="status"><span class="lf-tick" aria-hidden="true">&#10003;</span>'
                    '<p class="lf-pop-title">Report sent</p>'
                    '<p class="lf-pop-note">Thanks for telling us. It is saved and will be read. '
                    "If you left an email, you may get a reply.</p></div>"
                )
                st.button("Send another report", type="tertiary", on_click=report_another, key="report_again")
                return
            pop_head(
                "Report a problem",
                "Your weight, height and other details are never included.",
            )
            st.selectbox(
                "What kind of problem is it?", feedback.KINDS, index=None, key="report_kind",
                placeholder="Choose one", on_change=pick_report_kind,
            )
            st.text_area(
                "What happened?", key="report_message", max_chars=feedback.MAX_MESSAGE, height=68,
                placeholder="What you did, what you expected and what you got.",
            )
            last = state.get("last_question")
            if last:
                st.checkbox("Include my last question and the answer", key="report_attach")
                if state.report_attach:
                    result = state.result or {}
                    answer = (result.get("summary") or {}).get("short_answer")
                    with st.expander("See what will be sent"):  # closed, so the form stays short on a phone
                        st.text_area("Your question", value=last, disabled=True, height=68, key=f"report_q_{hash(last)}")
                        if answer:
                            st.text_area("The answer", value=answer, disabled=True, height=110, key=f"report_a_{hash(answer)}")
                        elif result.get("kind") == "error":
                            st.caption("This question ended in an error, which is also sent.")
            st.text_input(
                "Email, only if you want a reply (optional)", key="report_contact",
                max_chars=feedback.MAX_CONTACT, placeholder="you@example.com",
            )
            status = state.pop("report_status", None)
            if status:  # above the button, so a problem is read before it is sent again
                lead, rest = status[1].split(":", 1)
                st.markdown(f":small[:{status[0]}[**{lead}:**]{rest}]")
            st.button("Send report", type="primary", on_click=send_report, key="report_send")


def footer() -> None:
    st.space(12)
    st.html(HAIRLINE)
    with st.container(key="footer"):  # keyed so the stylesheet can give it the full width
        st.caption(FOOTER)
    st.link_button("About me", ABOUT_URL, type="tertiary", icon=":material/person:")  # opens in a new tab


def header(details: Profile | None = None, busy: bool = False) -> None:
    """The wordmark and tagline, with the My details menu once the visitor has details."""
    with st.container(horizontal=True, horizontal_alignment="distribute"):
        with st.container(gap=None):
            st.html(WORDMARK)
            st.space(8)
            with st.container(key="tagline"):  # keyed so the stylesheet can set it in the wordmark's serif
                st.caption("Lifting, according to the literature.")
        if details:
            my_details(details, busy)


def my_details(profile: Profile, busy: bool) -> None:
    rows = [
        ("Weight", f"{profile.weight_kg:g} kg"),
        ("Height", f"{profile.height_cm:g} cm"),
        ("Age", str(profile.age)),
        ("Sex", profile.sex),
        ("Activity level", profile.activity),
        ("Lifting experience", profile.experience),
        ("Training goal", profile.training_goal),
        ("Diet goal", profile.diet_goal),
    ]
    with st.popover("My details", type="tertiary"):
        if st.session_state.confirm_forget:
            pop_head(
                "Forget my details?",
                "This removes them from this browser. You will need to enter them again to get answers that fit you.",
            )
            with st.container(horizontal=True):
                if st.button("Cancel", type="tertiary"):
                    st.session_state.confirm_forget = False
                    st.rerun()
                if st.button(":red[Forget]", type="tertiary", key="forget_yes"):
                    del st.session_state.profile
                    st.session_state.update(forget=True, confirm_forget=False, result=None)
                    st.rerun()
            return
        pop_head("My details", "Saved in this browser, not in our database.")
        lines = "".join(
            f'<div class="lf-row"><span class="lf-k">{html.escape(k)}</span><span class="lf-v">{html.escape(v)}</span></div>'
            for k, v in rows
        )
        st.html(f'<div class="lf-rows">{lines}</div>')
        with st.container(horizontal=True):
            # Edit waits for a running question to finish (nothing is queued)
            if st.button("Edit", disabled=busy):
                st.session_state.update(editing=True, result=None)
                st.rerun()
            if st.button("Forget", type="tertiary"):
                st.session_state.confirm_forget = True
                st.rerun()
        if busy:
            st.caption("Available when the answer is ready.")


def onboarding(current: Profile | None) -> None:
    header()
    if not current:
        keep = INTRO.replace("fact-check", '<span style="white-space: nowrap">fact-check</span>')  # never split at the hyphen
        st.html(f'<p class="lf-intro">{keep}</p>')
        st.space(16)
        st.html(HAIRLINE)  # sets the welcome apart from the form below it
        st.space(8)
    st.subheader("Edit your details" if current else "First, a few details about you")
    st.caption(
        "Changes apply from your next question. They are saved in this browser, not in our database."
        if current
        else "Saved in this browser and sent to Claude, an AI model made by Anthropic, with each question."
    )
    if not current:
        st.caption(WHY_WE_ASK)
    with st.form("about_you", border=False):
        def number(column, label, low, high, name, help, **extra):
            value = column.number_input(
                label, low, high, value=getattr(current, name, None), **extra
            )
            column.caption(help)
            return value

        def choice(column, label, options, name, default=None):
            return column.selectbox(
                label, options, index=options.index(getattr(current, name, default or options[0]))
            )

        left, right = st.columns(2)
        weight = number(left, "Weight (kg)", 30, 250, "weight_kg", "Between 30 and 250 kg.", step=1)
        height = number(right, "Height (cm)", 120, 230, "height_cm", "Between 120 and 230 cm.", step=1)
        left, right = st.columns(2)
        age = number(left, "Age (years)", 1, 120, "age", "Between 1 and 120.", step=1)
        sex = choice(right, "Sex", SEXES, "sex", default="Prefer not to say")
        left, right = st.columns(2)
        activity = choice(left, "Activity level", ACTIVITY, "activity")
        experience = choice(right, "Lifting experience", EXPERIENCE, "experience")
        left, right = st.columns(2)
        training = choice(left, "Training goal", TRAINING_GOALS, "training_goal")
        diet = choice(right, "Diet goal", DIET_GOALS, "diet_goal", default="Maintain")
        st.space(8)
        with st.container(horizontal=True):
            go = st.form_submit_button("Save changes" if current else "Continue", type="primary")
            cancel = current and st.form_submit_button("Cancel", type="tertiary")
    if cancel:
        st.session_state.editing = False
        st.rerun()
    if go:
        missing = [
            name
            for name, value in (("weight", weight), ("height", height), ("age", age))
            if value is None
        ]
        if missing:
            names = missing[0] if len(missing) == 1 else ", ".join(missing[:-1]) + " and " + missing[-1]
            notice(f"Heads up: add your {names} to continue.", "orange")
        else:
            st.session_state.profile = Profile(
                int(weight), int(height), int(age), sex, activity, experience, training, diet
            )
            st.session_state.editing = st.session_state.forget = False
            st.rerun()


def use_example() -> None:
    """Put the tapped example in the question box and send it."""
    if st.session_state.example:
        st.session_state.question = st.session_state.example
        st.session_state.send_example = True
        st.session_state.example = None  # so the same one can be tapped again


def examples() -> None:
    st.pills("Try asking", EXAMPLES, key="example", on_change=use_example)


def run_question(question: str, profile: Profile, progress) -> dict:
    """Answer one question, showing the live steps in `progress`. Returns what the page should show."""
    started = time.monotonic()  # when the question was sent, for the timer
    if safeguard.looks_like_injection(question):  # refused before any search or paid call, and not counted daily
        logging.warning("question refused: looks like an attempt to change the rules")  # no question text logged
        return {"kind": "refused", "seconds": round(time.monotonic() - started)}
    try:
        if not rag.claim_question(DAILY_LIMIT):
            return {"kind": "daily"}
        current = ["Initialising..."]  # the step under way: spinner and text, always on top
        waiting = []  # the step under way, listed below only once the next one replaces it
        done = []  # finished steps, oldest first; shown newest first so the page never has to scroll
        listed = [0]  # lines on screen

        def show(fresh: bool = False) -> None:
            added = len(done) > listed[0]  # an older line must not slide in a second time
            listed[0] = len(done)
            items = []
            for item in reversed(done):
                if isinstance(item, str):
                    items.append(f"<li>{html.escape(item)}</li>")
                else:  # "Checking N papers" with its titles underneath, in order
                    titles = "".join(f"<li>{html.escape(t)}</li>" for t in item[1])
                    items.append(f'<li>{html.escape(item[0])}<ul class="lf-titles">{titles}</ul></li>')
            # each redraw replaces the block, so the spinner is started part-way round (by the time since the run
            # began) to keep turning instead of restarting; only a new step (fresh) fades in, a counter does not
            elapsed = time.monotonic() - started
            phase = -(elapsed % 0.9)
            # the browser counts the seconds itself, so the timer ticks while Python is busy. Half a second ahead,
            # so it rounds like the final figure. The inline number is what shows with reduced motion.
            timer = f'<span class="lf-timer" style="--lf-s:{round(elapsed)};animation-delay:-{elapsed + 0.5:.2f}s" aria-hidden="true"></span>'
            progress.html(
                f'<div class="lf-progress{" lf-fresh" if fresh else ""}{" lf-added" if added else ""}" role="status">'
                f'<p class="lf-current"><span class="lf-spin" style="animation-delay:{phase:.2f}s" aria-hidden="true"></span>'
                f'<span class="lf-text">{html.escape(current[0])}</span>{timer}</p>'
                f'<ul class="lf-steps">{"".join(items)}</ul></div>'
            )

        def flush() -> None:
            if waiting:
                done.append(waiting.pop())

        def step(text: str, line: bool = True) -> None:
            """Show the current step with a spinner; finished steps are listed below it, newest first, so
            the page does not move. A step never shows twice at once, and counters ("Reranked 12 of 30...")
            only ever show as the current step."""
            flush()
            current[0] = f"{text}..."
            if line:
                waiting.append(text)
            show(fresh=line)

        show(fresh=True)
        with observe("question", input=question) as trace:
            step("Appending research terms to your query")
            query = expand(question)
            papers = rag.find_papers(query, report=step)
            step(f"Screening {len(papers)} paper{'s' * (len(papers) != 1)}")
            # this step and its paper titles are shown together, titles under the line
            done.append((waiting.pop(), [f"{paper['title']} ({paper['year']})" for paper in papers]))
            show(fresh=True)
            step("Synthesising findings across the papers" if len(papers) != 1 else "Extracting findings from the paper")
            summary = rag.summarise(question, papers, report=step, profile=profile.describe())
            step("Linking citations to their sources")
            trace.update(output=summary["short_answer"])
    except (Exception, SystemExit):  # SystemExit: rag.connect() exits when the database is missing or empty
        logging.exception("question failed")  # details go to the server log only
        return {"kind": "error"}
    seconds = round(time.monotonic() - started)
    if not summary["papers"]:
        return {"kind": "nopapers", "seconds": seconds}
    return {"kind": "answer", "summary": summary, "papers": papers, "seconds": seconds}


def no_papers() -> None:
    # the code cannot yet tell "nothing matched" from a refused medical question, so this is the
    # medical-branch wording, which is true in both cases
    st.markdown("**Liftature cannot give a paper-based answer to this question.**")
    st.markdown(
        "Questions about pain, injury, a medical condition, drugs or extreme dieting get no "
        "paper-based answer, however they are worded. For training or food, try an example below."
    )
    examples()
    st.html(HAIRLINE)
    st.markdown(
        "For pain, injury, a medical condition, drugs or extreme dieting, see a health "
        "professional, such as a doctor or physiotherapist. Liftature gives general information only."
    )


def show_answer(summary: dict, papers: list[dict], fresh: bool = False) -> None:
    """`fresh` is True the first time an answer is shown, when its words appear one by one."""
    entries = summary["papers"]
    numbers = {e["number"] for e in entries}
    delay = 0.0

    def words(markup: str) -> str:
        nonlocal delay
        if not fresh:
            return markup
        markup, delay = reveal(markup, delay)
        return markup

    short = words(link_citations(summary["short_answer"], numbers))
    after_short = delay
    st.html(
        '<section aria-labelledby="sa"><p class="lf-label" id="sa">Short answer</p>'
        f'<p class="lf-short-answer" style="margin-top: 8px">{short}</p></section>'
    )
    count = len(entries)
    # the answer may use fewer papers than were checked (the model leaves out any that don't help)
    checked = f" of {len(papers)} papers checked" if count < len(papers) else f" paper{'s' * (count != 1)}"
    st.caption(f"Based on {count}{checked}: {rag.evidence_line(summary, papers)}")
    if summary.get("removed"):  # see grounding.py
        st.caption("Some statements were left out because their figures could not be found in the papers.")
    # one gloss for each technical label, in the order the labels first appear
    labels = dict.fromkeys(rag.study_label(papers[e["number"] - 1]) for e in entries)
    for label in labels:
        if label in GLOSSES:
            st.caption(GLOSSES[label])

    if summary["for_you"]:
        with st.container(key="for-you"):
            st.subheader("What this could mean for you")
            for item in summary["for_you"]:
                st.markdown(words(mark_calculations(link_citations(item["suggestion"], numbers))), unsafe_allow_html=True)
                if item["may_not_fit"].strip():
                    st.caption(f"**Might not fit you:** {item['may_not_fit']}")

    if fresh:  # the blocks below the words fade in as the writing reaches them
        st.html(
            f"<style>.st-key-for-you {{ animation: lf-fade 500ms ease-out {after_short:.2f}s both; }}"
            f" .st-key-sources {{ animation: lf-fade 500ms ease-out {delay:.2f}s both; }}</style>"
        )
    st.subheader("Sources")
    with st.container(key="sources"):
        for i, e in enumerate(entries):
            n, paper = e["number"], papers[e["number"] - 1]
            with st.container(key=f"source-{n}"):
                # the target a citation scrolls to (only a number goes into the HTML)
                st.html(f'<div id="source-{n}" class="lf-anchor"></div>')
                label = f":primary[**{n}**] {paper['title']} :gray[({paper['year']}, {rag.study_label(paper)})]"
                with st.expander(label, expanded=i == 0):
                    fields = "".join(
                        f"<dt>{html.escape(name)}</dt><dd>{html.escape(e[field])}</dd>"
                        for name, field in rag.FIELDS
                    )
                    st.html(f'<dl class="lf-fields">{fields}</dl>')
                    # Streamlit opens markdown links in a new tab
                    st.markdown(f"[Read the paper]({paper['url']})")


st.set_page_config(page_title="Liftature", page_icon=str(Path(__file__).parent.parent / "assets" / "favicon.svg"))
# comments are dropped: the sanitiser empties a style block whose comments contain "<"
css = re.sub(r"/\*.*?\*/", "", Path(__file__).with_name("liftature.css").read_text(), flags=re.S)
# Streamlit 1.68 puts the caption's 0.6 opacity on the container itself, not the inner element LF-4 resets
caption_fix = '[data-testid="stCaptionContainer"] { opacity: 1; }'
# owner review: hide the built-in "Press Enter to submit form" hint and the 0/300 counter; max_chars still enforces the limit
caption_fix += ' [data-testid="InputInstructions"] { display: none; }'
# owner review: drop the running indicator (the swimmer and Stop) at the top right
caption_fix += ' [data-testid="stStatusWidget"] { display: none; }'
# the live steps: the current step with a spinner on top, finished steps listed below, newest first. No expander, so
# nothing to open or close. The newest finished line fades in; LF-16 turns animation off for reduced motion.
caption_fix += (
    " .lf-progress { border-top: 1px solid var(--lf-hair); padding-top: 14px; }"
    " .lf-current { display: flex; align-items: center; gap: 12px; margin: 0 0 14px; line-height: 1.5; }"
    " .lf-spin { flex: none; width: 16px; height: 16px; box-sizing: border-box; border-radius: 50%;"
    " border: 2px solid var(--lf-hair); border-top-color: var(--lf-accent); animation: lf-spin 0.9s linear infinite; }"
    # the seconds counter beside the current step. "\3C " is "<": written plainly, the sanitiser drops the whole block
    " @property --lf-s { syntax: '\\3C integer>'; initial-value: 0; inherits: false; }"
    # one line always: a long step (a paper title) is cut off with an ellipsis, and the counter never shrinks
    " .lf-current .lf-text { flex: 1; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }"
    " .lf-timer { flex: none; white-space: nowrap; color: var(--lf-quiet); font-variant-numeric: tabular-nums;"
    " counter-reset: lf-s var(--lf-s); animation: lf-count 600s steps(600) both; }"
    ' .lf-timer::after { content: counter(lf-s) " s"; }'
    " @keyframes lf-count { from { --lf-s: 0; } to { --lf-s: 600; } }"
    " .lf-steps, .lf-titles { list-style: none; margin: 0; padding: 0 0 0 28px; }"
    " .lf-steps > li { margin: 0 0 12px; line-height: 1.5; }"
    " .lf-added .lf-steps > li:first-child { overflow: hidden; animation: lf-step-in 450ms cubic-bezier(0.22, 1, 0.36, 1); }"
    " .lf-fresh .lf-text { animation: lf-text-in 450ms cubic-bezier(0.22, 1, 0.36, 1); }"
    " .lf-titles { margin-top: 6px; padding-left: 0; }"
    " .lf-titles li { margin: 0 0 6px; font-size: 14px; line-height: 1.5; color: var(--lf-quiet); }"
    # the new line opens from no height, so the lines under it slide down instead of jumping
    " @keyframes lf-step-in { from { opacity: 0; max-height: 0; margin-bottom: 0; } to { opacity: 1; max-height: 24em; } }"
    " @keyframes lf-text-in { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: none; } }"
    " .lf-w { animation: lf-fade 300ms ease-out both; }"
    " @keyframes lf-fade { from { opacity: 0; } to { opacity: 1; } }"
    " @keyframes lf-spin { to { transform: rotate(360deg); } }"
)
st.html(f"<style>{css}{caption_fix}</style>")
st.session_state.setdefault("asked", 0)
st.session_state.setdefault("editing", False)
st.session_state.setdefault("forget", False)
st.session_state.setdefault("confirm_forget", False)
st.session_state.setdefault("running", None)  # the question being answered, while it runs
st.session_state.setdefault("result", None)  # what the last question produced

saved, loaded = storage.sync(st.session_state.get("profile"), st.session_state.forget)
if "profile" not in st.session_state and saved:
    st.session_state.profile = saved

profile = st.session_state.get("profile")
if profile is not None or loaded:
    bug_report()
if profile is None and not loaded:
    # neutral blank while the browser is asked for saved details, so a returning visitor sees no onboarding flash
    header()
    st.html('<span class="lf-sr">Loading</span>')
    st.stop()
if profile is None or st.session_state.editing:
    onboarding(profile)
    footer()
    start_background()
    st.stop()

busy = st.session_state.running is not None
result = st.session_state.result
over_session = st.session_state.asked >= MAX_QUESTIONS and not busy
paused = over_session or bool(result and result["kind"] == "daily")
header(profile, busy)
st.space(12)

with st.form("ask", border=False):
    box, button = st.columns([9, 1], vertical_alignment="bottom")
    question = box.text_input(
        "Your question",
        key="question",
        max_chars=MAX_CHARS,
        placeholder="Ask anything about lifting",
        # not disabled while a question runs: Streamlit treats a changed `disabled` as a new widget and
        # empties it, which lost the question. Ask is disabled instead, so nothing can be sent meanwhile.
        disabled=paused,
    )
    submitted = button.form_submit_button("Ask", type="primary", disabled=busy or paused, width="stretch")
st.caption("Questions and answers are logged to improve the app.")
if len(question) >= MAX_CHARS:
    notice(
        "Note: the part after 300 characters was not sent. The limit keeps questions short and "
        "running costs down. Shorten your question or split it, so all of it is sent.",
        "blue",
    )
submitted = st.session_state.pop("send_example", False) or submitted
if submitted and question.strip() and not (busy or paused):
    # answered on the next run, so Ask and Edit show as disabled while it works
    st.session_state.update(running=question, result=None)
    st.rerun()

st.space(12)
if over_session:
    notice(
        f"Note: you have reached the limit of {MAX_QUESTIONS} questions for this session. "
        "A session lasts until you close or refresh the page. The limit keeps running costs down. "
        "Asking is paused here.",
        "blue",
    )
elif result and result["kind"] == "daily":
    notice(
        f"Note: Liftature has reached its limit of {DAILY_LIMIT} questions for today, shared by all "
        "visitors. The limit keeps running costs down and resets each day. Please come back later.",
        "blue",
    )

if busy:
    st.session_state.asked += 1
    st.session_state.last_question = st.session_state.running  # so a report can include it
    progress = st.empty()  # holds the live steps, cleared once the answer is ready
    footer()
    st.session_state.result = run_question(st.session_state.running, profile, progress)
    st.session_state.result["fresh"] = True
    st.session_state.running = None
    st.rerun()
elif result is None:
    if not paused:
        examples()  # suggestions for a blank page; hidden while an answer is showing
elif result["kind"] == "error":
    notice(
        "Something went wrong: Liftature could not finish this answer. Please try again in a moment. "
        "Your question is still in the box. This attempt may have counted toward your limit.",
        "red",
    )
elif result["kind"] == "refused":
    notice(
        "Note: Liftature can only answer questions about training and nutrition from the research. It can't "
        "change its rules, take on a role or show its instructions. Try asking about lifting instead.",
        "blue",
    )
elif result["kind"] in ("nopapers", "answer"):
    st.caption(f"Answered in {result['seconds']} second{'s' * (result['seconds'] != 1)}")
    if result["kind"] == "nopapers":
        no_papers()
    else:
        show_answer(result["summary"], result["papers"], fresh=result.pop("fresh", False))

footer()
st.html(CITATION_SCRIPT, unsafe_allow_javascript=True)
start_background()
