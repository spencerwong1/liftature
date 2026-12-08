"""Score retrieval: how often is an expected paper among the passages found?

Label questions in eval/questions.csv (expected_paper: one or more IDs,
separated by spaces; any of them counts), then run: python src/evaluate.py
Add --rewrite to reword each question with Claude before searching (paid).
Add --glossary to append research terms from src/glossary.py (free).
"""

import csv
import sys
from pathlib import Path

import rag
from glossary import expand

QUESTIONS = Path(__file__).resolve().parent.parent / "eval" / "questions.csv"
K = 4


def main(use_rewrite: bool, use_glossary: bool) -> None:
    with QUESTIONS.open(newline="", encoding="utf-8-sig") as f:
        labelled = [row for row in csv.DictReader(f) if row["expected_paper"].strip()]

    ranks, misses = [], []
    for row in labelled:
        expected = set(row["expected_paper"].split())
        query = rag.rewrite(row["question"]) if use_rewrite else row["question"]
        if use_glossary:
            query = expand(query)
        found = [passage["id"] for passage in rag.retrieve(query, K)]
        rank = next((n for n, pmcid in enumerate(found, 1) if pmcid in expected), None)
        ranks.append(rank)
        if rank is None:
            misses.append((row["question"], query, expected, found))

    total = len(ranks)
    print(f"Questions scored: {total}")
    print(f"Hit@1: {sum(r == 1 for r in ranks) / total:.0%}")
    print(f"Hit@{K}: {sum(r is not None for r in ranks) / total:.0%}")
    print(f"MRR:   {sum(1 / r for r in ranks if r) / total:.2f}")
    for question, query, expected, found in misses:
        print(f"\nMISS: {question}\n  searched {query}\n  expected {' '.join(expected)}\n  got      {' '.join(found)}")


if __name__ == "__main__":
    main("--rewrite" in sys.argv[1:], "--glossary" in sys.argv[1:])
