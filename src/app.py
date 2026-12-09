"""Web page for the gym research assistant: streamlit run src/app.py"""

import html
import logging
import re

import streamlit as st

import rag
import storage
from glossary import expand
from reader import ACTIVITY, DIET_GOALS, EXPERIENCE, SEXES, TRAINING_GOALS, Profile
from tracing import observe

MAX_CHARS = 300  # limits keep one visitor from running up the bill
MAX_QUESTIONS = 10  # per visit
DAILY_LIMIT = 100  # all visitors together; resets at midnight UTC

EXAMPLES = [
    "How much protein should I eat?",
    "How long should I rest between sets?",
    "How much creatine should I take?",
]

def link_citations(answer: str, numbers: set[int]) -> str:
    """Turn [1] or [1, 3] into small raised links that jump to that paper."""

    def link(match: re.Match) -> str:
        found = [int(n) for n in re.findall(r"\d+", match.group(1))]
        marks = "".join(
            f'<a href="#source-{n}" target="_self">[{n}]</a>' if n in numbers else f"[{n}]"
            for n in found
        )
        return f"<sup>{marks}</sup>"

    # the result is shown as HTML, so first neutralise any HTML in Claude's text
    return re.sub(r"\s*\[(\d+(?:\s*,\s*\d+)*)\]", link, html.escape(answer, quote=False))


st.set_page_config(page_title="Liftature", page_icon="🏋️")
st.title("🏋️ Liftature")
st.markdown("**Lifting, according to the literature.**")
st.session_state.setdefault("asked", 0)


def footer() -> None:
    st.caption(
        "Answers come from open-access research, with links. General information, not medical "
        "advice: see a professional about pain, injury or drugs. Your question is sent to Claude, "
        "and questions and answers are logged to improve the app. Your details are saved in this "
        "browser, not in our database."
    )


def onboarding(current: Profile | None) -> None:
    st.subheader("About you" if current else "First, about you")
    with st.form("about_you"):
        left, right = st.columns(2)
        def number(column, label, low, high, name, **extra):
            return column.number_input(
                label, low, high, value=getattr(current, name, None), **extra
            )

        def choice(column, label, options, name):
            return column.selectbox(
                label, options, index=options.index(getattr(current, name, options[0]))
            )

        weight = number(left, "Weight (kg)", 30.0, 250.0, "weight_kg")
        height = number(right, "Height (cm)", 120.0, 230.0, "height_cm")
        age = number(left, "Age", 13, 100, "age", step=1)
        sex = choice(right, "Sex", SEXES, "sex")
        activity = choice(left, "Activity level", ACTIVITY, "activity")
        experience = choice(right, "Lifting experience", EXPERIENCE, "experience")
        training = choice(left, "Training goal", TRAINING_GOALS, "training_goal")
        diet = choice(right, "Diet goal", DIET_GOALS, "diet_goal")
        if st.form_submit_button("Continue"):
            if None in (weight, height, age):
                st.warning("Please fill in your weight, height and age.")
            else:
                st.session_state.profile = Profile(
                    weight, height, int(age), sex, activity, experience, training, diet
                )
                st.session_state.editing = st.session_state.forget = False
                st.rerun()


st.session_state.setdefault("editing", False)
st.session_state.setdefault("forget", False)
saved = storage.sync(st.session_state.get("profile"), st.session_state.forget)
if "profile" not in st.session_state and saved:
    st.session_state.profile = saved

profile = st.session_state.get("profile")
if profile is None or st.session_state.editing:
    onboarding(profile)
    footer()
    st.stop()
with st.popover("My details"):
    st.caption("Saved in this browser, not in our database.")
    if st.button("Edit"):
        st.session_state.editing = True
        st.rerun()
    if st.button("Forget"):
        del st.session_state.profile
        st.session_state.forget = True
        st.rerun()


def use_example() -> None:
    """Put the tapped example in the question box and send it."""
    if st.session_state.example:
        st.session_state.question = st.session_state.example
        st.session_state.send_example = True
        st.session_state.example = None  # so the same one can be tapped again


with st.form("ask"):
    question = st.text_input(
        "Your question",
        key="question",
        max_chars=MAX_CHARS,
        placeholder="Ask anything about lifting",
    )
    submitted = st.form_submit_button("Ask")
    st.caption("Questions and answers are logged to improve the app.")
submitted = st.session_state.pop("send_example", False) or submitted
submitted = submitted and bool(question.strip())  # Ask on an empty box does nothing

# suggestions for a blank page; hidden while an answer is showing, to keep it near the top
if not submitted:
    st.pills("Not sure what to ask? Try one:", EXAMPLES, key="example", on_change=use_example)
    footer()

if submitted:
    if st.session_state.asked >= MAX_QUESTIONS:
        st.warning("You've reached the question limit for this visit.")
        st.stop()
    st.session_state.asked += 1

    try:
        if not rag.claim_question(DAILY_LIMIT):
            st.warning("The app has reached today's question limit. Please come back tomorrow.")
            st.stop()
        progress = st.empty()  # holds the live steps, cleared once the answer is ready
        with progress.status("Working on it...", expanded=True) as status:

            def step(text: str, line: bool = True) -> None:
                """Show what's happening: in the heading, and as a new line unless it's a counter."""
                status.update(label=f"{text}...", expanded=True)
                if line:
                    st.write(text)

            with observe("question", input=question) as trace:
                step("Translating gym words into research terms")
                query = expand(question)
                papers = rag.find_papers(query, report=step)
                step(f"Reading {len(papers)} papers")
                for paper in papers:
                    st.caption(f"{paper['title']} ({paper['year']})")
                step("Claude is reading and comparing them")
                summary = rag.summarise(question, papers, report=step)
                step("Adding citations and links")
                trace.update(output=summary["short_answer"])
        progress.empty()
    except Exception:
        logging.exception("question failed")  # details go to the server log only
        st.error("Something went wrong. Please try again in a moment.")
        st.stop()

    entries = summary["papers"]
    numbers = {e["number"] for e in entries}
    st.markdown(
        f"**{link_citations(summary['short_answer'], numbers)}**", unsafe_allow_html=True
    )
    flag = summary["disagreement"]
    if flag:
        with st.container(border=True):
            icon = "⚠️" if flag["type"] == "conflict" else "ℹ️"
            st.markdown(f"{icon} {link_citations(rag.flag_text(flag), numbers)}", unsafe_allow_html=True)
    if profile.age < 18 and entries:  # set by code, so it can't be left out
        st.warning(
            "You're under 18 and research like this is mostly in adults. Take it with a grain "
            "of salt and check with a parent and doctor, especially about supplements."
        )
    if entries:
        st.caption(f"Evidence: {rag.evidence_line(summary, papers)}")
    for e in entries:
        n, paper = e["number"], papers[e["number"] - 1]
        # the target a citation scrolls to (only a number goes into the HTML);
        # scroll-margin stops Streamlit's top bar covering it
        st.markdown(
            f'<div id="source-{n}" style="scroll-margin-top: 5rem"></div>',
            unsafe_allow_html=True,
        )
        with st.expander(f"[{n}] {paper['title']} ({paper['year']}, {rag.study_label(paper)})"):
            for label, field in rag.FIELDS:
                st.markdown(f"**{label}:** {e[field]}")
            st.markdown(f"[Read the paper]({paper['url']})")

    footer()
