"""Run a semantic-layer request (JSON) directly, similar to "mf query".

The request has the format of condition C. It is compiled and executed with the
functions of the harness, so the result is the one the experiment would see.

Usage (from the repository root):
    uv run python scripts/mf_json.py request.json
    uv run python scripts/mf_json.py --qid M04
    uv run python scripts/mf_json.py request.json --explain
    uv run python scripts/mf_json.py request.json --db perturbed
"""

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from harness.db import QueryError, run_query  # noqa: E402
from harness.metricflow import CompileError, compile_request  # noqa: E402

DATABASES = {
    "main": ROOT / "data/tpcds.duckdb",
    "perturbed": ROOT / "data/perturbed/tpcds.duckdb",
}
FIELDS = {"metrics", "group_by", "where", "order_by", "limit", "start_time", "end_time"}


def load_request(args):
    """Return the request as a dict, from a file, standard input ("-"), or questions.csv."""
    if args.qid:
        with open(
            ROOT / "questions/questions.csv", encoding="utf-8-sig", newline=""
        ) as file:
            requests = {row["qid"]: row["sl_request"] for row in csv.DictReader(file)}
        if not requests.get(args.qid):
            sys.exit(f"{args.qid}: unknown question or no sl_request")
        text = requests[args.qid]
    elif args.file == "-":
        text = sys.stdin.buffer.read().decode("utf-8-sig")
    else:
        text = Path(args.file).read_text(encoding="utf-8-sig")
    try:
        request = json.loads(text)
    except json.JSONDecodeError as exc:
        sys.exit(f"Invalid JSON: {exc}")
    if not isinstance(request, dict):
        sys.exit("The request must be a JSON object: {...}")
    return request


def main():
    parser = argparse.ArgumentParser(description="Run a semantic-layer request (JSON).")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("file", nargs="?", help='JSON file, or "-" for standard input')
    source.add_argument("--qid", help="use the sl_request of this question")
    parser.add_argument("--db", choices=DATABASES, default="main")
    parser.add_argument(
        "--explain", action="store_true", help="print the SQL, do not run it"
    )
    args = parser.parse_args()

    request = load_request(args)
    unknown = sorted(set(request) - FIELDS)
    if unknown:
        print(f"Warning: ignored fields: {', '.join(unknown)}", file=sys.stderr)
    try:
        sql = compile_request(request, ROOT / "dbt_project", DATABASES["main"])
        if args.explain:
            print(sql)
            return
        columns, rows = run_query(DATABASES[args.db], sql)
    except (CompileError, QueryError) as exc:
        sys.exit(f"{type(exc).__name__}: {exc}")

    table = [columns] + [
        ["" if value is None else str(value) for value in row] for row in rows
    ]
    widths = [max(len(line[i]) for line in table) for i in range(len(columns))]
    table.insert(1, ["-" * width for width in widths])
    for line in table:
        print(
            "  ".join(cell.ljust(width) for cell, width in zip(line, widths)).rstrip()
        )
    print(f"({len(rows)} row(s), {args.db} database)")


if __name__ == "__main__":
    main()
