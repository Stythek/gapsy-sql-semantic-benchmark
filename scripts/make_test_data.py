"""Create a small synthetic dataset with TPC-DS table and column names.

Only for offline smoke tests of the pipeline. The experiment itself uses
real TPC-DS data from scripts/generate_data.py.

Usage: uv run python scripts/make_test_data.py data/tpcds.duckdb
"""

import random
import sys
from datetime import date, timedelta

import duckdb

random.seed(7)  # fixed seed: the same test data on every run
db_path = sys.argv[1] if len(sys.argv) > 1 else "data/tpcds.duckdb"
connection = duckdb.connect(db_path)
# the six tables with the TPC-DS columns the harness and the questions use
connection.execute("""
create or replace table date_dim (d_date_sk integer, d_date date, d_year integer,
  d_moy integer, d_qoy integer, d_dow integer, d_day_name varchar);
create or replace table item (i_item_sk integer, i_item_id varchar, i_category varchar,
  i_class varchar, i_brand varchar, i_current_price decimal(7,2));
create or replace table customer (c_customer_sk integer, c_customer_id varchar,
  c_first_name varchar, c_last_name varchar, c_birth_country varchar, c_birth_year integer);
create or replace table store (s_store_sk integer, s_store_name varchar, s_state varchar, s_city varchar);
create or replace table promotion (p_promo_sk integer, p_promo_name varchar, p_channel_dmail varchar);
create or replace table store_sales (ss_sold_date_sk integer, ss_item_sk integer,
  ss_customer_sk integer, ss_store_sk integer, ss_promo_sk integer, ss_ticket_number integer,
  ss_quantity integer, ss_sales_price decimal(7,2), ss_ext_sales_price decimal(7,2),
  ss_net_paid decimal(7,2), ss_net_profit decimal(7,2));
""")
# three years of days, with surrogate keys in the TPC-DS range
start = date(2000, 1, 1)
dates = []
for day_number in range(3 * 365):
    day = start + timedelta(days=day_number)
    dates.append(
        (
            2450000 + day_number,
            day,
            day.year,
            day.month,
            (day.month - 1) // 3 + 1,
            (day.weekday() + 1) % 7,
            day.strftime("%A"),
        )
    )
connection.executemany("insert into date_dim values (?,?,?,?,?,?,?)", dates)
categories = ["Books", "Electronics", "Home", "Music", "Sports"]
items = [
    (
        item_sk,
        f"AAAA{item_sk:08d}",
        random.choice(categories),
        f"class{item_sk % 7}",
        f"brand #{item_sk % 11}",
        round(random.uniform(1, 100), 2),
    )
    for item_sk in range(1, 201)
]
connection.executemany("insert into item values (?,?,?,?,?,?)", items)
countries = ["GERMANY", "FRANCE", "UNITED STATES", "JAPAN"]
customers = [
    (
        customer_sk,
        f"C{customer_sk:08d}",
        f"First{customer_sk}",
        f"Last{customer_sk}",
        random.choice(countries),
        random.randint(1940, 2000),
    )
    for customer_sk in range(1, 501)
]
connection.executemany("insert into customer values (?,?,?,?,?,?)", customers)
stores = [
    (1, "ought", "TN", "Midway"),
    (2, "able", "TN", "Fairview"),
    (3, "pri", "GA", "Oakland"),
    (4, "ese", "CA", "Riverside"),
]
connection.executemany("insert into store values (?,?,?,?)", stores)
connection.executemany(
    "insert into promotion values (?,?,?)",
    [(promo_sk, f"promo{promo_sk}", random.choice("YN")) for promo_sk in range(1, 21)],
)
# 6,000 receipts (tickets) with one to three sales lines each
sales_lines = []
for ticket_number in range(1, 6001):
    date_sk = random.choice(dates)[0]
    for _ in range(random.randint(1, 3)):
        item = random.choice(items)
        quantity = random.randint(1, 10)
        price = float(item[5]) * random.uniform(
            0.6, 1.0
        )  # sales price: 60 to 100 % of the list price
        net_paid = round(price * quantity, 2)
        sales_lines.append(
            (
                date_sk,
                item[0],
                random.randint(1, 500),
                random.randint(1, 4),
                random.choice([None, random.randint(1, 20)]),
                ticket_number,
                quantity,
                round(price, 2),
                round(price * quantity, 2),
                net_paid,
                round(net_paid * random.uniform(-0.2, 0.4), 2),
            )
        )
connection.executemany(
    "insert into store_sales values (?,?,?,?,?,?,?,?,?,?,?)", sales_lines
)
print(
    "rows in store_sales:",
    connection.execute("select count(*) from store_sales").fetchone()[0],
)
