"""Web page for the gym research assistant: streamlit run src/app.py"""

import logging
import re

import streamlit as st

import rag
from glossary import expand

MAX_CHARS = 300  # limits keep one visitor from running up the bill
MAX_QUESTIONS = 10  # per visit
DAILY_LIMIT = 100  # all visitors together; resets at midnight UTC

def link_citations(answer: str, numbers: set[int]) -> str:
    """Turn [1] or [1, 3] into links that jump to that entry under Sources."""

    def link(match: re.Match) -> str:
        found = [int(n) for n in re.findall(r"\d+", match.group())]
        return "".join(
            f"[\\[{n}\\]](#source-{n})" if n in numbers else f"[{n}]" for n in found
        )

    return re.sub(r"\[\d+(?:\s*,\s*\d+)*\]", link, answer)


st.set_page_config(page_title="Gym research assistant", page_icon="🏋️")
st.title("🏋️ Gym research assistant")
st.caption(
    "Answers beginner lifting questions from open-access research, with links. "
    "General information, not medical advice: see a professional about pain, injury or drugs. "
    "Your question is sent to Claude."
)

st.session_state.setdefault("asked", 0)

with st.form("ask"):
    question = st.text_input(
        "Your question", max_chars=MAX_CHARS, placeholder="How long should I rest between sets?"
    )
    submitted = st.form_submit_button("Ask")

if submitted and question.strip():
    if st.session_state.asked >= MAX_QUESTIONS:
        st.warning("You've reached the question limit for this visit.")
        st.stop()
    st.session_state.asked += 1

    try:
        if not rag.claim_question(DAILY_LIMIT):
            st.warning("The app has reached today's question limit. Please come back tomorrow.")
            st.stop()
        with st.spinner("Searching the research..."):
            query = expand(question)
            passages = rag.retrieve(query)
        area = st.empty()
        answer = area.write_stream(rag.stream_answer(question, passages))
    except Exception:
        logging.exception("question failed")  # details go to the server log only
        st.error("Something went wrong. Please try again in a moment.")
        st.stop()

    sources = rag.cited_sources(answer, passages)
    # once the answer has finished streaming, redraw it with clickable citations
    area.markdown(link_citations(answer, {n for n, _ in sources}))
    if sources:
        st.subheader("Sources")
        for n, c in sources:
            # the target a citation scrolls to (only a number goes into the HTML)
            st.markdown(
                # scroll-margin stops Streamlit's top bar covering the source
                f'<div id="source-{n}" style="scroll-margin-top: 5rem"></div>',
                unsafe_allow_html=True,
            )
            st.markdown(f"**[{n}]** [{c['title']}]({c['url']}) ({c['year']}), {c['section']}")

    st.subheader("How this was found")  # always shown
    st.write("Searched for:", query)
    for n, c in enumerate(passages, 1):
        st.markdown(f"**[{n}] {c['title']}**: {c['section']}")
        st.text(c["text"])
