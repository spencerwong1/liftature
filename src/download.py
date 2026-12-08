"""Download the full-text XML of every paper marked keep=y into data/raw/."""

import csv
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
RAW = DATA / "raw"
URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/{}/fullTextXML"


def fetch(pmcid: str) -> bytes:
    for attempt in range(4):
        try:
            with urllib.request.urlopen(URL.format(pmcid), timeout=120) as response:
                content = response.read()
            ET.fromstring(content)  # fails if the XML is broken or cut off
            return content
        except (OSError, ET.ParseError):
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))  # wait longer after each failure


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    with (DATA / "papers.csv").open(newline="", encoding="utf-8-sig") as f:
        ids = [row["id"] for row in csv.DictReader(f) if row["keep"].strip().lower() == "y"]

    failed = []
    for pmcid in ids:
        path = RAW / f"{pmcid}.xml"
        if path.exists():
            print(pmcid, "already downloaded")
            continue
        try:
            path.write_bytes(fetch(pmcid))
            print(pmcid, "downloaded")
        except (OSError, ET.ParseError) as error:
            failed.append(pmcid)
            print(pmcid, "FAILED:", error)

    print(f"{len(ids) - len(failed)} of {len(ids)} papers in {RAW}")
    if failed:
        print("Run again to retry:", " ".join(failed))


if __name__ == "__main__":
    main()
