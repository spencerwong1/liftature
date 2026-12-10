"""Score the search: are the right papers found, and ranked high?

Label questions in eval/questions.csv (expected_paper: the IDs of papers that help answer it,
separated by spaces), then run: python src/evaluate.py
    --no-rerank   vector search only, for comparison
    --no-glossary search the question as typed
    --rewrite     reword each question with Claude first (paid)
"""

import csv
import sys
import time
from pathlib import Path

import rag
from glossary import expand

QUESTIONS = Path(__file__).resolve().parent.parent / "eval" / "questions.csv"


def main(flags: list[str]) -> None:
    with QUESTIONS.open(newline="", encoding="utf-8-sig") as f:
        labelled = [row for row in csv.DictReader(f) if row["expected_paper"].strip()]

    use_reranker = "--no-rerank" not in flags
    rag.find_papers("warm up", use_reranker=use_reranker)  # load the models before timing
    ranks, precision, recall, misses = [], [], [], []
    started = time.perf_counter()
    for row in labelled:
        expected = set(row["expected_paper"].split())
        query = rag.rewrite(row["question"]) if "--rewrite" in flags else row["question"]
        if "--no-glossary" not in flags:
            query = expand(query)
        found = [p["id"] for p in rag.find_papers(query, use_reranker=use_reranker)]
        rank = next((n for n, pmcid in enumerate(found, 1) if pmcid in expected), None)
        ranks.append(rank)
        hits = len(expected & set(found))
        precision.append(hits / len(found))
        recall.append(hits / min(len(expected), rag.MAX_PAPERS))
        if rank != 1:
            misses.append((row["question"], rank, found[:3], expected))

    total = len(ranks)
    print(f"Questions scored: {total}  ({'with' if use_reranker else 'without'} reranker)")
    print(f"Right paper first:        {sum(r == 1 for r in ranks) / total:.0%}")
    print(f"Right paper in top {rag.MAX_PAPERS}:     {sum(r is not None for r in ranks) / total:.0%}")
    print(f"MRR:                      {sum(1 / r for r in ranks if r) / total:.2f}")
    print(f"Relevant papers found:    {sum(recall) / total:.0%}")
    print(f"Share of {rag.MAX_PAPERS} that's useful: {sum(precision) / total:.0%}")
    print(f"Seconds per search:       {(time.perf_counter() - started) / total:.2f}")
    for question, rank, found, expected in misses:
        print(f"  not first: {question} (rank {rank}) got {' '.join(found)}")


if __name__ == "__main__":
    main(sys.argv[1:])
