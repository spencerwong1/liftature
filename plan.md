# Plan: Liftature (gym research RAG)

## Goal

A web app where gym beginners ask about training, hypertrophy, diet, protein and rest, and get
answers from open-access research with citations. It should be cheap to run and something I can
explain in interviews.

## Highest priority: every statement must be backed by the papers

The point of Liftature is evidence-based facts. If a statement isn't in the papers it cites, it must not
reach the reader. When a change trades accuracy against speed, cost or looks, accuracy wins.

No one can promise that a language model never says something unsupported. So the aim is layers of
checks that run in code, each measured, and a plain statement of what they miss.

**In place (code, not Claude, does the checking):**
- Claude gets only the papers found, and is told to use nothing else, to write "Not stated" rather than
  guess, and to give no suggestion without a citation.
- Titles, links, study types and the evidence count come from the database. The model can't invent them.
- Paper numbers that don't exist are dropped, citations are renumbered, "Paper 3 says" is rewritten,
  and a suggestion with no citation to a shown paper is removed.
- **Figure check (`src/grounding.py`):** a sentence stays only if every figure in it is in the text of the
  paper it cites (or is the reader's own age or weight, or a per-kg figure worked out for their weight).
  Doses, times and percentages must have the same unit there. Other sentences are removed, the page says
  so, and an answer with nothing checkable left is an error. On 66 saved answers it removed 1 invented
  dose in 1,418 sentences; made-up doses, times and percentages were let through 0.5 to 2.2% of the
  time.
- **Prompt injection (`src/safeguard.py`):** question and paper text can't forge the prompt's tags,
  obvious attacks are refused before any paid call, the prompt calls all of it data, and a reply that
  repeats the rules or holds markup or a link is an error. Open: not yet tried against the live model
  (needs a few Claude calls, with permission); a reworded attack can pass the phrase filter.
- Medical, drug and extreme-diet questions are referred on. That rule is in the prompt only, which is
  weaker than code.

**Still open, most important first:**
- [ ] **Meaning is not checked.** A sentence can use real figures and still misstate a finding ("better"
  for "no difference"). Options: make Claude quote the sentence of the paper behind each finding and
  check the quote appears word for word in the paper (costs tokens and wait; test it with
  `src/test_answers.py`, which costs Claude calls); or a small local model that checks a claim against
  its passage (memory on the free host may rule it out).
- [ ] **Spot-check answers against the papers by hand.** So far only figures have been checked. Mark the
  66 saved answers, and keep checking new ones.
- [ ] **Small whole numbers with no unit pass by chance** about 26% of the time (papers are full of small
  numbers). Try matching counts such as "N people" and "N studies" with a list of wordings.
- [ ] **True but computed figures are removed** (45 randomised and 38 completed gives "7 did not
  finish"). That is safe but loses useful limits. Decide whether to allow simple differences.
- [ ] Stop the protein range stretching to figures meant for other goals (it still happened in test
  answers: 1.2 to 3.2 g/kg)
- [ ] Don't turn rest cut-offs into a "60 to 90 seconds" target
- [ ] Log how many statements were removed per answer in Langfuse (now only a count in the server log)
- [ ] Check the relevance labels myself (they were judged from titles)
- [ ] More papers for rest, caffeine, sleep, cardio and carbs

## How it works

    BUILD (on my laptop)
    Europe PMC -> papers.csv -> XML -> clean text -> passages -> embeddings -> Postgres

    QUERY (on the web app)
    question + glossary terms -> embedding -> closest 60 passages, at most 3 per paper (keep 30)
    -> reranker -> up to 5 papers + abstracts -> Claude -> figure check -> short answer, one block per paper

## Tech stack

| Part | Tool |
|---|---|
| Language | Python |
| Papers | Europe PMC API |
| Embeddings | fastembed, `bge-small-en-v1.5` (local, free) |
| Reranker | `ms-marco-MiniLM-L-6-v2` (local, free) |
| Database | Postgres + pgvector on Neon (free tier) |
| Answers | Claude Haiku 5.5, low effort |
| Logging | Langfuse |
| Web page | Streamlit, on Streamlit Community Cloud |

## Done

- Collect, filter, download, chunk and ingest 198 papers (8,526 passages)
- Search: glossary expansion, per-paper cap (spreads the 30 passages across more papers), reranker, up to 5 papers with a few passages each. Right paper in the top 5 for 93% of 133 labelled questions (198 papers)
- Answers: fixed format, short answer with one overall range, superscript citations,
  referral for pain and drug questions, and the figure check
- App: onboarding saved in the browser, example questions, question limits, a live seconds counter and "Answered in N seconds"
- UI revamp (light and dark theme, serif short answer, wordmark, clearer source blocks, live progress list with spinner, worked-out figures highlighted); design notes in `DESIGN.md` and `JOURNEY.md`
- Speed: low effort and 5 papers, chosen by comparing 3, 4 and 5 papers at medium and low on 11 marked questions (66 calls, 2026-12-11). Low averaged 9.9 s against 15.1 s on the research questions, and both passed all 11 checklists
- Deployed from `main` (2026-12-10); auto-reload off
- Test sets: `src/evaluate.py` (search) and `src/test_answers.py` (answers)
- README brought up to date (198 papers, 146 questions)
- Tried and not used: query rewriting. Decided against: semantic chunking

## To do

### Before launch
- [ ] Ask one real question on the deployed app to check it end to end: 198 papers, the timer, low effort and the figure check (costs one Claude call)
- [ ] Check the app's sharing setting in Streamlit, then make it public and share it with gym friends
- [ ] Set a spending cap in the Anthropic account. The app's own limits are 300 characters, 10 questions a session and 100 a day, about 0.3 to 0.4 US cents a question
- [ ] Collect badly answered questions from Langfuse
- [ ] Decide whether protein answers are good enough (see the open items above)

### Showing it off
- [ ] README: architecture diagram and live link
- [ ] Add Liftature to my website

### Answer token limit, effort and model
`summarise()` caps thinking and answer together at 6,000 output tokens. The limit stays at 6,000
(decided 2026-12-10). The last answer cut off at the limit in Langfuse was on 2026-12-10, before the move
to low effort; none since. At low effort the largest answer in the 66 test runs was 3,484 tokens.

- [ ] At `low`, some short answers run past 60 words (2 of 9 at 5 papers): tighten the instruction
- [ ] Try another model (now Claude Haiku 5.5); Sonnet 5.5 costs 20 times as much per token, and the logged cost in `rag.py` would need its prices
- Before changing effort or model, compare answers with `src/test_answers.py` (costs Claude calls)

### Open product decisions
- [ ] The visit limit resets when the page is refreshed
- [ ] The daily limit message has no clock time
- [ ] Onboarding dropdown defaults (sex starts on "Prefer not to say")
- [ ] Underweight users silently lose the "for you" section
- [ ] The paper filter in `collect.py` excludes "older", "elderly" and "patients", which conflicts with the unbiased-tool rule
- [ ] Earlier versions of the private interview notes are still in the repository's Git history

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
