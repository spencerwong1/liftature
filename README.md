# rag-llm

Ask questions about your own documents. Embeddings run locally; Claude writes the answer.

## Setup

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ant auth login   # or: export ANTHROPIC_API_KEY=...

## Use

    python collect.py     # find candidate papers (data/papers.csv)
    # mark the ones you want with y in the keep column
    python download.py    # fetch their full text
    python rag.py ingest
    python rag.py ask "How long should I rest between sets?"
