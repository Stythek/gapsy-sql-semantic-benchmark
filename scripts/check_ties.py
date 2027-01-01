"""Last data checks for the question set before the freeze (read-only).

Usage:
  uv run python scripts/check_ties.py                       # questions/questions.csv
  uv run python scripts/check_ties.py path/to/other.csv     # another question file

check_questions.py compares the gold SQL with the reference request. It cannot
see the following points, because both sides return the same (arbitrary) rows:
1. Ties: for every gold SQL with a limit N, row N is compared with row N+1 on
   both databases. If both have the same ranking value, the top N is not unique
   and a correct answer can be scored as wrong.
2. Facts about the data that decide how a question may be worded: store names
   shared by several store records, promotions with an empty direct-mail flag,
   and the sales lines per year.
3. The rounding that harness/compare.py applies to small numbers.
"""

import csv
import re
import sys
from pathlib import Path

import duckdb

# make the harness package importable when the script is run directly
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from harness.compare import _norm  # noqa: E402
from harness.run_experiment import load_config  # noqa: E402

# the last "order by KEY [asc|desc] [nulls last] limit N" of a query
RANKING = re.compile(
    r"order by (?P<key>.+?)(?: asc| desc)?(?: nulls last)? limit (?P<limit>\d+)$",
    re.IGNORECASE,
)


def tie_at_limit(connection, gold_sql):
    """Check whether the last row of a top-N query ties with the first row left out.

    Args:
        connection (duckdb.DuckDBPyConnection): Open connection to one database.
        gold_sql (str): Gold SQL of one question.

    Returns:
        tuple[int, bool] | None: The limit N and whether row N and row N+1 have
        the same ranking value; None if the query has no limit.
    """
    sql = gold_sql.strip().rstrip(";").strip()
    match = RANKING.search(sql)
    if not match:
        return None
    key, limit = match["key"].strip(), int(match["limit"])
    if "(" in key:  # ranking by an expression: show its value as an extra column
        sql = sql.replace(
            " from store_sales", f", {key} as ranking_value from store_sales", 1
        )
        key = "ranking_value"
    # ask for one row more than the question does
    cursor = connection.execute(
        re.sub(r"limit \d+$", f"limit {limit + 1}", sql, flags=re.IGNORECASE)
    )
    columns = [column[0] for column in cursor.description]
    position = int(key) - 1 if key.isdigit() else columns.index(key)
    rows = cursor.fetchall()
    return limit, len(rows) > limit and rows[limit - 1][position] == rows[limit][
        position
    ]


def print_data_facts(connection):
    """Print the facts about the data that decide how a question may be worded."""
    stores, store_names = connection.execute(
        "select count(*), count(distinct s_store_name) from main.store"
    ).fetchone()
    empty_flags = connection.execute(
        "select count(*) from main.promotion where p_channel_dmail is null"
    ).fetchone()[0]
    years = connection.execute(
        "select d_year, count(*) from main.store_sales join main.date_dim on ss_sold_date_sk = d_date_sk "
        "group by 1 order by 1"
    ).fetchall()
    print(f"Stores: {stores} records, {store_names} different names")
    print(f"Promotions with an empty direct-mail flag: {empty_flags}")
    print(
        "Sales lines per year:", ", ".join(f"{year}: {lines}" for year, lines in years)
    )


def main():
    """Command-line entry point: ties on both databases, data facts, rounding rule."""
    paths = load_config()["paths"]
    questions_file = (
        Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / paths["questions"]
    )
    with open(questions_file, encoding="utf-8-sig", newline="") as file:
        questions = list(csv.DictReader(file))
    checked, tied = 0, 0
    for database in ("db_main", "db_perturbed"):
        connection = duckdb.connect(str(ROOT / paths[database]), read_only=True)
        for question in questions:
            result = tie_at_limit(connection, question["gold_sql"] or "")
            if result is None:
                continue
            limit, is_tie = result
            checked += 1
            if is_tie:
                tied += 1
                print(
                    f"TIE {question['qid']} on {database}: rows {limit} and {limit + 1} are equal"
                )
        if database == "db_main":
            print_data_facts(connection)
        connection.close()
    print(f"Top-N checks: {checked}, ties: {tied}")
    print(
        f"compare.py turns 0.005345 into {_norm(0.005345)} (0.01 would be too coarse for growth rates)"
    )
    sys.exit(1 if tied else 0)


if __name__ == "__main__":
    main()
