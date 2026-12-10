# Liftature

*Lifting, according to the literature.*

A research tool for gym beginners. Enter your details and goals, ask about training, diet or
recovery, and get a summary of open-access research with links, then suggestions tailored to you.

## How it works

    Build:  Europe PMC -> papers.csv -> XML -> passages -> embeddings -> Postgres (pgvector)
    Ask:    question + glossary terms -> embedding -> 30 closest passages -> reranker -> up to 5 papers + abstracts -> Claude -> fixed-format summary

- **Sources:** CC BY papers, mostly reviews and meta-analyses, hand-filtered for healthy adults.
- **Chunking:** by section, then whole paragraphs up to about 1,200 characters.
- **Embeddings:** `BAAI/bge-small-en-v1.5`, run locally.
- **Answers:** Claude Haiku 5.5. It returns a short answer and, per paper, who was studied, what was found and the limits. The code adds titles, study types and links,
  so it can't invent a URL.

## Retrieval scores

27 hand-labelled questions over 53 papers (`python src/evaluate.py`):

| | Vector search | With reranker |
|---|---|---|
| Right paper first | 85% | 93% |
| Right paper in top 5 | 96% | 100% |

The reranker (`ms-marco-MiniLM-L-6-v2`, run locally) re-orders the 30 closest passages and adds about
a second per search. Labels were judged from paper titles, so treat the scores as a guide.
This measures finding the right paper, not whether the answer is correct.

## Setup

Needs Python 3.12, a Postgres database with pgvector (this uses Neon)
and Claude API access.

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ant auth login   # or: export ANTHROPIC_API_KEY=...

Put `DATABASE_URL=...` in `.env.local`, then run `schema.sql` once (for example in Neon's SQL Editor).

## Use

    python src/download.py   # fetch the papers marked keep=y
    python src/rag.py ingest # parse, embed and store them (replaces what's there)
    python src/rag.py ask "How long should I rest between sets?"
    streamlit run src/app.py # web page
    python src/evaluate.py --glossary   # score retrieval as the app does it

To add papers, run `python src/collect.py`, mark new rows `y` or `n` in `data/papers.csv`,
then download and ingest again.

## Tests

GitHub Actions runs these on every push. They need no database or API key.

    pip install -r requirements-dev.txt
    pytest tests/test_core.py

## Browser test

    pip install -r requirements-dev.txt
    playwright install chromium
    python tests/ui_check.py --headed   # with the app already running

## Layout

    src/collect.py      search Europe PMC
    src/download.py     fetch full text
    src/rag.py          parse, chunk, store, search, answer
    src/app.py          web page
    src/tracing.py      log questions to Langfuse
    src/storage.py      remember details in the visitor's browser
    src/reader.py       onboarding details and safety limits
    src/evaluate.py     score retrieval
    src/test_answers.py save answers to test questions for marking
    src/glossary.py     gym phrases -> research terms
    schema.sql          database tables
    data/papers.csv     candidate papers; keep=y rows are used
    eval/               test questions and expected papers
    plan.md             roadmap

## Credits

The papers marked `y` in [data/papers.csv](data/papers.csv) are used, with authors, licence and link listed there.
Most are CC BY; a few carry NoDerivatives or NonCommercial terms (see the `license` column).

This is general information, not medical advice.
