"""Agentic search: Claude reads what the first search found and decides whether to search again.

The code fixes the limits; Claude chooses whether to search, what for and when to stop.
Each question costs one or two Claude calls here, before the summary.
"""

import logging
from itertools import zip_longest
from typing import NamedTuple

import anthropic

import rag
from glossary import expand
from tracing import observe

MODEL = "claude-haiku-5-5"
MAX_CHECKS = 2  # Claude calls per question
MAX_SEARCHES = 2  # extra searches per question
MAX_PAPERS = 5  # what the summary is given, the same as without the agent

RULES = """You check the results of a search of research papers about lifting, diet and recovery, \
before a summary is written from them. You see each paper's number, title, year and abstract.

First list the parts of the question, one line each. Most questions have only one part. After each \
part write the number of a paper that covers it, or MISSING.

A paper covers a part only if its title or abstract is about that thing. A paper on a neighbouring \
topic, or one that only shares general words such as training, strength or muscle, does not. A paper \
about that thing does cover it, even if it gives no exact figure or its answer is uncertain: don't \
search for a better, newer or more specific paper.

Then call search_papers once for each MISSING part, using the terms research papers use. Search only \
for what the question asks about. If nothing is MISSING, call no tool.

Don't search for questions about pain from an injury, a health condition, steroids, SARMs or other \
drugs, or extreme dieting; those are not answered from papers. Ordinary muscle soreness after \
training, creatine, caffeine and protein can be searched.

Never answer the question yourself."""

SEARCH_TOOL = {
    "name": "search_papers",
    "description": "Search the research papers again. Returns the title, year and abstract of the "
    "best matches. Call it when part of the question is not covered by the papers you have seen.",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "A short search about one topic, such as 'creatine dose and strength'",
            }
        },
        "required": ["query"],
        "additionalProperties": False,
    },
}


class Research(NamedTuple):
    papers: list[dict]
    queries: list[str]  # the extra searches Claude asked for
    failed: bool  # True if the check broke and the search carried on without it


def listing(papers: list[dict], first: int = 1) -> str:
    return "\n\n".join(
        f'<paper number="{n}" title="{p["title"]}" year="{p["year"]}">\n{p["abstract"]}\n</paper>'
        for n, p in enumerate(papers, first)
    ) or "No papers found."


def merge(searches: list[list[dict]], limit: int = MAX_PAPERS) -> list[dict]:
    """The best paper from each search, then the second best, and so on, without repeats."""
    papers = {}
    for row in zip_longest(*searches):
        for paper in row:
            if paper and paper["id"] not in papers and len(papers) < limit:
                papers[paper["id"]] = paper
    return list(papers.values())


def check(question: str, searches: list, queries: list, report) -> None:
    """Claude's loop. Adds each extra search it asks for to `searches` and `queries`."""
    client = anthropic.Anthropic(timeout=30, max_retries=1)  # a slow check must not stall an answer
    messages = [
        {
            "role": "user",
            "content": f"{listing(searches[0])}\n\nQuestion: {question}",
        }
    ]
    shown = len(searches[0])  # later results are numbered on from here
    for _ in range(MAX_CHECKS):
        with observe("check", as_type="generation", model=MODEL, input=question) as step:
            response = client.messages.create(
                model=MODEL,
                max_tokens=2000,
                output_config={"effort": "low"},
                system=RULES,
                tools=[SEARCH_TOOL],
                messages=messages,
            )
            used = response.usage
            calls = [b for b in response.content if b.type == "tool_use"]
            notes = " ".join(b.text for b in response.content if b.type == "text")
            step.update(
                output={"coverage": notes, "searches": [b.input for b in calls]},
                usage_details={"input": used.input_tokens, "output": used.output_tokens},
                # US$ per million tokens for Haiku 5.5
                cost_details={"input": used.input_tokens * 0.1e-6, "output": used.output_tokens * 0.5e-6},
            )
        if response.stop_reason != "tool_use":
            return
        results = []
        for call in calls:
            query = str(call.input.get("query", "")).strip()[:300]
            if not query or len(queries) >= MAX_SEARCHES:
                results.append(
                    {"type": "tool_result", "tool_use_id": call.id, "content": "No more searches.", "is_error": True}
                )
                continue
            report(f"Searching again for: {query}")
            found = rag.find_papers(expand(query))  # quiet: its steps would repeat the first search's
            queries.append(query)
            searches.append(found)
            results.append({"type": "tool_result", "tool_use_id": call.id, "content": listing(found, shown + 1)})
            shown += len(found)
        if len(queries) >= MAX_SEARCHES:
            return  # nothing left to decide, so don't pay for another call
        # the reply goes back unchanged, thinking blocks included
        messages += [{"role": "assistant", "content": response.content}, {"role": "user", "content": results}]


def research(question: str, report=lambda step, line=True: None) -> Research:
    """The papers to summarise. The reader's details are not part of this step."""
    with observe("research", as_type="agent", input=question) as trace:
        report("Appending research terms to your query")
        searches, queries, failed = [rag.find_papers(expand(question), report=report)], [], False
        report("Checking the papers cover your question")
        try:
            check(question, searches, queries, report)
        except Exception:  # the first search still stands, so the question can be answered
            logging.exception("agent check failed")
            failed = True
        papers = merge(searches)
        trace.update(output={"searches": queries, "papers": [p["id"] for p in papers], "failed": failed})
    return Research(papers, queries, failed)
