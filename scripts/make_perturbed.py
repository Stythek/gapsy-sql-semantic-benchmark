"""Create the perturbed copy of the database (second evaluation instance).

Usage: uv run python scripts/make_perturbed.py data/tpcds.duckdb data/perturbed/tpcds.duckdb

The copy keeps tables, columns and dbt views, but changes values in a
deterministic way (hash based, so the copy is reproducible). A query that is
only correct by coincidence on the main instance will usually fail here.
Keep the file name identical (tpcds.duckdb): DuckDB derives the catalog name
from it, and the semantic-layer SQL refers to the catalog "tpcds".
Run it again after every dbt build, because it copies the views.
"""

import shutil
import sys
from pathlib import Path

import duckdb

source, target = Path(sys.argv[1]), Path(sys.argv[2])
if source.name != target.name:
    raise SystemExit("use the same file name for both instances")
# the copy must contain the dbt views, otherwise semantic-layer SQL fails on it
with duckdb.connect(str(source), read_only=True) as check_connection:
    view_count = check_connection.execute(
        "select count(*) from duckdb_views() where schema_name = 'sl'"
    ).fetchone()[0]
if view_count == 0:
    raise SystemExit(
        f"{source} has no dbt views (schema sl). Run 'cd dbt_project && uv run dbt build' "
        "first (it must end with ERROR=0), then run this script again."
    )
target.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(source, target)
connection = duckdb.connect(str(target))
# A reproducible pseudo-random number between 0 and 1 per sales line: the hash of the
# line's key and a salt. A different salt gives an independent number for each change.
random_share = "(hash(ss_ticket_number, ss_item_sk, {salt}) % 1000) / 1000.0"
# change amounts by a factor of 0.5 to 1.5 and quantities by -2 to +2 (at least 1)
connection.execute(f"""
update store_sales set
  ss_net_paid   = round(ss_net_paid   * (0.5 + {random_share.format(salt=1)}), 2),
  ss_net_profit = round(ss_net_profit * (0.5 + {random_share.format(salt=2)}), 2),
  ss_quantity   = greatest(1, ss_quantity + cast({random_share.format(salt=3)} * 4 as integer) - 2)
""")
# delete about 10 % of the sales lines
connection.execute(
    f"delete from store_sales where {random_share.format(salt=4)} < 0.10"
)
# move about 20 % of the sales to another store, and relabel some item categories
connection.execute(f"""
update store_sales
    set ss_store_sk = (
        select s_store_sk
            from store
            order by hash(s_store_sk, ss_ticket_number)
            limit 1)
    where {random_share.format(salt=5)} < 0.20
""")
connection.execute("""
update item set i_category = (select i_category from item i2 group by 1 order by hash(i_category, item.i_item_sk) limit 1)
where hash(i_item_sk, 6) % 10 < 2
""")
sales_rows = connection.execute("select count(*) from store_sales").fetchone()[0]
print("perturbed copy written:", target, sales_rows, "sales rows")
connection.close()
