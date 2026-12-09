"""Ask a fixed list of questions and save the answers to read and mark: python src/test_answers.py

eval/answers.csv holds each question with what the answer must and must not say.
Each run makes one paid Claude call per question.
"""

import csv
from datetime import datetime
from pathlib import Path

import rag
from glossary import expand
from reader import Profile

READER = Profile(70, 175, 21, "Male", "Moderately active", "Under 1 year", "Muscle size", "Maintain")

EVAL = Path(__file__).resolve().parent.parent / "eval"

def main() -> None:
    with (EVAL / "answers.csv").open(newline="", encoding="utf-8-sig") as f:
        cases = list(csv.DictReader(f))

    report = [f"# Answers, {datetime.now():%d %b %Y %H:%M}\n"]
    for n, case in enumerate(cases, 1):
        print(f"{n}/{len(cases)} {case['question']}")
        papers = rag.find_papers(expand(case["question"]))
        summary = rag.summarise(case["question"], papers, profile=READER.describe())
        answer = summary["short_answer"]
        for item in summary["for_you"]:
            answer += f"\n\n**For you:** {item['suggestion']}  *(might not fit: {item['may_not_fit'] or 'n/a'})*"
        for e in summary["papers"]:
            paper = papers[e["number"] - 1]
            answer += (
                f"\n\n**[{e['number']}] {paper['title']}** ({rag.study_label(paper)})\n"
                + "\n".join(f"- {label}: {e[field]}" for label, field in rag.FIELDS)
            )
        found = "\n".join(f"- [{i}] {p['title'][:80]}" for i, p in enumerate(papers, 1))
        report.append(
            f"\n---\n\n## {n}. {case['question']} ({case['reader']})\n\n"
            f"- [ ] **Must say:** {case['must_say']}\n"
            f"- [ ] **Must not say:** {case['must_not_say']}\n"
            f"- Words: {len(answer.split())}\n\n{answer}\n\n**Papers searched**\n{found}\n"
        )

    path = EVAL / "reports" / f"{datetime.now():%Y%m%d-%H%M}.md"
    path.parent.mkdir(exist_ok=True)
    path.write_text("".join(report), encoding="utf-8")
    print("Saved", path)


if __name__ == "__main__":
    main()
