"""Generate the TPC-DS database with the DuckDB tpcds extension.

Usage: uv run python scripts/generate_data.py data/tpcds.duckdb --sf 1

Only the six tables of the store sales process are kept, so that the
experiment's scope is the same for all conditions. The extension is
downloaded by DuckDB on first use (internet access required once).
Afterwards run dbt build (adds the views in schema sl) and make_perturbed.py.
"""

import argparse
from pathlib import Path

import duckdb

# tables of the store sales process; all other TPC-DS tables are dropped
KEEP = ["store_sales", "date_dim", "item", "customer", "store", "promotion"]

parser = argparse.ArgumentParser()
parser.add_argument("db")
parser.add_argument(
    "--sf",
    type=float,
    default=1,
    help="TPC-DS scale factor (1 = about 1 GB of raw data)",
)
args = parser.parse_args()

db_path = Path(args.db)
# never overwrite: an existing file may contain the dbt views and a finished setup
if db_path.exists():
    raise SystemExit(f"{db_path} exists; delete it first")
db_path.parent.mkdir(parents=True, exist_ok=True)
connection = duckdb.connect(str(db_path))
connection.execute("INSTALL tpcds; LOAD tpcds;")
connection.execute(
    f"CALL dsdgen(sf={args.sf})"
)  # generates all 24 TPC-DS tables in schema main
for (table,) in connection.execute(
    "select table_name from duckdb_tables() where schema_name = 'main'"
).fetchall():
    if table not in KEEP:
        connection.execute(f"DROP TABLE {table}")
for table in KEEP:
    print(table, connection.execute(f"select count(*) from {table}").fetchone()[0])
connection.close()
