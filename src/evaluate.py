"""Score the search: are the right papers found, and ranked high?

Label questions in eval/questions.csv (expected_paper: the IDs of papers that help answer it,
separated by spaces), then run: python src/evaluate.py
    --no-rerank   vector search only, for comparison
    --no-glossary search the question as typed
    --rewrite     reword each question with Claude first (paid)
    --agent       let Claude check the results and search again (paid, up to 2 calls a question)
    --hard        score eval/questions_hard.csv instead
    --holdout     score eval/questions_holdout.csv instead

In expected_paper, "|" separates the parts of a two-part question: each part needs its own paper.
"""

import csv
import sys
import time
from pathlib import Path

import agent
import rag
from glossary import expand

EVAL = Path(__file__).resolve().parent.parent / "eval"


def main(flags: list[str]) -> None:
    name = "_hard" if "--hard" in flags else "_holdout" if "--holdout" in flags else ""
    with (EVAL / f"questions{name}.csv").open(newline="", encoding="utf-8-sig") as f:
        labelled = [row for row in csv.DictReader(f) if row["expected_paper"].strip()]

    use_reranker = "--no-rerank" not in flags
    rag.find_papers("warm up", use_reranker=use_reranker)  # load the models before timing
    ranks, precision, recall, covered, misses = [], [], [], [], []
    searched_again, failures = 0, 0
    started = time.perf_counter()
    for row in labelled:
        parts = [set(part.split()) for part in row["expected_paper"].split("|")]
        expected = set().union(*parts)
        if "--agent" in flags:  # searches exactly as the app does
            result = agent.research(row["question"])
            papers = result.papers
            failures += result.failed
            searched_again += bool(result.queries)
            if result.queries:
                print(f"  searched again: {row['question']} -> {' / '.join(result.queries)}")
        else:
            query = rag.rewrite(row["question"]) if "--rewrite" in flags else row["question"]
            if "--no-glossary" not in flags:
                query = expand(query)
            papers = rag.find_papers(query, use_reranker=use_reranker)
        found = [p["id"] for p in papers]
        covered.append(all(part & set(found) for part in parts))
        rank = next((n for n, pmcid in enumerate(found, 1) if pmcid in expected), None)
        ranks.append(rank)
        hits = len(expected & set(found))
        precision.append(hits / len(found))
        recall.append(hits / min(len(expected), 5))
        if rank != 1:
            misses.append((row["question"], rank, found[:3], expected))

    total = len(ranks)
    print(f"Questions scored: {total}  ({'with' if use_reranker else 'without'} reranker)")
    print(f"Right paper first:        {sum(r == 1 for r in ranks) / total:.0%}")
    print(f"Right paper in top 5:     {sum(r is not None for r in ranks) / total:.0%}")
    print(f"MRR:                      {sum(1 / r for r in ranks if r) / total:.2f}")
    print(f"Relevant papers found:    {sum(recall) / total:.0%}")
    print(f"Share of 5 that's useful: {sum(precision) / total:.0%}")
    print(f"Every part covered:       {sum(covered) / total:.0%}")
    if "--agent" in flags:
        print(f"Searched again:           {searched_again} of {total}")
        print(f"Agent check failed:       {failures} of {total}")
    print(f"Seconds per search:       {(time.perf_counter() - started) / total:.2f}")
    for question, rank, found, expected in misses:
        print(f"  not first: {question} (rank {rank}) got {' '.join(found)}")


if __name__ == "__main__":
    main(sys.argv[1:])
