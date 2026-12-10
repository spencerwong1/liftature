# Liftature

*Lifting, according to the literature.*

A research tool for gym beginners. Ask about training, diet or recovery and get a short answer drawn
from open-access research, with a link to every paper so you can check it yourself.

## What the app does

- **First visit:** asks for weight, height, age, sex, activity level, lifting experience, training
  goal and diet goal. These are saved in your browser, not in the database, and can be edited or
  forgotten under **My details**.
- **Ask a question:** type your own or tap an example. Live progress shows each step.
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

## How it works

    Build:  Europe PMC -> papers.csv -> XML -> passages -> embeddings -> Postgres (pgvector)
    Ask:    question + glossary terms -> embedding -> closest 60 passages, at most 3 per paper (keep 30)
            -> reranker -> up to 5 papers -> Claude checks them, and may search again
            -> up to 5 papers (abstract + best passages) -> Claude -> fixed-format summary

- **Sources:** 102 papers (4,585 passages), mostly reviews, systematic reviews and meta-analyses,
  hand-filtered for healthy adults.
- **Chunking:** by section, then whole paragraphs up to about 1,200 characters. The title and section
  are embedded with each passage.
- **Search:** gym slang gets research terms added (`src/glossary.py`), then `BAAI/bge-small-en-v1.5`
  embeddings and the `ms-marco-MiniLM-L-6-v2` reranker, both run locally.
- **Agentic search:** Claude Haiku 5.5 reads the titles and abstracts from the first search and
  decides whether to search again, and for what (`src/agent.py`). Code caps it at two extra searches
  and two calls. If the check fails, the first search is used.
- **Answers:** Claude Haiku 5.5, returning JSON in a fixed shape. Titles, study types and links come
  from the database, so the model can't invent a URL.
- **Privacy:** questions and answers are logged to Langfuse. Your details and the personalised
  suggestions are left out of the log.
- **Hosting:** Streamlit Community Cloud, deployed from `main`, with the database on Neon.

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

### With the agent

One run each on 10 December 2026, as "without → with". The hard set is 10 two-part or loosely worded
questions; the agent's prompt was revised after seeing it fail on them, so it is not a clean test.

| | Main set (27) | Held-out set (35) | Hard set (10) |
|---|---|---|---|
| Right paper in top 5 | 100% → 100% | 80% → 80% | 90% → 100% |
| Mean reciprocal rank | 0.88 → 0.89 | 0.62 → 0.63 | 0.68 → 0.72 |
| Relevant papers found | 88% → 90% | 80% → 80% | 57% → 64% |
| Every part covered | 100% → 100% | 80% → 80% | 70% → 80% |
| Questions searched again | 4 | 4 | 2 |
| Seconds per search | 2.2 → 5.7 | 2.6 → 5.1 | 2.2 → 5.4 |

No measurable gain on the held-out set. A small gain on two-part questions, for a few seconds and one
or two extra Claude calls a question.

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
    python src/evaluate.py   # score the search (--no-rerank, --no-glossary, --hard, --holdout)
    python src/evaluate.py --agent   # paid: score the search with the agent
    python src/feedback.py   # read the latest problem reports

To add papers, run `python src/collect.py`, mark new rows `y` or `n` in `data/papers.csv`,
then download and ingest again.

## Tests

GitHub Actions runs these on every push. They need no database or API key.

    pip install -r requirements-dev.txt
    pytest tests/test_core.py

The browser test asks one real question, so it costs a little and counts towards the daily limit:

    playwright install chromium
    python tests/ui_check.py --headed   # with the app already running

`python src/test_answers.py` saves answers to fixed questions for marking by hand (also paid).

## Layout

    src/collect.py      search Europe PMC
    src/download.py     fetch full text
    src/rag.py          parse, chunk, store, search, answer
    src/glossary.py     gym phrases -> research terms
    src/agent.py        Claude checks the search and may search again
    src/app.py          web page
    src/liftature.css   styling
    src/reader.py       onboarding details and safety limits
    src/storage.py      remember details in the visitor's browser
    src/feedback.py     save and read problem reports
    src/tracing.py      log questions to Langfuse
    src/evaluate.py     score the search
    src/test_answers.py save answers to test questions for marking
    schema.sql          database tables
    data/papers.csv     candidate papers; keep=y rows are used
    eval/               test questions and expected papers
    tests/              unit tests and browser test
    DESIGN.md           design system
    JOURNEY.md          page-by-page behaviour
    plan.md             roadmap
    int-skills.md       interview notes

## Credits

The papers marked `y` in [data/papers.csv](data/papers.csv) are used, with authors, licence and link listed there.
Most are CC BY; a few carry NoDerivatives or NonCommercial terms (see the `license` column).

This is general information, not medical advice.
