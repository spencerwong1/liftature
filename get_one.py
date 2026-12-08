import urllib.request
import xml.etree.ElementTree as ET

PMCID = "PMC10801605"
url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{PMCID}/fullTextXML"
with urllib.request.urlopen(url, timeout=120) as r:
    root = ET.fromstring(r.read())

paragraphs = ["".join(p.itertext()) for p in root.find("body").iter("p")]
with open(f"docs/{PMCID}.txt", "w", encoding="utf-8") as f:
    f.write("\n\n".join(paragraphs))
print(len(paragraphs), "paragraphs saved")
