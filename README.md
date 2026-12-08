# rag-llm

Ask questions about your own documents. Embeddings run locally; Claude writes the answer.

## Setup

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ant auth login   # or: export ANTHROPIC_API_KEY=...

## Use

Put `.md` or `.txt` files in `docs/` (git ignores them, except the example), then:

    python rag.py ingest
    python rag.py ask "What is rag-llm?"
