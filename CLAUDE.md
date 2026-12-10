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

## New features get their own worktree

When the user asks for a new feature, set this up before editing any file, without being asked.
Other sessions may be working in this repository at the same time.

1. From the main checkout, create a worktree and a `feature/<name>` branch from the latest `main`:

       git fetch origin
       git worktree add --no-track -b feature/<name> .claude/worktrees/<name> origin/main

2. Switch the session into it (`EnterWorktree` with `path`) and do all the work there.

Follow-up work on a feature that already has a branch stays on that branch.

## Keep the docs current

When a feature is finished, and before it is merged, check these two files and update them if the
feature affects them. `README.md` goes on the same branch. `int-skills.md` is private: it is ignored by
Git, lives only in the main checkout, and is edited there. Never commit it.

- `README.md`: what the app does, how it works, setup, commands, file layout and scores.
- `int-skills.md`: interview talking points and skills used, such as a new technique or tool, a hard
  problem solved, an experiment and its result, or a limitation added or fixed.

Only write what the code does and numbers that were actually measured. If neither file needs a
change, say so. Keep any *(note to the user)* in `int-skills.md` until the user fills it in.

A new worktree has none of the ignored files. Run Python with the main checkout's `.venv`, and copy
`.env.local`, `.neon` or `.streamlit/secrets.toml` across only if the task needs them.

### Cleaning up

Once the feature has been merged into `main` and pushed, remove its worktree and keep the branch:

    git fetch origin
    git merge-base --is-ancestor feature/<name> origin/main   # must succeed before removing
    git worktree remove .claude/worktrees/<name>

- Never delete the feature branch, locally or on GitHub.
- Remove only the worktree for your own feature.
- Removing a worktree also deletes its ignored files, so first copy out anything worth keeping, such
  as `eval/reports/`. If `git worktree remove` refuses, do not force it: tell the user why.
