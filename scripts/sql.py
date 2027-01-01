"""Run an SQL query read-only on the main and the perturbed database.

Usage (from the repository root):
  uv run python scripts/sql.py "SELECT count(*) FROM store_sales"
  uv run python scripts/sql.py -f my_query.sql            # query from a file
  uv run python scripts/sql.py --db main "DESCRIBE sl.fct_store_sales"
  uv run python scripts/sql.py --rows 50 -f my_query.sql

Prints the result of each database and, with --db both (default), whether the
two results differ. A gold query whose result does not change on the perturbed
database is reported by check_questions.py, so this is a quick way to test a
query before entering it in questions/questions.csv.

The connections are read-only, so the script can run while the harness runs.
It cannot run while dbt build, make_perturbed.py or generate_data.py write.
"""

import argparse
import os
from decimal import Decimal
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DATABASES = {
    "main": Path(os.environ.get("SLB_DB_PATH") or ROOT / "data/tpcds.duckdb"),
    "perturbed": ROOT / "data/perturbed/tpcds.duckdb",
}


def normalise(rows):
    """Round numbers and sort the rows, as the comparison of the harness roughly does.

    Args:
        rows (list[tuple]): Result rows.

    Returns:
        list[tuple]: The rows with floats and Decimals rounded (six decimals below
        10, otherwise two, as in harness/compare.py), sorted, so that two results
        can be compared independently of row order.
    """

    def cell(value):
        if not isinstance(value, (float, Decimal)):
            return value
        return round(float(value), 6 if abs(value) < 10 else 2)

    # repr as sort key: rows may mix types (None, numbers, text) that Python cannot compare directly
    return sorted((tuple(cell(value) for value in row) for row in rows), key=repr)


def main():
    """Command-line entry point: run the query on the selected databases and compare the results."""
    parser = argparse.ArgumentParser()
    parser.add_argument("sql", nargs="?", help="SQL statement (or use -f)")
    parser.add_argument("-f", "--file", help="file with one SQL statement")
    parser.add_argument("--db", choices=["main", "perturbed", "both"], default="both")
    parser.add_argument(
        "--rows", type=int, default=20, help="rows to print per database"
    )
    args = parser.parse_args()
    sql = Path(args.file).read_text(encoding="utf-8") if args.file else args.sql
    if not sql:
        parser.error("give an SQL statement or -f FILE")
    results = {}
    for name in ["main", "perturbed"] if args.db == "both" else [args.db]:
        connection = duckdb.connect(str(DATABASES[name]), read_only=True)
        try:
            # relation: DuckDB's query result object; None for statements without a result
            relation = connection.sql(sql)
            print(f"\n=== {name} ({DATABASES[name]}) ===")
            if relation is None:
                print("(statement returned no result)")
                continue
            rows = relation.fetchall()  # all rows, for the count and the comparison
            relation.show(max_rows=args.rows)  # formatted table of the first rows
            print(f"{len(rows)} row(s)")
            results[name] = rows
        except duckdb.Error as exc:
            print(f"\n=== {name} ===\nERROR: {str(exc).splitlines()[0]}")
        finally:
            connection.close()
    if len(results) == 2:
        same = normalise(results["main"]) == normalise(results["perturbed"])
        print(
            "\nResults are the SAME on both databases (the perturbation does not change this query)"
            if same
            else "\nResults differ between the databases (as expected for a gold query)"
        )


if __name__ == "__main__":
    main()
