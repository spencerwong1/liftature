# Plan: Liftature (gym research RAG)

## Goal

A web app where gym beginners ask about training, hypertrophy, diet, protein and rest, and get
answers from open-access research with citations. It should be cheap to run and something I can
explain in interviews.

## How it works

    BUILD (on my laptop)
    Europe PMC -> papers.csv -> XML -> clean text -> passages -> embeddings -> Postgres

    QUERY (on the web app)
    question + glossary terms -> embedding -> closest 60 passages, at most 3 per paper (keep 30)
    -> reranker -> up to 4 papers + abstracts -> Claude -> short answer, one block per paper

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

- Collect, filter, download, chunk and ingest 102 papers (4,585 passages)
- Search: glossary expansion, per-paper cap (spreads the 30 passages across more papers), reranker, up to 4 papers (was 5) with a few passages each
- Search quality: share of related papers reaching the top 5 went from 69% to 82% on clean questions (62% on casual wording); the free eval gives right paper in the top 5 for 100% of `questions.csv` and 80% of the held-out set
- Answers: fixed format, short answer with one overall range, superscript citations,
  referral for pain and drug questions
- App: onboarding saved in the browser, example questions, question limits
- UI revamp (light and dark theme, serif short answer, wordmark, clearer source blocks, live progress list with spinner, worked-out figures highlighted); design notes in `DESIGN.md` and `JOURNEY.md`
- Deployed from `main` (2026-12-10); auto-reload off
- Test sets: `src/evaluate.py` (search) and `src/test_answers.py` (answers)
- Tried and not used: query rewriting. Decided against: semantic chunking

## To do

### Next
- [ ] Ask one real question on the deployed app to check the new interface and progress steps end to end (costs one Claude call)
- [ ] Update the README (still says 27 questions and 53 papers)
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

### Answer token limit, effort and model
`summarise()` caps thinking and answer together at 6,000 output tokens. In test calls (2026-12-10) a
protein question used 4,400-5,000, frequency 3,000-3,800 and creatine 1,800-2,700. A question that
hits the cap shows the reader an error and is still paid for. None of the test calls did.

- [ ] Check Langfuse for `summarise` entries at 6,000 output tokens, to see if visitors have hit it
- [ ] Raise the limit, e.g. to 10,000: normal answers cost the same; the worst-case output cost goes from 0.3 to 0.5 cents a question
- [x] Lower effort: now `low` with 4 papers (compared on 11 questions, 2026-12-11)
- [ ] At `low`, some short answers run past 60 words: tighten the instruction
- [ ] Try another model (now Claude Haiku 5.5); Sonnet 5.5 costs 20 times as much per token, and the logged cost in `rag.py` would need its prices
- Before changing effort or model, compare answers with `src/test_answers.py` (costs Claude calls)

### Open product decisions
- [ ] The visit limit resets when the page is refreshed
- [ ] The daily limit message has no clock time
- [ ] Onboarding dropdown defaults (sex starts on "Prefer not to say")
- [ ] Underweight users silently lose the "for you" section
- [ ] The paper filter in `collect.py` excludes "older", "elderly" and "patients", which conflicts with the unbiased-tool rule

### Later
- [ ] Bring back the personalised recommendation (paused; details are collected but only age is used)
- [ ] Hybrid (keyword + vector) search
- [ ] Rank meta-analyses above weaker studies
- [ ] Optional: only send papers whose reranker score clears a cut-off (or sits near the best one), instead of always 5. Saves a little cost and may cut stray figures; Claude already filters well, so test first with the stretched-range questions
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
