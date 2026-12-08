"""Web page for the gym research assistant: streamlit run src/app.py"""

import logging

import streamlit as st

import rag
from glossary import expand

MAX_CHARS = 300  # limits keep one visitor from running up the bill
MAX_QUESTIONS = 10  # per visit
DAILY_LIMIT = 100  # all visitors together; resets at midnight UTC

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
        answer = st.write_stream(rag.stream_answer(question, passages))
    except Exception:
        logging.exception("question failed")  # details go to the server log only
        st.error("Something went wrong. Please try again in a moment.")
        st.stop()

    sources = rag.cited_sources(answer, passages)
    if sources:
        st.subheader("Sources")
        for n, c in sources:
            st.markdown(f"**[{n}]** [{c['title']}]({c['url']}) ({c['year']}), {c['section']}")

    with st.expander("How this was found"):
        st.write("Searched for:", query)
        for n, c in enumerate(passages, 1):
            st.markdown(f"**[{n}] {c['title']}**: {c['section']}")
            st.text(c["text"])
