"""Quality gate for the question set (run before freezing it).

Usage: uv run python scripts/check_questions.py

First checks that both databases exist and contain the dbt views (schema sl).
Checks per question:
- gold SQL runs on both instances and returns rows that are not all NULL
  (an aggregate over a filter that matches nothing returns one NULL row);
- the perturbation changes the gold result (otherwise the second instance
  cannot reveal coincidentally correct queries for this question);
- for questions inside the semantic layer: the reference request compiles
  and reproduces the gold result on both instances.

Uses the same functions and limits as the experiment (compile_request,
run_query, results_match; execution limits from the configuration).
Exit code 0 if all questions pass, 1 if some need attention, 2 if a database
is missing or has no dbt views.
"""

import json
import sys
from pathlib import Path

# make the harness package importable when the script is run directly
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness.compare import results_match  # noqa: E402
from harness.db import QueryError, run_query  # noqa: E402
from harness.metricflow import CompileError, compile_request  # noqa: E402
from harness.run_experiment import ROOT, load_config, load_questions  # noqa: E402

DATABASES = ("db_main", "db_perturbed")  # keys of the two instances in config paths

config = load_config()
paths = config["paths"]
execution = config["execution"]  # same time and row limits as in the evaluation

# Preflight: both databases must contain the dbt views (schema "sl"); otherwise every
# semantic-layer request fails with "schema sl does not exist".
missing = []
for database in DATABASES:
    db_path = ROOT / paths[database]
    if not db_path.exists():
        missing.append(f"{paths[database]} does not exist")
        continue
    try:
        view_count = run_query(
            db_path, "SELECT count(*) FROM duckdb_views() WHERE schema_name = 'sl'"
        )[1][0][0]
    except QueryError as exc:
        missing.append(f"{paths[database]} cannot be opened: {exc}")
        continue
    if view_count == 0:
        missing.append(f"{paths[database]} has no dbt views (schema sl)")
if missing:
    print("Database check failed:\n  - " + "\n  - ".join(missing))
    print(
        "Fix: close other programs that use the database files, then run\n"
        "  cd dbt_project && uv run dbt build && cd ..   (must end with ERROR=0)\n"
        "  uv run python scripts/make_perturbed.py data/tpcds.duckdb data/perturbed/tpcds.duckdb\n"
        "and run this check again (Technical Setup Guide, Section 9)."
    )
    sys.exit(2)

problem_count = 0
for question in load_questions(config):
    messages = []
    if question["answerable"] == "1":
        try:
            # gold rows on the main and on the perturbed instance
            gold = [
                run_query(
                    ROOT / paths[database],
                    question["gold_sql"],
                    execution["timeout_s"],
                    execution["max_rows"],
                )[1]
                for database in DATABASES
            ]
            if not gold[0] or all(value is None for row in gold[0] for value in row):
                messages.append("gold result is empty or only NULL")
            if results_match(gold[0], gold[1]):
                messages.append("perturbation does not change the gold result")
        except QueryError as exc:
            messages.append(f"gold SQL fails: {exc}")
            gold = None
        # the reference request must compile and reproduce the gold result on both instances
        if question["in_sl"] == "1" and gold:
            try:
                sql = compile_request(
                    json.loads(question["sl_request"]),
                    ROOT / paths["dbt_dir"],
                    ROOT / paths["db_main"],
                )
                for position, database in enumerate(DATABASES):
                    rows = run_query(
                        ROOT / paths[database],
                        sql,
                        execution["timeout_s"],
                        execution["max_rows"],
                    )[1]
                    if not results_match(
                        gold[position],
                        rows,
                        order_matters=question["order_matters"] == "1",
                    ):
                        messages.append(
                            f"semantic-layer request differs from gold on {database}"
                        )
            except (CompileError, QueryError, json.JSONDecodeError) as exc:
                messages.append(f"semantic-layer request fails: {exc}")
    status = "OK " if not messages else "FIX"
    problem_count += bool(messages)
    print(
        f"{status} {question['qid']} {question['complexity_class']:<16} "
        + "; ".join(messages)
    )
print(f"\n{problem_count} question(s) need attention")
sys.exit(1 if problem_count else 0)
