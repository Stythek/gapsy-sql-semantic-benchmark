"""Profile the TPC-DS data before writing questions.

Usage: uv run python scripts/profile_data.py data/tpcds.duckdb > results/profiling.txt

Prints the date range of the sales, the sales per year, and for every
candidate dimension the number of distinct values, the share of NULLs and the
most frequent values. Use it to decide which dimensions give useful groupings
(about 2 to 50 groups), which years to ask about, and which exact spellings
(for example upper-case country names) the questions and filters must use.

At the end it checks the price columns of store_sales row by row. In TPC-DS
data the generator writes the coupon amount into both ss_ext_discount_amt and
ss_coupon_amt, so the "discount" column does not hold the price reduction (that
is ss_ext_list_price - ss_ext_sales_price). The output documents this for
Section 3.2.1 and explains why the semantic layer has no discount metric.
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
# price columns of store_sales checked at the end (data quality)
PRICE_COLUMNS = [
    "ss_ext_list_price",
    "ss_ext_sales_price",
    "ss_ext_discount_amt",
    "ss_coupon_amt",
    "ss_net_paid",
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
    """select d_year, count(*), round(sum(ss_net_paid), 0) from store_sales
           join date_dim on ss_sold_date_sk = d_date_sk group by 1 order by 1"""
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
    print(f"  {table}.{column}: {distinct_count} values")
    if null_count > 0:
        print(
            f"    NULLs! {100 * null_count / total:.1f}% NULL => {null_count:,} sales lines"
        )
    print("    top values:")
    for value, count in top_values:
        print(f"        - {value!r}: {count:,} sales lines")

print("\nPrice columns of store_sales (data-quality check):")
if all(("store_sales", column) in existing_columns for column in PRICE_COLUMNS):
    # share of missing values per column: the generator leaves values empty at random, so sums of
    # different columns never match to the cent; the relations are therefore checked row by row
    total_rows = connection.execute("select count(*) from store_sales").fetchone()[0]
    null_shares = ", ".join(
        f"{column} {100 * connection.execute(f'select count(*) from store_sales where {column} is null').fetchone()[0] / total_rows:.1f}%"
        for column in PRICE_COLUMNS
    )
    print(f"  missing values: {null_shares}")
    complete_rows, discount_equals_coupon, revenue_rule_holds = connection.execute(
        f"""select count(*),
                count(*) filter (where ss_ext_discount_amt = ss_coupon_amt),
                count(*) filter (where ss_net_paid = ss_ext_sales_price - ss_coupon_amt)
            from store_sales where {" and ".join(f"{column} is not null" for column in PRICE_COLUMNS)}"""
    ).fetchone()
    print(f"  rows with all five price columns present: {complete_rows:,}")
    print(
        f"  of these, ss_ext_discount_amt = ss_coupon_amt: {discount_equals_coupon:,} "
        "(if equal to the row count: the discount column holds the coupon amount)"
    )
    print(
        f"  of these, ss_net_paid = ss_ext_sales_price - ss_coupon_amt: {revenue_rule_holds:,} "
        "(if equal to the row count: revenue = sales after price reductions minus coupons)"
    )
    list_price, price_reduction, sales_price, coupons, revenue = connection.execute(
        """select sum(ss_ext_list_price), sum(ss_ext_list_price - ss_ext_sales_price), sum(ss_ext_sales_price),
                sum(ss_coupon_amt), sum(ss_net_paid) from store_sales"""
    ).fetchone()
    for label, value in [
        ("at list price (ss_ext_list_price)", list_price),
        ("price reductions (list price - sales price)", price_reduction),
        ("after price reductions (ss_ext_sales_price)", sales_price),
        ("coupons (ss_coupon_amt)", coupons),
        ("revenue (ss_net_paid)", revenue),
    ]:
        print(f"  sum {label:<45} {value:>18,.2f}")
else:
    print(
        "  not checked: some price columns are not in this database (synthetic test data)"
    )
connection.close()
