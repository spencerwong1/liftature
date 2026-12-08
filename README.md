# rag-llm

A research assistant for gym beginners. Ask about training, diet or recovery and get an answer
from open-access research, with a link to each study it cites.

## How it works

    Build:  Europe PMC -> papers.csv -> XML -> passages -> embeddings -> Postgres (pgvector)
    Ask:    question -> embedding -> closest 4 passages -> Claude -> answer + links

- **Sources:** CC BY papers, mostly reviews and meta-analyses, hand-filtered for healthy adults.
- **Chunking:** by section, then whole paragraphs up to about 1,200 characters.
- **Embeddings:** `BAAI/bge-small-en-v1.5`, run locally.
- **Answers:** Claude Haiku 5.5. It cites passage numbers and the code adds the links,
  so it can't invent a URL.

## Retrieval scores (baseline)

27 labelled questions over 16 papers. A hit means an expected paper was retrieved.

| Hit@1 | Hit@4 | MRR |
|---|---|---|
| 67% | 81% | 0.72 |

This measures finding the right paper, not whether the passage or the answer is correct.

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
    python src/evaluate.py   # score retrieval

To add papers, run `python src/collect.py`, mark new rows `y` or `n` in `data/papers.csv`,
then download and ingest again.

## Layout

    src/collect.py      search Europe PMC
    src/download.py     fetch full text
    src/rag.py          parse, chunk, store, search, answer
    src/evaluate.py     score retrieval
    schema.sql          database tables
    data/papers.csv     candidate papers; keep=y rows are used
    eval/questions.csv  test questions and expected papers
    plan.md             roadmap

## Credits

The papers marked `y` in [data/papers.csv](data/papers.csv) are CC BY; authors and links are listed there.

This is general information, not medical advice.
