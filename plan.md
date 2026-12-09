# Plan: Liftature (gym research RAG)

## Goal

A web app where gym beginners ask about training, hypertrophy, diet, protein and rest, and get
answers from open-access research with citations. It should be cheap to run and something I can
explain in interviews.

## How it works

    BUILD (on my laptop)
    Europe PMC -> papers.csv -> XML -> clean text -> passages -> embeddings -> Postgres

    QUERY (on the web app)
    question + glossary terms -> embedding -> 30 closest passages -> reranker
    -> up to 5 papers + abstracts -> Claude -> short answer, one block per paper

## Tech stack

| Part | Tool |
|---|---|
| Language | Python |
| Papers | Europe PMC API |
| Embeddings | fastembed, `bge-small-en-v1.5` (local, free) |
| Reranker | `ms-marco-MiniLM-L-6-v2` (local, free) |
| Database | Postgres + pgvector on Neon (free tier) |
| Answers | Claude Haiku 5.5 |
| Logging | Langfuse |
| Web page | Streamlit, on Streamlit Community Cloud |

## Done

- Collect, filter, download, chunk and ingest 53 papers
- Search: glossary expansion, reranker, up to 5 papers with a few passages each
- Answers: fixed format, short answer with one overall range, superscript citations,
  referral for pain and drug questions
- App: onboarding saved in the browser, example questions, live progress, question limits
- Deployed; auto-reload off
- Test sets: `src/evaluate.py` (search) and `src/test_answers.py` (answers)
- Tried and not used: query rewriting. Decided against: semantic chunking

## To do

### Next
- [ ] Make the app public and share it with gym friends
- [ ] Collect badly answered questions from Langfuse

### Answer quality
- [ ] Stop the protein range stretching to figures meant for other goals (1.2-2.4)
- [ ] Don't turn rest cut-offs into a "60 to 90 seconds" target
- [ ] Spot-check answers against the papers
- [ ] Check the relevance labels myself (judged from titles)
- [ ] More papers for rest, caffeine, sleep, cardio and carbs

### Showing it off
- [ ] README: architecture diagram and live link
- [ ] Add Liftature to my website

### Later
- [ ] Bring back the personalised recommendation (paused; details are collected but only age is used)
- [ ] Hybrid (keyword + vector) search
- [ ] Rank meta-analyses above weaker studies
- [ ] Optional: only send papers whose reranker score clears a cut-off (or sits near the best one), instead of always 5. Saves a little cost and may cut stray figures; Claude already filters well, so test first with the stretched-range questions
- [ ] UI revamp, chat-style
- [ ] Short practical guides I write myself, labelled separately from research

### Accounts and paywall
- [ ] First test demand (free accounts or a "would you pay?" button)
- [ ] Logins; save details and goals
- [ ] Free users get 1-2 questions, then pay (e.g. Stripe)
- [ ] Privacy policy and handling of personal and health data
- [ ] Check hosting terms for commercial use; credit every paper
- [ ] Before charging: remove NonCommercial papers (PMC12927080) and recheck NoDerivatives ones (PMC11970409)

### Make it an app
- [ ] Try "Add to Home Screen"
- [ ] FastAPI service around `rag.py`, with a new web front end
- [ ] Native app later if people use it; check app store rules on payments and health advice
