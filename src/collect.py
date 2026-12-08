"""Search Europe PMC topic by topic and save candidate papers to data/papers.csv."""

import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
CSV = Path(__file__).resolve().parent.parent / "data" / "papers.csv"
FIELDS = ["keep", "topic", "id", "year", "study_type", "title", "authors", "license", "url"]

TRAINING = '(TITLE:"resistance training" OR TITLE:"strength training")'
TOPICS = {
    "volume": f"{TRAINING} AND TITLE:volume",
    "load and reps": f"{TRAINING} AND (TITLE:load OR TITLE:repetition)",
    "failure and RIR": f'{TRAINING} AND (TITLE:"to failure" OR TITLE:"proximity to failure" OR TITLE:"repetitions in reserve")',
    "technique": '(TITLE:"range of motion" OR TITLE:tempo) AND TITLE:hypertrophy',
    "rest between sets": '(TITLE:"rest interval" OR TITLE:"inter-set rest")',
    "frequency and splits": f"{TRAINING} AND TITLE:frequency",
    "progression": f'{TRAINING} AND (TITLE:progression OR TITLE:"progressive overload" OR TITLE:periodization)',
    "protein": f"{TRAINING} AND TITLE:protein",
    "diet and energy": f'{TRAINING} AND (TITLE:"energy deficit" OR TITLE:"energy surplus" OR TITLE:"caloric restriction" OR TITLE:diet)',
    "carbs and pre-workout": '(TITLE:carbohydrate OR TITLE:"pre-exercise") AND TITLE:"resistance"',
    "creatine": f"{TRAINING} AND TITLE:creatine",
    "caffeine": 'TITLE:caffeine AND (TITLE:"resistance" OR TITLE:strength)',
    "sleep and recovery": 'TITLE:sleep AND (TITLE:muscle OR TITLE:strength)',
    "cardio": 'TITLE:"concurrent training" AND (TITLE:hypertrophy OR TITLE:strength)',
}
FILTERS = 'OPEN_ACCESS:y AND LICENSE:"cc by" AND IN_EPMC:y AND (PUB_TYPE:"review" OR PUB_TYPE:"systematic review" OR PUB_TYPE:"meta-analysis")'


def search(query: str, size: int = 10) -> list[dict]:
    params = urllib.parse.urlencode(
        {"query": query, "format": "json", "pageSize": size, "resultType": "core"}
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(f"{URL}?{params}", timeout=120) as response:
                return json.load(response)["resultList"]["result"]
        except (OSError, ValueError, KeyError):
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


def study_type(paper: dict) -> str:
    types = " ".join(paper.get("pubTypeList", {}).get("pubType", [])).lower()
    for name in ("meta-analysis", "systematic review", "review"):
        if name in types:
            return name
    return "other"


def main() -> None:
    # keep your yes/no marks when the script is run again
    rows = {}
    if CSV.exists():
        with CSV.open(newline="", encoding="utf-8") as f:
            rows = {row["id"]: row for row in csv.DictReader(f)}

    for topic, query in TOPICS.items():
        results = search(f"{query} AND {FILTERS}")
        print(f"{topic}: {len(results)}")
        for paper in results:
            pmcid = paper.get("pmcid")
            if pmcid and pmcid not in rows:
                rows[pmcid] = {
                    "keep": "",
                    "topic": topic,
                    "id": pmcid,
                    "year": paper.get("pubYear"),
                    "study_type": study_type(paper),
                    "title": paper.get("title"),
                    "authors": paper.get("authorString"),
                    "license": paper.get("license"),
                    "url": f"https://europepmc.org/article/PMC/{pmcid}",
                }

    CSV.parent.mkdir(exist_ok=True)
    with CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        writer.writerows(rows.values())
    print(f"{len(rows)} papers in {CSV}")


if __name__ == "__main__":
    main()
