# Liftature: interview notes and skills

## The 30-second version

Lifting advice is full of unsupported claims. Liftature is a web app that answers gym questions from
102 open-access research papers, with citations you can click and check. It is a retrieval-augmented
generation (RAG) app in Python: Postgres with pgvector for search, a local reranker, Claude for the
summary and Streamlit for the page.

## Talking points

Each is a problem, what was done and why.

### Retrieval

- **Chunking by structure.** Papers arrive as XML, so passages follow sections and whole paragraphs
  (about 1,200 characters). Citation markers, tables, figures and sections like funding are removed.
  The title and section are embedded with each passage to keep its context. Semantic chunking was
  considered and not used.
- **Gym slang vs research language.** "Ice baths" is "cold water immersion" in papers. A small
  dictionary appends research terms to the query. It is free, predictable and testable.
- **Query rewriting was tried and rejected.** Having Claude reword the question showed no clear gain
  (hit@4 went from 81% to 78%, one run) and added a paid call. The glossary did better.
- **Removing glossary entries helped too.** Expanding "build muscle" pulled general training papers
  into questions about sleep, cardio and diet.
- **Two-stage search.** Vector search is fast but rough; a cross-encoder reads the question and
  passage together and reorders the shortlist. On the held-out set it lifted "right paper in top 5"
  from 71% to 80%, for about half a second.
- **Big reviews crowded out other papers.** They filled all 30 places sent to the reranker. Taking
  the closest 60 with at most 3 per paper raised the share of related papers reaching the top 5 from
  73% to 82% on clean questions (59% to 62% on casual wording), and searches got about 0.2 s faster.
- **No vector index, on purpose to mention.** With 4,585 passages Postgres compares every vector,
  which is exact and fast enough. At much larger sizes, add an HNSW index and accept approximate
  results.

### An agentic workflow I tried and left out

- **The idea.** The app runs one fixed search. I tried letting Claude read the results, decide whether
  they covered the question, and search again with its own query. Code capped it at two extra searches
  and two calls, and fell back to the first search if the check failed.
- **The first version judged badly.** It searched again on 14 of 27 straightforward questions, where
  relevant papers found fell from 88% to 84%, yet accepted results with clear gaps.
- **One fix.** Making it list each part of the question and the paper covering it, before deciding,
  cut the repeat searches to 4 of 27 and removed that drop.
- **The decision: leave it out.** On the 35 held-out questions "right paper in top 5" stayed at 80%.
  A search took about 5 seconds instead of 2, and each question needed one or two more paid calls.
  The only gain was one more of 10 hard questions fully covered, and I had revised the prompt after
  seeing those questions fail, so it was not a fair test.
- **What it shows.** Agentic is not automatically better. Measure it against the simple pipeline on
  questions it wasn't tuned on. The code is on the `feature/agentic-search` branch (one run per
  result, small question sets).

### Making answers faster: how I chose 5 papers at low effort

- **The problem.** On the live app, "How much protein do I need?" failed several times: Claude hit the
  6,000 output token limit before finishing. Answers also felt slow, and wait time mattered more to me
  than token cost.
- **Finding the cause.** The traces in Langfuse showed the failures. The wait was mostly Claude
  thinking and writing, with a few seconds of search before it.
- **First idea: send fewer papers.** Less to read should mean less thinking, so I tried 3 and then 4
  instead of 5. Single tries didn't settle it: protein took 18.1 s with 3 papers and 24.9 s with 4, and
  the 4-paper answer came within 41 tokens of the limit.
- **Why single tries misled me.** The same protein request, sent again and again, used anywhere from
  4,886 to over 6,000 output tokens.
- **Raising the limit** was ruled out: it caps what one question can cost, and a longer answer would
  not be a faster one.
- **A controlled comparison.** 11 questions with written checklists, at 3, 4 and 5 papers and at medium
  and low effort: 66 calls. Medium and low got the same papers, took turns going first and had no
  automatic retries.

| Papers, effort | Average Claude time | Checklists passed | Short answers over 60 words |
|---|---|---|---|
| 3, medium | 13.9 s | 11 of 11 | 3 of 9 |
| 3, low | 6.8 s | 10 of 11 | 6 of 9 |
| 4, medium | 16.3 s | 11 of 11 | 0 of 9 |
| 4, low | 8.1 s | 11 of 11 | 3 of 9 |
| 5, medium (before) | 15.1 s | 11 of 11 | 1 of 9 |
| **5, low (chosen)** | **9.9 s** | **11 of 11** | **2 of 9** |

Times and word counts are for the 9 research questions; the other 2 should be refused.

- **What it showed.** Effort mattered far more than paper count. Low was faster at every paper count,
  and its largest answer was 3,484 tokens against 5,314 on medium. My first idea, fewer papers, was the
  smaller lever.
- **Checking quality, not just time.** Short answers and personal suggestions were read for all 66, and
  the figures checked against the paper text. At 5 papers low was a bit thinner: 1.0 personal
  suggestions per answer against 1.4, and source summaries of 293 words against 316.
- **Why 5 papers and not 4.** At low, 4 was 1.8 s faster, but search finds the right paper in the top 5
  for 80% of the held-out questions, against 77% in the top 4 and 74% in the top 3.
- **Limits of the test.** One run per question and setting, checklists that test only one or two facts,
  and not every sentence was checked against its source. It supports "much faster, with no clear loss
  of quality", not "just as good".

*(Note to you: the answers were marked with Claude Code's help. Read a few medium and low pairs in
`eval/reports/20261211-papers-effort.md` so you can say what you noticed, and check that the reason
given for 5 papers is yours.)*

### Using an LLM reliably

- **Structured output.** Claude returns JSON matching a schema, so the page layout never depends on
  how it phrased things.
- **Code owns the facts it can.** Titles, links, study types and the evidence count come from the
  database and code. The model can't invent a URL.
- **Don't trust the output.** Code drops paper numbers that don't exist, renumbers citations so there
  are no gaps, and rewrites "Paper 3 says" if the model ignores that instruction.
- **Safety rules in code where possible.** The underweight check is calculated in Python. Medical and
  drug refusals are in the prompt, which is weaker; be ready to say so.
- **Prompt lessons.** Models tend to average figures, or turn "more than 60 seconds was better" into
  a recommended range. The prompt forbids both, and `eval/answers.csv` records what each answer must
  and must not say.
- **Cost control.** A small model, a cap on output tokens, character, session and daily limits, and
  token cost recorded per call.

### Engineering

- **Race-free daily limit.** One `INSERT ... ON CONFLICT DO UPDATE ... WHERE ... RETURNING`
  statement, so visitors arriving together can't both take the last question.
- **Safe re-ingest.** Delete and reload happen in one transaction; a failure leaves the old data.
- **Memory limits.** Embedding in batches of 256 used about 1.5 GB, so ingest uses 16. Reranking all
  passages at once more than doubled the app's memory, so it uses 4.
- **Neon pooled connections** share sessions, so prepared statements are turned off.
- **Untrusted text.** Model text is HTML-escaped before display. Saved browser data is validated
  before use. Errors are logged on the server, not shown to visitors.
- **Privacy by design.** Details stay in the browser; they and the personalised suggestions are kept
  out of logs. Visit counting stores only a number per day.
- **Failures that don't matter stay quiet.** Logging and visit counting never block an answer.
- **An animation that was slowing the answer.** Each progress step was held for 0.45 s with a `sleep`
  in the thread doing the work, so quick steps delayed the Claude call. I first moved the work to a
  background thread, then dropped the minimum altogether, which made the thread unnecessary: each
  step is now drawn as it happens. In a browser test with a faked Claude, the answer appeared 10.3 s
  after the click instead of 14.0 s.
- **99% test coverage with pytest.** 272 tests, measured with `pytest-cov` over the lines and
  branches of the Python in `src/`, run in CI on every push with no API key and read-only repository
  permissions. Claude, the models and the network are blocked by default, so a
  test that forgets a fake fails instead of spending money. The web page is driven with Streamlit's
  `AppTest`, and the SQL runs against a throwaway Postgres in CI, including 20 simultaneous requests
  against a daily limit of 5. Coverage does not measure answer quality: that is the evaluation.

### Serving it as an API

- **One pipeline, two front ends.** The web page and a FastAPI service both call `rag.py`, so the API
  is a thin layer with no copy of the RAG logic.
- **Protecting a paid endpoint.** An API key compared in constant time, closed if no key is set, input
  length checked before any work, and a daily cap shared with the web page.
- **Honest status codes.** 401 wrong key, 422 bad input, 429 daily limit, 503 database unavailable.
  Internal error details go to the log, not the caller.
- **Blocking work.** The endpoints are plain `def`, so FastAPI runs them in threads instead of
  stalling the event loop. It has not been load tested.
- **Containerised.** The Docker image carries Python, the libraries and both search models, so a new
  container needs no download. Measured locally: a 1.46 GB image, and about 380 MB of memory after one
  search.
- **Secrets stay out of the image.** `.dockerignore` excludes everything except the code and
  requirements; keys are passed in when the container starts. The server runs as a non-root user.
- **Layer order.** Libraries are installed before the code is copied, so a code change doesn't
  reinstall them.

### Product and design

- **Live progress** instead of a blank spinner, so a slow answer feels understandable.
- **Motion inside Streamlit.** The finished answer is revealed word by word with CSS delays (it is not
  token streaming), only the first time it is shown. Live steps are drawn as they happen, never held
  back to be seen.
- **Accessibility.** Colour contrast checked against WCAG by script, screen-reader labels on
  citations, status messages that don't rely on colour, and reduced-motion support.
- **Phone layout** checked at 360 to 430 px wide.
- **Working around the framework.** Streamlit has limits: the logo is drawn with spans because SVG is
  stripped, and one fixed script opens a source when its citation is clicked.
- **Cutting features.** A "papers disagree" flag was built and then removed. *(Add your reason.)*

## Weak spots and what's next

Saying these first usually goes well.

- The scores measure whether the right paper is found, **not whether the answer is true**. Answers
  are marked by hand. Next: automated checks that each claim is supported by its source.
- Labels were judged from titles, and the held-out set has been edited (seven slang questions were
  removed), so it is not a perfectly clean test.
- On the main set, "right paper first" fell from 93% at 53 papers to 78% at 102. More papers compete;
  the labels may also be missing good answers. The two causes haven't been separated.
- The session limit resets when the page is refreshed.
- Search is vector only. Hybrid keyword and vector search is the next experiment.
- Streamlit limits the interface. The FastAPI service could back a new front end; its container is not deployed,
  and has one shared key with no per-user limits.
- No user accounts, and no evidence yet of real usage. *(Update when you have visit numbers.)*

## Skills used

| Area | Skills | Where |
|---|---|---|
| Python | dataclasses, type hints, generators, context managers, caching | `src/` |
| RAG | XML parsing, chunking, embeddings, vector search, reranking, query expansion | `rag.py`, `glossary.py` |
| LLM engineering | Claude API, prompt design, JSON schema output, streaming, cost limits | `rag.py` |
| Agents (experiment, not in the app) | tool use, agent loop with limits and fallback | `feature/agentic-search` branch |
| Evaluation | labelled test sets, held-out set, hit rate, MRR, recall, A/B comparisons | `evaluate.py`, `eval/` |
| Databases | Postgres, SQL, pgvector, upserts, transactions, Neon | `schema.sql`, `rag.py` |
| Data collection | REST API, search queries, retries with backoff, licence tracking | `collect.py`, `download.py` |
| APIs | FastAPI, Pydantic validation, API key auth, HTTP status codes | `api.py` |
| Containers | Docker, Docker Compose, layer caching | `Dockerfile`, `compose.yaml` |
| Web | Streamlit, CSS, a little JavaScript, localStorage, responsive layout | `app.py`, `storage.py` |
| Design | user journey, design tokens, mockups, WCAG contrast | `DESIGN.md`, `JOURNEY.md`, `mocks/` |
| Observability | Langfuse tracing, token and cost tracking, error logging | `tracing.py` |
| Testing and CI | pytest, coverage, Streamlit AppTest, Playwright, GitHub Actions | `tests/`, `.github/` |
| Delivery | Git feature branches and worktrees, Streamlit Community Cloud | |
| AI-assisted development | Claude Code, with written project rules | `CLAUDE.md` |

## Questions to practise

- Why RAG instead of asking Claude directly, or fine-tuning?
- What is the difference between the embedding model and the reranker?
- How do you know the search is good? How do you know the answers are?
- What stops it making things up, and where can it still?
- Is it agentic? What did you try, and why did you leave it out?
- What happens with 100 times more papers, or 100 times more users?
- Which parts did you build yourself, and how did you use AI tools? Answer this honestly: much of the
  code was written with Claude Code, so be ready to explain the decisions and walk through `rag.py`.
