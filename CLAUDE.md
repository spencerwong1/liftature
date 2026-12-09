# Rules for this project

## Never spend API credits without permission

Do not run anything that uses the user's Anthropic API credits unless the user has said yes to that
specific run. Say what you want to run, why, and roughly how many Claude calls it makes, then wait.
Permission for one run does not cover the next.

This includes:

- `python src/rag.py ask ...`
- `python src/test_answers.py`
- `python src/evaluate.py --rewrite`
- `python tests/ui_check.py`, or any browser script that submits a question
- asking a question in the running app, locally or live
- any script that calls `rag.summarise`, `rag.rewrite` or the Anthropic client

Free to run without asking: `python src/evaluate.py` (without `--rewrite`), search-only code such as
`rag.find_papers`, ingesting and downloading papers, and browser checks that never submit a question.

## Branches

Work on feature branches only. `main` deploys the live app, so merge into it only when asked.
