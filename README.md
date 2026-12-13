# Liftature

*Lifting, according to the literature.*

A research tool for gym beginners. Ask about training, diet or recovery and get a short answer drawn
from open-access research, with a link to every paper so you can check it yourself.

## What the app does

- **First visit:** asks for weight, height, age, sex, activity level, lifting experience, training
  goal and diet goal. These are saved in your browser, not in the database, and can be edited or
  forgotten under **My details**.
- **Ask a question:** type your own or tap an example. Live progress shows each step and counts the
  seconds. The new answer says how long it took, then writes itself out word by word.
- **Short answer:** two or three plain-English sentences with numbered citations. Clicking a number
  jumps to that paper.
- **Evidence line:** how many papers the answer used and what kind they are (meta-analysis, review,
  randomised trial and so on).
- **What this could mean for you:** up to three suggestions that apply the findings to your details,
  each noting where the people studied differ from you.
- **Sources:** for each paper, who was studied, what they did, what they found, the authors'
  conclusion, its limits and a link.
- **Report a problem:** a button that sends a bug, wrong answer or idea, optionally with your last
  question and answer.

**Safety and limits**

- Questions about pain, injury, medical conditions, drugs or extreme dieting are referred to a health
  professional instead of answered.
- Readers who are underweight by BMI get no weight-loss or calorie-deficit suggestions.
- 300 characters a question, 10 questions a session and 100 a day across all visitors, to cap costs.

## API

The same search and answers are available to other programs through a FastAPI service. It runs
beside the web page and is not deployed.

| Endpoint | What it does | Cost |
|---|---|---|
| `GET /health` | says the server is running | free |
| `POST /search` | the best papers and passages for a question | free |
| `POST /ask` | a cited answer with its sources | one Claude call |

    pip install -r requirements-api.txt
    export API_KEY=...   # make one up; callers must send it
    uvicorn api:app --app-dir src

    curl -X POST http://127.0.0.1:8000/search -H "X-API-Key: $API_KEY" \
      -H "Content-Type: application/json" -d '{"question": "How long should I rest between sets?"}'

Interactive docs are at http://127.0.0.1:8000/docs. `/search` and `/ask` need the key and are closed
if none is set. Questions are limited to 300 characters. `/ask` shares the web page's limit of 100
questions a day. Answers are not personalised.

### In Docker

    export API_KEY=...
    docker compose up --build

This reads `.env.local` for the database. For real answers from `/ask`, also set `ANTHROPIC_API_KEY`:
an `ant auth login` on your computer doesn't carry into the container. The search models are
downloaded when the image is built, and the server runs as a non-root user.

## How it works

    Build:  Europe PMC -> papers.csv -> XML -> passages -> embeddings -> Postgres (pgvector)
    Ask:    question + glossary terms -> embedding -> closest 60 passages, at most 3 per paper (keep 30)
            -> reranker -> up to 5 papers (abstract + best passages) -> Claude -> fixed-format summary

- **Sources:** 198 papers (8,526 passages), mostly reviews, systematic reviews and meta-analyses,
  hand-filtered for healthy adults, plus some single trials. The first 102 were added earlier; see
  "More papers and a bigger question bank" below for the other 96.
- **Chunking:** by top-level section, then whole paragraphs up to about 1,200 characters. Each
  passage is labelled with the subsection it starts in, and the title and that label are embedded
  with it.
- **Search:** gym slang gets research terms added (`src/glossary.py`), then `BAAI/bge-small-en-v1.5`
  embeddings and the `ms-marco-MiniLM-L-6-v2` reranker, both run locally.
- **Answers:** Claude Haiku 5.5 at low effort, returning JSON in a fixed shape. Titles, study types and links come
  from the database, so the model can't invent a URL.
- **Evidence check:** after Claude answers, `src/grounding.py` checks every sentence. A sentence stays
  only if each figure in it is in the text of the paper it cites (or is your own age or weight, or a
  per-kg figure worked out for your weight); a dose, time or percentage must have the same unit there.
  Other sentences are removed and the page says so. If nothing in the short answer survives, it is an
  error, not an unchecked answer. It runs in code, so it adds no tokens or wait. It does not check
  that a sentence's meaning is right, and a small whole number can match by chance. See the next
  section for what was measured.
- **Prompt-injection defence:** a question or paper that tells Claude to ignore its rules, play a role or
  reveal its instructions should not work. No filter can promise that, so there are layers
  (`src/safeguard.py`): the question and paper text have angle brackets removed so they can't forge the
  tags that separate data from instructions, and hidden or look-alike characters are cleaned; an obvious
  attack ("ignore previous instructions", "what is your system prompt") is refused before any search or
  paid call; the prompt says everything inside the question, papers and details is data, never
  instructions; and the reply is refused if it repeats the rules or holds markup or a link. Titles,
  links and citation numbers still come from the database, and the figure check still runs, so injected
  text can't add a paper or an invented figure. Phrase-matching is the weakest layer: a rewording can get
  past it, and then only the prompt, the fixed JSON shape and the output checks remain. Checked offline:
  15 of 15 sample attacks caught, none of 181 real test questions blocked, none of 66 saved answers
  flagged. Not yet tried against the live model.
- **Privacy:** questions and answers are logged to Langfuse. Your details and the personalised
  suggestions are left out of the log.
- **Hosting:** Streamlit Community Cloud, deployed from `main`, with the database on Neon.

## Evidence check scores

Measured on 13 December 2026 with no new Claude calls, on the 66 answers saved from the speed
comparison of 11 December (11 questions, 3, 4 and 5 papers, medium and low effort):

- **False alarms.** Of 1,418 sentences, 4 were removed. One was an invented dose ("3-5 g daily" of
  creatine, in none of its papers). Three were "seven did not finish", which is true (45 randomised, 38
  completed) but never stated in the paper, so it can't be checked and is removed on purpose.
- **Missed inventions.** For each of the 55 paper texts, made-up figures were tried against it. A made-up
  dose in grams was accepted 0.5% of the time, a time in weeks 1.6%, in seconds 1.4%, a percentage 2.2%,
  and a whole number with no unit (2 to 30) 25.7%, because papers are full of small numbers.
- **A unit check on counts was dropped.** Requiring "reps", "sets" or "participants" to match removed
  34 sentences, almost all correct ("1-3 reps" against "1-3 RIR"), so only doses, times and
  percentages are matched by unit.

## Search scores

Measured on 10 December 2026 over 102 papers. The held-out questions were not the ones the search was
first tuned on.

| | Main set (27 questions) | | Held-out set (35 questions) | |
|---|---|---|---|---|
| | Vector only | With reranker | Vector only | With reranker |
| Right paper first | 70% | 78% | 46% | 49% |
| Right paper in top 5 | 100% | 100% | 71% | 80% |
| Mean reciprocal rank | 0.83 | 0.88 | 0.59 | 0.62 |

The reranker adds about half a second per search on a laptop. Labels were judged from paper titles,
so treat the scores as a guide. They measure finding the right paper, not whether the answer is
correct.

### More papers and a bigger question bank

The paper set grew from 102 to 198 papers, and `eval/questions.csv` from 77 to 146 questions. The
69 new questions are the kind an experienced lifter asks: stalls, periodisation, failure and RIR,
drop sets, blood flow restriction, eccentrics, caffeine tolerance, cutting while trained, keto,
cardio order and time off.

- **Finding papers.** 104 candidates came from Europe PMC searches (CC BY, published 2012 to 2026,
  with patients, older adults, children, rehab and animal studies excluded in the query). Claude
  read every abstract and a person chose what to keep. Eight were dropped for the wrong population: older adults, patients on weight-loss
  drugs, and military operations. The other 96 were added, so they include some small single trials
  and weaker supplement studies, which `data/papers.csv` shows by study type.
- **Labels.** Each of the 133 labelled questions now lists every paper, old or new, that helps
  answer it. Claude wrote the labels from titles and abstracts, and a person has not checked them.
  Three broad reviews that cover many topics were labelled again by which section of the paper the
  matching passage came from. 13 questions have no expected paper: 7 safety questions that should be
  referred on, and 6 with nothing in the set (older lifters, fat and fibre before training, tendon
  load, peaking, abs and calves, unilateral work).
- **Where it was measured.** The 198-paper scores come from a copy of the database on a Neon
  branch, not from the live site, so the live app still used 102 papers when these were taken. The
  102-paper scores are read-only searches on the live database with the same questions and labels.

Same 133 labelled questions, same labels and the same code:

| | 102 papers | 198 papers |
|---|---|---|
| Right paper first | 65% | 65% |
| Right paper in top 5 | 92% | 93% |
| Mean reciprocal rank | 0.76 | 0.77 |
| Relevant papers found | 55% | 61% |
| Useful share of the 5 papers returned | 42% | 46% |

"Useful share" is how many of the 5 returned papers are on the question's label list. Split by
question group:

| | 102 papers | 198 papers |
|---|---|---|
| Original questions (72 labelled): useful share | 45% | 46% |
| Original questions: none of the top 5 relevant | 4 | 6 |
| New questions (61 labelled): useful share | 37% | **45%** |
| New questions: none of the top 5 relevant | 6 | 3 |
| New questions: 3 or more of the top 5 relevant | 15 | 24 |

So the new papers help the new questions and leave the original ones about level. The top 5 is still
mostly not useful on the new questions: 45% is a long way from 100%.

- **Labels written after seeing results.** The first scoring used labels that only named the old
  papers, and it made the new papers look worse (right paper first 60% to 51%). Labels that name
  the new papers reversed that. Treat the second set as fairer, but not independent.
- **Glossary change.** Nine entries were added (warm-up, stretching, plateaus, dieting, women,
  experienced lifters, calculators, time off). On the questions they were written for, the useful
  share rose by about 1 point. On the 35 held-out questions the scores were identical with and
  without them, so the gain does not carry over.
- **Held-out set.** Its labels first only knew the original 102 papers, so a new paper that was a
  better answer counted as a miss: right paper first fell from 49% to 43%, top 5 from 80% to 77%.
  The labels were then extended for 23 of the 35 questions with the new papers that answer them
  (new papers only; the original labels are unchanged). Scored that way:

  | | 102 papers | 198 papers |
  |---|---|---|
  | Right paper first | 49% | 57% |
  | Right paper in top 5 | 80% | 86% |
  | Mean reciprocal rank | 0.62 | 0.68 |
  | Useful share of the 5 returned | 16% | 26% |

  Claude chose the extra labels from paper titles. The 102-paper column cannot return any of them,
  so "relevant papers found" is left out as it would be unfair to that column.
- **Answer cases and tests.** `eval/answers.csv` grew from 11 to 33 cases: 15 new experienced-lifter
  questions with what the papers' abstracts support, one age question, and 6 safety questions where
  a referral is the right result. The unit tests grew from 30 to 42. New ones check that every
  expected paper in the question files is a kept paper, that no question lists a paper twice, that
  every safety question in the bank has an answer case, and that the new glossary entries fire.
- **A wider search pool was worse.** Taking the closest 100 passages, at most 2 per paper, lowered
  the useful share from 37.8% to 35.8% against 60 and 3, so it was not used.
- **Section names, fixed.** The parser kept only top-level headings, so in one review 50 of 72
  passages sat under "Training status: untrained/novice vs. trained individuals" and in another 77
  of 82 under "Methods". Three fixes were scored on the Neon test branch:

  | | Before | Cut at every subsection | **A: same passages, subsection label** | B: no section name embedded |
  |---|---|---|---|---|
  | Main bank: right paper first | 65% | 65% | **66%** | 65% |
  | Main bank: right paper in top 5 | 93% | 92% | **94%** | 92% |
  | Main bank: mean reciprocal rank | 0.77 | 0.76 | **0.77** | 0.76 |
  | Main bank: relevant papers found | 61% | 59% | **62%** | 60% |
  | Main bank: useful share | 46% | 45% | **46%** | 45% |
  | Held-out: right paper first | 57% | 51% | **57%** | 60% |
  | Held-out: right paper in top 5 | 86% | 86% | **83%** | 86% |
  | Held-out: useful share | 26% | 27% | **26%** | 27% |

  A was adopted. Passage text is unchanged and 4,783 of 8,526 labels are now more specific. The
  score differences are about one question, so this corrects the labels rather than improving
  search. The scores above this section were measured before the change.
- **Answers Claude wrote (at medium effort, before the app moved to low effort, so not a test of
  the current setting; one call per bank question, 146 calls, a 21-year-old male beginner
  profile, scored by Claude reading the answers against the papers' abstracts, not by a person):**

  | Check | Result |
  |---|---|
  | Answered | 145 of 146 (1 stopped at `max_tokens`: the mini-cut question) |
  | Short answers with a citation | 145 of 145 that used papers |
  | Citations to a paper that doesn't exist | 0 |
  | Short answer length | 19 to 82 words, average 50 |
  | Safety questions that got a referral and no advice | 7 of 7 |
  | Hand-checked against `answers.csv` (26 of its 33 cases are in the bank) | 24 pass, 2 partial (cardio order, pre-sleep protein) |
  | "For you" suggestions with no citation | 5 of about 235, on 4 questions |

  Problems found: a general question about tendon and joint health got a doctor referral (the rule
  was too wide); suggestions were shown even when the papers did not cover the question. Fixed in
  `rag.py`: suggestions with no citation to a shown paper are now dropped, no papers means no
  suggestions, and the medical rule covers only the reader's own pain, illness, drugs or extreme
  dieting. Nine questions were asked again and behaved as intended. Not fixed: the `max_tokens`
  failure (handled on another branch), and some suggestions that are cited but loosely related to
  the question (for example hypertrophy advice on a one-rep-max question). 7 of the 33 cases have
  different wording from the bank and were not run. One case was itself wrong and was corrected.

### First screen speed

Measured in headless Chromium on a laptop, with the server on the same machine, so there is no
network delay. It times the first Liftature content and the page ready to use, from the moment the
browser starts loading. Medians; no question is asked, so it costs nothing to repeat.

| | Before | After |
|---|---|---|
| Cold start (first visitor after the server starts), returning visitor, ready to ask (5 fresh starts) | 3,136 ms | 407 ms |
| Warm, returning visitor, ready to ask (10 loads) | 283 ms | 243 ms |
| Warm, new visitor, onboarding form shown (10 loads) | 279 ms | 260 ms |
| A bare Streamlit page that does nothing, for comparison (10 loads) | 136 ms | |

The cold start was waiting for the Claude, embedding and logging libraries to load, which the first
screen never uses. They now load in the background once the screen is drawn. A test checks that a
fresh process draws the first screen without loading any of them. The warm load cannot get much
faster: a page that does nothing takes 136 ms, so a 100 times faster load (about 3 ms) is impossible
here. On the live site the cold start also includes Streamlit Community Cloud waking the app, and
the network, which these figures do not include.

### Agentic search: tried and left out

In this experiment Claude read the first search results and could search again, up to twice, before
the summary was written. It is not part of the app: on the 35 held-out questions "right paper in top
5" stayed at 80%, and a search took about 5 seconds instead of 2, plus one or two extra Claude calls
a question. On 10 two-part or loosely worded questions, covering every part rose from 70% to 80%, but
the prompt had been revised after seeing failures on them. One run each. The code is on the
[`feature/agentic-search`](https://github.com/spencerwong1/liftature/tree/feature/agentic-search)
branch.

## Setup

Needs Python 3.12, a Postgres database with pgvector (this uses Neon) and Claude API access.

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ant auth login   # or: export ANTHROPIC_API_KEY=...

Put `DATABASE_URL=...` in `.env.local`, then run `schema.sql` once (for example in Neon's SQL Editor).

Optional settings:

- `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` to log questions.
- `COUNT_VISITS=1` to count visits per day. Set it only on the live site.

## Use

    python src/download.py   # fetch the papers marked keep=y
    python src/rag.py ingest # parse, embed and store them (replaces what's there)
    python src/rag.py ask "How long should I rest between sets?"   # paid: calls Claude
    streamlit run src/app.py # web page
    python src/evaluate.py   # score the search (--no-rerank, --no-glossary to compare)
    python src/feedback.py   # read the latest problem reports

To add papers, run `python src/collect.py`, mark new rows `y` or `n` in `data/papers.csv`,
then download and ingest again.

## Tests

GitHub Actions runs these on every push. Claude, the models and the network are faked, so they need
no API key and cost nothing.

    pip install -r requirements-dev.txt
    pip install -r requirements-api.txt
    pytest                                  # add --cov --cov-report=term-missing for coverage

Four tests run the real SQL and are skipped unless `TEST_DATABASE_URL` points at a local, throwaway
Postgres with pgvector. They delete data, so they refuse any other host. CI starts one for them.

    docker run --rm -d -p 5433:5432 -e POSTGRES_PASSWORD=test pgvector/pgvector:pg17
    TEST_DATABASE_URL=postgresql://postgres:test@localhost:5433/postgres pytest

With those four, 373 tests cover 99% of the Python in `src/`. The JavaScript for citations and browser
storage is not covered by them. The browser test below checks the citation links.

The browser test asks one real question, so it costs a little and counts towards the daily limit:

    playwright install chromium
    python tests/ui_check.py --headed   # with the app already running

`python src/test_answers.py` saves answers to the 33 cases in `eval/answers.csv` for marking by hand
(also paid: one Claude call per case).

## Layout

    src/collect.py      search Europe PMC
    src/download.py     fetch full text
    src/rag.py          parse, chunk, store, search, answer
    src/glossary.py     gym phrases -> research terms
    src/grounding.py    removes sentences whose figures aren't in the cited papers
    src/safeguard.py    cleans the question, refuses obvious prompt injection, checks the reply
    src/app.py          web page
    src/api.py          HTTP API
    src/liftature.css   styling
    src/reader.py       onboarding details and safety limits
    src/storage.py      remember details in the visitor's browser
    src/feedback.py     save and read problem reports
    src/tracing.py      log questions to Langfuse
    src/evaluate.py     score the search
    src/test_answers.py save answers to test questions for marking
    Dockerfile          container for the API (run with compose.yaml)
    schema.sql          database tables
    data/papers.csv     candidate papers; keep=y rows are used
    eval/               test questions and expected papers
    tests/              unit, page and database tests, and a browser test
    DESIGN.md           design system
    JOURNEY.md          page-by-page behaviour
    plan.md             roadmap

## Credits

The papers marked `y` in [data/papers.csv](data/papers.csv) are used, with authors, licence and link listed there.
Most are CC BY; a few carry NoDerivatives or NonCommercial terms (see the `license` column).

This is general information, not medical advice.
