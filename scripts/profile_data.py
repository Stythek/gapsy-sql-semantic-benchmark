"""Profile the TPC-DS data before writing questions.

Usage: uv run python scripts/profile_data.py data/tpcds.duckdb > results/profiling.txt

Prints the date range of the sales, the sales per year, and for every
candidate dimension the number of distinct values, the share of NULLs and the
most frequent values. Use it to decide which dimensions give useful groupings
(about 2 to 50 groups), which years to ask about, and which exact spellings
(for example upper-case country names) the questions and filters must use.
"""

import sys

import duckdb

# candidate dimensions for questions: (table, column)
DIMENSIONS = [
    ("item", "i_category"),
    ("item", "i_class"),
    ("item", "i_brand"),
    ("item", "i_manufact"),
    ("item", "i_color"),
    ("item", "i_size"),
    ("store", "s_store_name"),
    ("store", "s_city"),
    ("store", "s_county"),
    ("store", "s_state"),
    ("customer", "c_birth_country"),
    ("customer", "c_preferred_cust_flag"),
    ("customer", "c_birth_year"),
    ("promotion", "p_channel_tv"),
    ("promotion", "p_channel_email"),
    ("date_dim", "d_day_name"),
    ("date_dim", "d_holiday"),
    ("date_dim", "d_weekend"),
]
# join keys: dimension table -> (foreign key in store_sales, primary key in the dimension table)
JOIN_KEYS = {
    "item": ("ss_item_sk", "i_item_sk"),
    "store": ("ss_store_sk", "s_store_sk"),
    "customer": ("ss_customer_sk", "c_customer_sk"),
    "promotion": ("ss_promo_sk", "p_promo_sk"),
    "date_dim": ("ss_sold_date_sk", "d_date_sk"),
}

connection = duckdb.connect(sys.argv[1], read_only=True)
# columns that exist in this database (the synthetic test data lack some)
existing_columns = {
    (table, column)
    for table, column in connection.execute(
        "select table_name, column_name from duckdb_columns() where schema_name = 'main'"
    ).fetchall()
}

first_date, last_date = connection.execute(
    "select min(d_date), max(d_date) from store_sales join date_dim on ss_sold_date_sk = d_date_sk"
).fetchone()
print(f"Sales date range: {first_date:%Y-%m-%d} to {last_date:%Y-%m-%d}")
print("\nSales lines and revenue per year:")
print(f"   {'year':>4}  {'sales lines':>12}  {'revenue':>16}")
for year, sales_lines, revenue in connection.execute(
    """select d_year, count(*), round(sum(ss_net_paid), 0)
            from store_sales
            join date_dim
                on ss_sold_date_sk = d_date_sk
        group by d_year
        order by d_year"""
).fetchall():
    # thousands separators; revenue is a Decimal and is printed as a whole number
    print(f"   {year:>4}  {sales_lines:>12,}  {revenue:>16,.0f}")

print(
    "\nDimensions as they appear in the sales (distinct values, NULL share, top values):"
)
for table, column in DIMENSIONS:
    if (table, column) not in existing_columns:
        print(f"  {table}.{column}: not in this database")
        continue
    foreign_key, primary_key = JOIN_KEYS[table]
    # counted over the sales lines, so a value counts as often as it is sold
    from_clause = f"from store_sales join {table} on {foreign_key} = {primary_key}"
    distinct_count, null_count, total = connection.execute(
        f"select count(distinct {column}), count(*) filter (where {column} is null), count(*) {from_clause}"
    ).fetchone()
    top_values = connection.execute(
        f"select {column}, count(*) c {from_clause} group by 1 order by c desc limit 5"
    ).fetchall()
    top_text = ", ".join(f"{value!r} ({count})" for value, count in top_values)
    print(
        f"  {table}.{column}: {distinct_count} values, {100 * null_count / total:.1f}% NULL; top: {top_text}"
    )
connection.close()
