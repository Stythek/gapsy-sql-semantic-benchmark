"""Quality gate for the question set (run before freezing it).

Usage:
  uv run python scripts/check_questions.py                    # all questions, one line each
  uv run python scripts/check_questions.py Q03 Q07            # only these questions
  uv run python scripts/check_questions.py Q03 --show         # with details (SQL, results, diagnosis)
  uv run python scripts/check_questions.py --show-failed      # details only for questions that need attention
  uv run python scripts/check_questions.py Q03 --show --rows 30

First checks that both databases exist and contain the dbt views (schema sl).
Checks per question:
- gold SQL runs on both instances and returns rows that are not all NULL
  (an aggregate over a filter that matches nothing returns one NULL row);
- the perturbation changes the gold result (otherwise the second instance
  cannot reveal coincidentally correct queries for this question);
- for questions inside the semantic layer: the reference request compiles
  and reproduces the gold result on both instances.

With --show (or --show-failed) the script also prints, per question, the gold
SQL, the reference request, the SQL that MetricFlow compiles from it, the first
rows of both results on both instances, and a diagnosis of a difference (row
and column counts, empty labels, columns without an equal counterpart, rows
that only one side returns, values that differ only slightly).

Uses the same functions and limits as the experiment (compile_request,
run_query, results_match; execution limits from the configuration).
Exit code 0 if all questions pass, 1 if some need attention, 2 if a database
is missing or has no dbt views, 3 if a requested qid does not exist.
"""

import argparse
import decimal
import json
import sys
from collections import Counter
from pathlib import Path

# make the harness package importable when the script is run directly
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness.compare import _norm, results_match  # noqa: E402
from harness.db import QueryError, run_query  # noqa: E402
from harness.metricflow import CompileError, compile_request  # noqa: E402
from harness.run_experiment import ROOT, load_config, load_questions  # noqa: E402

DATABASES = ("db_main", "db_perturbed")  # keys of the two instances in config paths
CELL_WIDTH = 28  # longer cell values are cut in the printed tables
# The printed output is plain ASCII on purpose: Windows consoles and PowerShell redirection (">")
# re-encode other characters with the console code page, so an ellipsis would appear as "à".


def check_databases(paths):
    """Preflight: both databases must exist and contain the dbt views (schema "sl").

    Otherwise every semantic-layer request fails with "schema sl does not exist".

    Args:
        paths (dict): The paths section of the configuration.

    Returns:
        list[str]: One message per problem; empty if both databases are ready.
    """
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
    return missing


def format_cell(value):
    """Show one cell value readably: NULL as <NULL>, long values cut, floats with six decimals at most."""
    if value is None:
        return "<NULL>"
    if isinstance(value, float):
        text = f"{value:.6f}".rstrip("0").rstrip(".")
    else:
        text = str(value)
    return text if len(text) <= CELL_WIDTH else text[: CELL_WIDTH - 3] + "..."


def print_table(title, columns, rows, max_rows, sort_rows=False):
    """Print a result as a small text table with its row count.

    Args:
        title (str): Heading, for example "gold on db_main".
        columns (list[str]): Column names.
        rows (list[tuple]): Result rows.
        max_rows (int): Number of rows to print; the rest is counted.
        sort_rows (bool, optional): Sort the rows by their values, so that gold
            and request list equal rows in the same order (only when the order
            does not count). Defaults to False.
    """
    print(
        f"    {title}: {len(rows)} row(s), {len(columns)} column(s)"
        + (", sorted for display" if sort_rows else "")
    )
    if not columns:
        return
    if sort_rows:
        rows = sorted(
            rows,
            key=lambda row: tuple((value is None, str(_norm(value))) for value in row),
        )
    shown = [[format_cell(value) for value in row] for row in rows[:max_rows]]
    names = [short(name) for name in columns]
    widths = [
        max([len(name)] + [len(row[index]) for row in shown])
        for index, name in enumerate(names)
    ]
    print(
        "      " + " | ".join(name.ljust(width) for name, width in zip(names, widths))
    )
    print("      " + "-+-".join("-" * width for width in widths))
    for row in shown:
        print(
            "      " + " | ".join(cell.ljust(width) for cell, width in zip(row, widths))
        )
    if len(rows) > max_rows:
        print(f"      ... {len(rows) - max_rows} more row(s) (use --rows to show more)")


def short(text):
    """Cut a long column name (for example an unnamed expression) for printing."""
    text = str(text)
    return text if len(text) <= CELL_WIDTH else text[: CELL_WIDTH - 3] + "..."


def is_number(value):
    """True for int, float, and Decimal values, but not for booleans."""
    return isinstance(value, (int, float, decimal.Decimal)) and not isinstance(
        value, bool
    )


def normalised_column(rows, position):
    """Normalised values of one column, as the comparison sees them (rounded, see _norm)."""
    return [_norm(row[position]) for row in rows]


def diagnose(
    gold_columns, gold_rows, request_columns, request_rows, order_matters, max_rows
):
    """Explain why a reference-request result differs from the gold result.

    Mirrors the rules of harness.compare.results_match: same number of rows;
    every gold column must have a column with equal values (after the rounding
    of _norm) in the other result; extra columns are allowed; row order only
    counts if order_matters.

    Args:
        gold_columns (list[str]): Column names of the gold result.
        gold_rows (list[tuple]): Gold rows.
        request_columns (list[str]): Column names of the request result.
        request_rows (list[tuple]): Rows of the request result.
        order_matters (bool): Whether the question asks for an order.
        max_rows (int): Number of differing rows to print per side.

    Returns:
        list[str]: Lines of the diagnosis.
    """
    lines = []
    if len(gold_rows) != len(request_rows):
        lines.append(
            f"row counts differ: gold {len(gold_rows)}, request {len(request_rows)}"
        )
    if len(request_columns) < len(gold_columns):
        lines.append(
            f"the request returns fewer columns ({len(request_columns)}) than the gold ({len(gold_columns)})"
        )
    # empty labels: a group with NULL that only one side returns (empty-value convention, rule 8 in §3.5)
    for side, columns, rows, other_rows in (
        ("request", request_columns, request_rows, gold_rows),
        ("gold", gold_columns, gold_rows, request_rows),
    ):
        null_rows = sum(any(value is None for value in row) for row in rows)
        other_null_rows = sum(any(value is None for value in row) for row in other_rows)
        if null_rows > other_null_rows:
            lines.append(
                f"the {side} result has {null_rows} row(s) with an empty value, the other side "
                f"{other_null_rows}: a missing 'is not null' filter or an unneeded/missing join? (rule 8 and 9)"
            )
    # for each gold column, the request column that shares the most values (multiset, after normalisation)
    request_values = [
        Counter(normalised_column(request_rows, position))
        for position in range(len(request_columns))
    ]
    mapping = []
    for gold_position, name in enumerate(gold_columns):
        gold_values = Counter(normalised_column(gold_rows, gold_position))
        overlaps = [sum((gold_values & values).values()) for values in request_values]
        best = (
            max(range(len(overlaps)), key=lambda position: overlaps[position])
            if overlaps
            else None
        )
        if best is None or overlaps[best] == 0:
            mapping.append(None)
            lines.append(
                f"gold column {gold_position + 1} ('{short(name)}') shares no value with any request column"
            )
        else:
            mapping.append(best)
            if overlaps[best] < len(gold_rows):
                lines.append(
                    f"gold column {gold_position + 1} ('{short(name)}') and request column {best + 1} "
                    f"('{short(request_columns[best])}') share {overlaps[best]} of {len(gold_rows)} values"
                )
        # numbers that differ by the same factor in every row: percent instead of fraction, or another column
        gold_numbers = sorted(
            float(row[gold_position])
            for row in gold_rows
            if is_number(row[gold_position])
        )
        for position in range(len(request_columns)):
            numbers = sorted(
                float(row[position]) for row in request_rows if is_number(row[position])
            )
            if gold_numbers and len(numbers) == len(gold_numbers):
                factors = {
                    round(request / gold, 4)
                    for gold, request in zip(gold_numbers, numbers)
                    if gold
                }
                if len(factors) == 1 and factors != {1.0}:
                    lines.append(
                        f"  request column {position + 1} ('{short(request_columns[position])}') = gold column "
                        f"{gold_position + 1} x {factors.pop()} in every row (percent instead of fraction?)"
                    )
    # rows that only one side returns, compared on the gold columns and their best counterparts
    if None not in mapping and gold_rows and request_rows:
        gold_normalised = [tuple(_norm(value) for value in row) for row in gold_rows]
        request_normalised = [
            tuple(_norm(row[position]) for position in mapping) for row in request_rows
        ]
        only_gold = Counter(gold_normalised) - Counter(request_normalised)
        only_request = Counter(request_normalised) - Counter(gold_normalised)
        if (
            not only_gold
            and not only_request
            and order_matters
            and gold_normalised != request_normalised
        ):
            lines.append("same rows, different order (order_matters = 1)")
        for side, difference in (
            ("only in gold", only_gold),
            ("only in request", only_request),
        ):
            if difference:
                rows = list(difference.elements())
                lines.append(f"{side} ({len(rows)} row(s), compared after rounding):")
                lines += [
                    "  " + " | ".join(format_cell(value) for value in row)
                    for row in rows[:max_rows]
                ]
                if len(rows) > max_rows:
                    lines.append(f"  ... {len(rows) - max_rows} more")
    if not lines:
        lines.append(
            "no difference found by the diagnosis (check the column selection: extra columns beyond the limit?)"
        )
    return lines


def check_question(question, paths, execution, show, max_rows):
    """Run all checks for one question.

    Args:
        question (dict): One row of questions.csv.
        paths (dict): The paths section of the configuration.
        execution (dict): Time and row limits of the evaluation.
        show (bool): Collect the details (SQL, results, diagnosis) for printing.
        max_rows (int): Number of rows per printed table.

    Returns:
        tuple[list[str], list[str]]: The problem messages (empty if the question
        passes) and the detail lines (empty unless show).
    """
    messages, details = [], []
    if question["answerable"] != "1":
        return messages, details
    gold = None
    gold_results = {}
    if show:
        details.append("    gold SQL: " + " ".join(question["gold_sql"].split()))
    try:
        # gold rows on the main and on the perturbed instance
        for database in DATABASES:
            gold_results[database] = run_query(
                ROOT / paths[database],
                question["gold_sql"],
                execution["timeout_s"],
                execution["max_rows"],
            )
        gold = [gold_results[database][1] for database in DATABASES]
        if not gold[0] or all(value is None for row in gold[0] for value in row):
            messages.append("gold result is empty or only NULL")
        if results_match(gold[0], gold[1]):
            messages.append("perturbation does not change the gold result")
    except QueryError as exc:
        messages.append(f"gold SQL fails: {exc}")
        gold = None
    # the reference request must compile and reproduce the gold result on both instances
    if question["in_sl"] == "1" and gold:
        if show:
            details.append("    reference request: " + question["sl_request"])
        try:
            sql = compile_request(
                json.loads(question["sl_request"]),
                ROOT / paths["dbt_dir"],
                ROOT / paths["db_main"],
            )
            if show:
                details.append("    compiled by MetricFlow:")
                details += ["      " + line for line in sql.strip().splitlines()]
            for position, database in enumerate(DATABASES):
                request_columns, rows = run_query(
                    ROOT / paths[database],
                    sql,
                    execution["timeout_s"],
                    execution["max_rows"],
                )
                matches = results_match(
                    gold[position], rows, order_matters=question["order_matters"] == "1"
                )
                if not matches:
                    messages.append(
                        f"semantic-layer request differs from gold on {database}"
                    )
                if show:
                    details.append(
                        ("SAME" if matches else "DIFFERENT") + f" on {database}:"
                    )
                    details.append(("gold", database, *gold_results[database]))
                    details.append(("request", database, request_columns, rows))
                    if not matches:
                        details.append("    diagnosis:")
                        details += [
                            "      " + line
                            for line in diagnose(
                                gold_results[database][0],
                                gold[position],
                                request_columns,
                                rows,
                                question["order_matters"] == "1",
                                max_rows,
                            )
                        ]
        except (CompileError, QueryError, json.JSONDecodeError) as exc:
            messages.append(f"semantic-layer request fails: {exc}")
    elif show and gold:
        # outside the semantic layer: only the gold results
        for database in DATABASES:
            details.append(("gold", database, *gold_results[database]))
    return messages, details


def print_details(details, max_rows, sort_rows):
    """Print the collected detail lines; tuples are result tables."""
    for item in details:
        if isinstance(item, tuple):
            side, database, columns, rows = item
            print_table(f"{side} on {database}", columns, rows, max_rows, sort_rows)
        else:
            print(item if item.startswith("    ") else "  " + item)
    print()


def main():
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "qids", nargs="*", help="check only these questions (default: all)"
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="print SQL, reference request, compiled SQL, results, and a diagnosis",
    )
    parser.add_argument(
        "--show-failed",
        action="store_true",
        help="print the details only for questions that need attention",
    )
    parser.add_argument(
        "--rows", type=int, default=10, help="rows per printed table (default 10)"
    )
    args = parser.parse_args()

    config = load_config()
    paths = config["paths"]
    execution = config["execution"]  # same time and row limits as in the evaluation
    missing = check_databases(paths)
    if missing:
        print("Database check failed:\n  - " + "\n  - ".join(missing))
        print(
            "Fix: close other programs that use the database files, then run\n"
            "  cd dbt_project && uv run dbt build && cd ..   (must end with ERROR=0)\n"
            "  uv run python scripts/make_perturbed.py data/tpcds.duckdb data/perturbed/tpcds.duckdb\n"
            "and run this check again (Technical Setup Guide, Section 9)."
        )
        sys.exit(2)

    questions = load_questions(config)
    if args.qids:
        known = {question["qid"] for question in questions}
        unknown = [qid for qid in args.qids if qid not in known]
        if unknown:
            print(f"unknown qid(s): {', '.join(unknown)}")
            sys.exit(3)
        questions = [question for question in questions if question["qid"] in args.qids]

    problem_count = 0
    for question in questions:
        collect = args.show or args.show_failed
        messages, details = check_question(
            question, paths, execution, collect, args.rows
        )
        status = "OK " if not messages else "FIX"
        problem_count += bool(messages)
        print(
            f"{status} {question['qid']} {question['complexity_class']:<16} "
            + "; ".join(messages)
        )
        if details and (args.show or messages):
            print("  question: " + question["question"])
            print_details(
                details, args.rows, sort_rows=question["order_matters"] != "1"
            )
    print(f"\n{problem_count} question(s) need attention")
    sys.exit(1 if problem_count else 0)


if __name__ == "__main__":
    main()
