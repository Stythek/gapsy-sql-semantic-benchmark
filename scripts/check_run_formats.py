"""Count answers whose format can distort the comparison (pilot and main runs).

Usage: uv run python scripts/check_run_formats.py

Reads results/runs_<model>.jsonl and prints one line per model and condition:
- answered: successful runs with SQL (conditions A, B and the fallback of D)
  or with a semantic-layer request (condition C and the first step of D);
- rounded: SQL that calls round() although the prompt asks for unrounded
  numbers. Such an answer can be scored as wrong only because of its format. If
  there are many in the pilot, change the comparison rule before the freeze;
- cut_start: requests that start before 2000-01-01, or that have an end but no
  start. MetricFlow 0.214 silently moves such a start to 2000-01-01, so the
  result can differ from what the model asked for. Report the number in the
  thesis.

The script only reads; it does not change any outcome. SQL compiled by
MetricFlow is not checked for round().
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

# make the harness package importable when the script is run directly
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from harness.run_experiment import load_config  # noqa: E402

METRICFLOW_START = (
    "2000-01-01"  # earliest start date MetricFlow 0.214 accepts (ALL_TIME_BEGIN)
)
ROUND_CALL = re.compile(r"\bround\s*\(", re.IGNORECASE)


def start_is_cut(request):
    """True if MetricFlow would move the start of this request to METRICFLOW_START without a message."""
    if not isinstance(request, dict):
        return False
    start, end = request.get("start_time"), request.get("end_time")
    return bool(str(start) < METRICFLOW_START if start else end)


def last_successful_runs(path):
    """Read one run file; the last successful record per run_id counts, as in evaluate.py."""
    runs = {}
    with path.open(encoding="utf-8") as file:
        for line in file:
            record = json.loads(line)
            if not record.get("api_error"):
                runs[record["run_id"]] = record
    return runs.values()


def main():
    """Command-line entry point: count rounded SQL and early start dates per model and condition."""
    runs_pattern = load_config()["paths"]["runs"].replace("{model}", "*")
    counts = Counter()
    for path in sorted(ROOT.glob(runs_pattern)):
        for record in last_successful_runs(path):
            group = (record["model_alias"], record["condition"])
            # after a fallback, D keeps the request of its first step under "first_attempt"
            request = record.get("request") or (record.get("first_attempt") or {}).get(
                "request"
            )
            model_wrote_sql = (
                record["condition"] in ("A", "B")
                or record.get("route") == "fallback_sql"
            )
            if request or record.get("sql"):
                counts[group, "answered"] += 1
            if model_wrote_sql and ROUND_CALL.search(record.get("sql") or ""):
                counts[group, "rounded"] += 1
            if start_is_cut(request):
                counts[group, "cut_start"] += 1
    if not counts:
        sys.exit("no run files found in results/")
    print(
        f"{'model':<8} {'condition':<10} {'answered':>8} {'rounded':>8} {'cut_start':>10}"
    )
    for group in sorted({group for group, _ in counts}):
        print(
            f"{group[0]:<8} {group[1]:<10} {counts[group, 'answered']:>8} {counts[group, 'rounded']:>8} "
            f"{counts[group, 'cut_start']:>10}"
        )


if __name__ == "__main__":
    main()
