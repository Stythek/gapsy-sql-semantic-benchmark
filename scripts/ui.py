"""Open the DuckDB UI in the browser with both databases attached read-only.

Usage: uv run python scripts/ui.py
Stop with Enter (or Ctrl+C) in the terminal; the browser tab then stops working.

The DuckDB UI cannot run directly on a read-only database. This script therefore
starts it on a small separate file (data/ui_catalog.duckdb) and attaches the
experiment databases read-only:

    tpcds            data/tpcds.duckdb            (main instance; honours SLB_DB_PATH)
    tpcds_perturbed  data/perturbed/tpcds.duckdb  (if it exists)

Read-only access means the harness, the evaluation and check_questions.py can run
at the same time. Stop the UI before dbt build, make_perturbed.py or
generate_data.py, which write to the files.

The first start needs internet access: DuckDB installs the ui extension, and the
UI loads its web files from https://ui.duckdb.org. Queries and data stay local.
"""

import os
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
MAIN = Path(os.environ.get("SLB_DB_PATH") or ROOT / "data" / "tpcds.duckdb")
PERTURBED = ROOT / "data" / "perturbed" / "tpcds.duckdb"
CATALOG = (
    ROOT / "data" / "ui_catalog.duckdb"
)  # small writable file on which the UI runs


def sql_path(path: Path) -> str:
    """Return the path in a form that can be placed inside a SQL string literal.

    Args:
        path (Path): A file path.

    Returns:
        str: Absolute path with forward slashes (also on Windows) and single
        quotes doubled.
    """
    return path.resolve().as_posix().replace("'", "''")


if not MAIN.exists():
    raise SystemExit(f"{MAIN} not found; run scripts/generate_data.py first")

connection = duckdb.connect(str(CATALOG))
# attach as "tpcds", the catalog name that the semantic-layer SQL uses
connection.execute(f"ATTACH '{sql_path(MAIN)}' AS tpcds (READ_ONLY)")
attached = ["tpcds (main)"]
if PERTURBED.exists():
    connection.execute(f"ATTACH '{sql_path(PERTURBED)}' AS tpcds_perturbed (READ_ONLY)")
    attached.append("tpcds_perturbed")
connection.execute("USE tpcds")  # default database of the notebook cells

try:
    connection.execute("CALL start_ui()")  # installs the ui extension on first use
except duckdb.Error as exc:
    connection.close()
    raise SystemExit(
        f"Could not start the UI (internet access needed on first start): {exc}"
    )
print(
    "DuckDB UI started at http://localhost:4213 with:",
    ", ".join(attached),
    "(read-only)",
)
print("In a notebook cell, for example:  FROM main.store_sales LIMIT 10;")
try:
    input(
        "Press Enter to stop the UI ... "
    )  # the UI server runs as long as this process
except KeyboardInterrupt:
    pass
connection.execute("CALL stop_ui_server()")
connection.close()
