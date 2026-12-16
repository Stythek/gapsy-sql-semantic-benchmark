"""Helper Script:
Export an arXiv search to RIS (for Zotero) via the official arXiv API.

Usage (Python 3.9+, standard library only; run on your own computer):
    python arxiv_export.py S1            # runs string S1 from the search log
    python arxiv_export.py S2 S3         # several strings, one RIS file each

Output per string: arxiv_<ID>_<date>.ris and a line with the total hit count for
prisma-search-log.csv. The API returns Atom XML; this script converts it to RIS.
Rules from the arXiv API manual: at most 2000 results per call, wait 3 s between calls.
Wildcards (*) are expanded into explicit word forms because the API does not truncate reliably.
"""

import datetime
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

API = "https://export.arxiv.org/api/query"
NS = {
    "a": "http://www.w3.org/2005/Atom",
    "os": "http://a9.com/-/spec/opensearch/1.1/",
    "arxiv": "http://arxiv.org/schemas/atom",
}

C1 = [
    '"text-to-SQL"',
    "text2sql",
    "NL2SQL",
    '"natural language interface to database"',
    '"natural language interfaces to databases"',
    '"natural language query"',
    '"natural language queries"',
]
C2 = [
    '"large language model"',
    '"large language models"',
    "LLM",
    "LLMs",
    "GPT",
    '"foundation model"',
    '"foundation models"',
]
C3 = [
    '"semantic layer"',
    '"metrics layer"',
    '"metric layer"',
    '"semantic model"',
    '"semantic models"',
    '"business semantics"',
    '"business context"',
    "ontology",
    "ontologies",
    '"knowledge graph"',
    '"knowledge graphs"',
    "MetricFlow",
    "LookML",
]
C4 = [
    "hallucination",
    "hallucinations",
    "abstain",
    "abstention",
    "unanswerable",
    "ambiguity",
    "ambiguous",
    '"error analysis"',
    "reliability",
    "reliable",
]
C5a = ["benchmark", "benchmarks", "evaluation", "evaluating"]
C5b = [
    "enterprise",
    '"business intelligence"',
    "analytics",
    '"data warehouse"',
    '"data warehouses"',
]


def block(terms):  # term in title OR abstract
    return "(" + " OR ".join(f"ti:{t} OR abs:{t}" for t in terms) + ")"


CATS = "(cat:cs.DB OR cat:cs.CL OR cat:cs.AI)"


def dates(run):
    return f"submittedDate:[202301010000 TO {run:%Y%m%d}2359]"


def strings(run):
    base = f"{block(C1)} AND {block(C2)}"
    tail = f"{CATS} AND {dates(run)}"
    return {
        "S1": f"{base} AND {block(C3)} AND {tail}",
        "S2": f"{base} AND {block(C4)} AND {tail}",
        "S3": f"{base} AND {block(C5a)} AND {block(C5b)} AND {tail}",
    }


def call(query, start, n):
    data = urllib.parse.urlencode(
        {
            "search_query": query,
            "start": start,
            "max_results": n,
            "sortBy": "submittedDate",
            "sortOrder": "ascending",
        }
    ).encode()
    req = urllib.request.Request(
        API,
        data=data,
        headers={"User-Agent": "thesis-lit-search (mailto:you@example.org)"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return ET.fromstring(r.read())


def ris(entry):
    g = lambda p: (entry.findtext(p, default="", namespaces=NS) or "").strip()
    aid = g("a:id").rsplit("/abs/", 1)[-1]
    base = aid.split("v")[0] if "v" in aid else aid
    L = ["TY  - RPRT", "TI  - " + " ".join(g("a:title").split())]
    for a in entry.findall("a:author", NS):
        name = a.findtext("a:name", default="", namespaces=NS).strip()
        parts = name.rsplit(" ", 1)
        L.append("AU  - " + (f"{parts[1]}, {parts[0]}" if len(parts) == 2 else name))
    pub = g("a:published")
    L += [
        f"PY  - {pub[:4]}",
        f"DA  - {pub[:10].replace('-', '/')}",
        "PB  - arXiv",
        f"M1  - arXiv:{aid}",
        f"DO  - 10.48550/arXiv.{base}",
        f"UR  - https://arxiv.org/abs/{base}",
        "AB  - " + " ".join(g("a:summary").split()),
    ]
    for c in entry.findall("a:category", NS):
        L.append("KW  - " + c.get("term"))
    if g("arxiv:doi"):
        L.append("N1  - Published version DOI: " + g("arxiv:doi"))
    if g("arxiv:journal_ref"):
        L.append("N1  - Journal ref: " + g("arxiv:journal_ref"))
    L.append("ER  - ")
    return "\n".join(L) + "\n"


def export(sid, query, run):
    first = call(query, 0, 1)
    total = int(first.findtext("os:totalResults", namespaces=NS))
    out = f"arxiv_{sid}_{run:%Y-%m-%d}.ris"
    got = 0
    with open(out, "w", encoding="utf-8") as fh:
        for start in range(0, total, 1000):
            time.sleep(3)
            feed = call(query, start, 1000)
            entries = feed.findall("a:entry", NS)
            for e in entries:
                fh.write(ris(e) + "\n")
            got += len(entries)
    print(f"{sid}\t{run:%Y-%m-%d}\ttotalResults={total}\texported={got}\t{out}")
    if got < total:
        print(
            "  WARNING: fewer records than totalResults - rerun later (the API sometimes returns empty pages)."
        )


if __name__ == "__main__":
    run = datetime.date.today()
    S = strings(run)
    for sid in sys.argv[1:] or ["S1"]:
        print(f"{sid} query:\n  {S[sid]}\n")
        export(sid, S[sid], run)
