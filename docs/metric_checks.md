# Metric checks

Checking handwritten SQL (hw) for the metrics against Semantic Layer (sl) answers.

| Metric | hw result | sl result | hw SQL | sl SQL |
| --- | --- | --- | --- | --- |
| `revenue` | 4741589953.76 | 4741589953.76 | `SELECT SUM(ss_net_paid) as revenue FROM store_sales;` | `SELECT SUM(ss_net_paid) AS revenue FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `revenue` by year | 1998: 926109993.17; 1999: 917610614.88; 2000: 934929037.06; 2001: 917666751.29; 2002: 922571596.96; 2003: 10058191.50; NULL: 112643768.90 | 1998: 926109993.17; 1999: 917610614.88; 2000: 934929037.06; 2001: 917666751.29; 2002: 922571596.96; 2003: 10058191.50; NULL: 112643768.90 | `SELECT d.d_year, SUM(stsl.ss_net_paid) as revenue_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_net_paid) AS revenue FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ORDER BY metric_time__year;` |
| `net_profit` | -2276100670.92 | -2276100670.92 | `SELECT SUM(ss_net_profit) as net_profit FROM store_sales;` | `SELECT SUM(ss_net_profit) AS net_profit FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `net_profit` by year | 1998: -444113722.97; 1999: -439666212.09; 2000: -446406837.96; 2001: -443127882.20; 2002: -444437161.51; 2003: -4911263.28; NULL: -53437590.91 | 1998: -444113722.97; 1999: -439666212.09; 2000: -446406837.96; 2001: -443127882.20; 2002: -444437161.51; 2003: -4911263.28; NULL: -53437590.91 | `SELECT d.d_year, SUM(stsl.ss_net_profit) as net_profit_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_net_profit) AS net_profit FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ORDER BY metric_time__year;` |
| `units_sold` | 138943711 | 138943711 | `SELECT SUM(ss_quantity) as units_sold FROM store_sales;` | `SELECT SUM(ss_quantity) AS units_sold FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `units_sold` by year | 1998: 27159627; 1999: 26836610; 2000: 27324707; 2001: 26963456; 2002: 27069855; 2003: 298641; NULL: 3290815 | 1998: 27159627; 1999: 26836610; 2000: 27324707; 2001: 26963456; 2002: 27069855; 2003: 298641; NULL: 3290815 | `SELECT d.d_year, SUM(stsl.ss_quantity) as units_sold_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_quantity) AS units_sold FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ORDER BY metric_time__year;` |
| `transactions` | 240000 | 240000 | `SELECT COUNT(DISTINCT ss_ticket_number) as transactions FROM store_sales;` | `SELECT COUNT(DISTINCT ss_ticket_number) AS transactions FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `transactions` by year | 1998: 48040; 1999: 47445; 2000: 48299; 2001: 47700; 2002: 47982; 2003: 534; NULL: 101011 | 1998: 48040; 1999: 47445; 2000: 48299; 2001: 47700; 2002: 47982; 2003: 534; NULL: 101011 | `SELECT d.d_year, COUNT(DISTINCT ss_ticket_number) as transactions_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, COUNT(DISTINCT ss_ticket_number) AS transactions FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ORDER BY metric_time__year;` |
| `buying_customers` | 90858 | 90858 | `SELECT COUNT(DISTINCT ss_customer_sk) as buying_customers FROM store_sales;` | `SELECT COUNT(DISTINCT ss_customer_sk) AS buying_customers FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `buying_customers` by year | 1998: 37991; 1999: 37708; 2000: 38252; 2001: 37923; 2002: 38175; 2003: 532; NULL: 43687 | 1998: 37991; 1999: 37708; 2000: 38252; 2001: 37923; 2002: 38175; 2003: 532; NULL: 43687 | `SELECT d.d_year, COUNT(DISTINCT ss_customer_sk) as buying_customers_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, COUNT(DISTINCT ss_customer_sk) AS buying_customers FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ORDER BY metric_time__year;` |
| `gross_sales` | 5265207074.51 | 5265207074.51 | `SELECT SUM(ss_ext_sales_price) as gross_sales FROM store_sales;` | `SELECT SUM(ss_ext_sales_price) AS gross_sales FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `gross_sales` by year | 1998: 1029049374.89; 1999: 1018198203.95; 2000: 1037897359.43; 2001: 1019954026.32; 2002: 1024805506.63; 2003: 11151524.97; NULL: 124151078.32 | 1998: 1029049374.89; 1999: 1018198203.95; 2000: 1037897359.43; 2001: 1019954026.32; 2002: 1024805506.63; 2003: 11151524.97; NULL: 124151078.32 | `SELECT YEAR(sold_date) AS sold_year, SUM(ss_ext_sales_price) AS gross_sales_by_year FROM sl.fct_store_sales GROUP BY sold_year ORDER BY sold_year;` | `SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_ext_sales_price) AS gross_sales FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ORDER BY metric_time__year;` |
| `discount_amount` | 526252453.38 | 526252453.38 | `SELECT SUM(ss_ext_discount_amt) as discount_amount FROM store_sales;` | `SELECT SUM(ss_ext_discount_amt) AS discount_amount FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `discount_amount` by year | 1998: 103289202.84; 1999: 101094390.96; 2000: 103586589.98; 2001: 102438689.16; 2002: 102276623.94; 2003: 1110651.39; NULL: 12456305.11 | 1998: 103289202.84; 1999: 101094390.96; 2000: 103586589.98; 2001: 102438689.16; 2002: 102276623.94; 2003: 1110651.39; NULL: 12456305.11 | `SELECT d.d_year, SUM(stsl.ss_ext_discount_amt) as discount_amount_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_ext_discount_amt) AS discount_amount FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ORDER BY metric_time__year;` |
| `coupon_amount` | 526252453.38 | 526252453.38 | `SELECT SUM(ss_coupon_amt) as coupon_amount FROM store_sales;` | `SELECT SUM(ss_coupon_amt) AS coupon_amount FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `coupon_amount` by year | 1998: 103289202.84; 1999: 101094390.96; 2000: 103586589.98; 2001: 102438689.16; 2002: 102276623.94; 2003: 1110651.39; NULL: 12456305.11 | 1998: 103289202.84; 1999: 101094390.96; 2000: 103586589.98; 2001: 102438689.16; 2002: 102276623.94; 2003: 1110651.39; NULL: 12456305.11 | `SELECT d.d_year, SUM(stsl.ss_coupon_amt) as coupon_amount_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_coupon_amt) AS coupon_amount FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ORDER BY metric_time__year;` |
| `average_transaction_value` | 19756.624807333334 | 19756.62 | `SELECT (SUM(ss_net_paid) / COUNT(DISTINCT ss_ticket_number)) AS average_transaction_value FROM store_sales;` | `SELECT CAST(SUM(ss_net_paid) AS DOUBLE) / CAST(NULLIF(COUNT(DISTINCT ss_ticket_number), 0) AS DOUBLE) AS average_transaction_value FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `average_transaction_value` by year | 1998: 19277.89327997502; 1999: 19340.512485614923; 2000: 19357.109610136853; 2001: 19238.29667274633; 2002: 19227.451897795007; 2003: 18835.564606741573; NULL: 1115.1633871558545 | 1998: 19277.89; 1999: 19340.51; 2000: 19357.11; 2001: 19238.30; 2002: 19227.45; 2003: 18835.56; NULL: 1115.16 | `SELECT d.d_year, (SUM(ss_net_paid) / COUNT(DISTINCT ss_ticket_number)) as average_transaction_value_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT metric_time__year, CAST(revenue AS DOUBLE) / CAST(NULLIF(transactions, 0) AS DOUBLE) AS average_transaction_value FROM (SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_net_paid) AS revenue, COUNT(DISTINCT ss_ticket_number) AS transactions FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ) subq_5 ORDER BY metric_time__year;` |
| `revenue_per_customer` | 52186.81848334764 | 52186.82 | `SELECT (SUM(ss_net_paid) / COUNT(DISTINCT ss_customer_sk)) AS revenue_by_customer FROM store_sales;` | `SELECT CAST(SUM(ss_net_paid) AS DOUBLE) / CAST(NULLIF(COUNT(DISTINCT ss_customer_sk), 0) AS DOUBLE) AS revenue_per_customer FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `revenue_per_customer` by year | 1998: 24377.08913084678; 1999: 24334.640258831016; 2000: 24441.311227125378; 2001: 24198.158143870474; 2002: 24166.90496293386; 2003: 18906.375; NULL: 2578.427653535377 | 1998: 24377.09; 1999: 24334.64; 2000: 24441.31; 2001: 24198.16; 2002: 24166.90; 2003: 18906.38; NULL: 2578.43 | `SELECT d.d_year, (SUM(ss_net_paid) / COUNT(DISTINCT ss_customer_sk)) as revenue_by_customer_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT metric_time__year, CAST(revenue AS DOUBLE) / CAST(NULLIF(buying_customers, 0) AS DOUBLE) AS revenue_per_customer FROM (SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_net_paid) AS revenue, COUNT(DISTINCT ss_customer_sk) AS buying_customers FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ) subq_5 ORDER BY metric_time__year` |
| `units_per_transaction` | 578.9321291666666 | 578.93 | `SELECT (SUM(ss_quantity) / COUNT(DISTINCT ss_ticket_number)) AS units_per_transaction FROM store_sales;` | `SELECT CAST(SUM(ss_quantity) AS DOUBLE) / CAST(NULLIF(COUNT(DISTINCT ss_ticket_number), 0) AS DOUBLE) AS units_per_transaction FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `units_per_transaction` by year | 1998: 565.3544338051623; 1999: 565.636210348825; 2000: 565.7406364521005; 2001: 565.2716142557651; 2002: 564.1668750781544; 2003: 559.2528089887641; NULL: 32.578778548870915 | 1998: 565.35; 1999: 565.64; 2000: 565.74; 2001: 565.27; 2002: 564.17; 2003: 559.25; NULL: 32.58 | `SELECT d.d_year, (SUM(ss_quantity) / COUNT(DISTINCT ss_ticket_number)) as units_per_transaction_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT metric_time__year, CAST(units_sold AS DOUBLE) / CAST(NULLIF(transactions, 0) AS DOUBLE) AS units_per_transactionFROM (SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_quantity) AS units_sold, COUNT(DISTINCT ss_ticket_number) AS transactionsFROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date)) subq_5 ORDER BY metric_time__year;` |
| `average_selling_price` | 37.89453323662847 | 37.89 | `SELECT (SUM(ss_ext_sales_price) / SUM(ss_quantity)) AS average_selling_price FROM store_sales;` | `SELECT CAST(SUM(ss_ext_sales_price) AS DOUBLE) / CAST(NULLIF(SUM(ss_quantity), 0) AS DOUBLE) AS average_selling_price FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000` |
| `average_selling_price` by year | 1998: 37.8889362099855; 1999: 37.94064168127048; 2000: 37.98384222125419; 2001: 37.82727356315155; 2002: 37.8578129299178; 2003: 37.34090419600792; NULL: 37.72654443352179 | 1998:  37.89; 1999:  37.94; 2000:  37.98; 2001:  37.83; 2002:  37.86; 2003:  37.34; NULL: 37.73 | `SELECT d.d_year, (SUM(ss_ext_sales_price) / SUM(ss_quantity)) as average_selling_price_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT metric_time__year, CAST(gross_sales AS DOUBLE) / CAST(NULLIF(units_sold, 0) AS DOUBLE) AS average_selling_price FROM (SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_ext_sales_price) AS gross_sales, SUM(ss_quantity) AS units_sold FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date) ) subq_5 ORDER BY metric_time__year;` |
| `profit_margin` | -0.4800289972596831 | -0.480029 | `SELECT (SUM(ss_net_profit) / SUM(ss_net_paid)) AS profit_margin FROM store_sales;` | `SELECT net_profit / revenue AS profit_margin FROM ( SELECT SUM(ss_net_profit) AS net_profit, SUM(ss_net_paid) AS revenue FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000) subq_5` |
| `profit_margin` by year | 1998: -0.47954749030386173; 1999: -0.47914246518115644; 2000: -0.4774767070704976; 2001: -0.4828854064692633; 2002: -0.4817373122850101; 2003: -0.48828492477996666; NULL: -0.4743945575670453 | 1998: -0.479547; 1999: -0.479142; 2000: -0.477477; 2001: -0.482885; 2002: -0.481737; 2003: -0.488285;NULL: -0.474395 | `SELECT d.d_year, (SUM(ss_net_profit) / SUM(ss_net_paid)) as profit_margin_by_year FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk GROUP BY d.d_year ORDER BY d.d_year;` | `SELECT metric_time__year, net_profit / revenue AS profit_margin FROM (SELECT DATE_TRUNC('year', sold_date) AS metric_time__year, SUM(ss_net_profit) AS net_profit, SUM(ss_net_paid) AS revenue FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 GROUP BY DATE_TRUNC('year', sold_date)) subq_5 ORDER BY metric_time__year;` |
| `revenue_growth_yoy` | 0.01887338910335601 | 0.0188734 | `SELECT (SUM(CASE WHEN d.d_date >= '2000-01-01' AND d.d_date <'2001-01-01' THEN stsl.ss_net_paid END) - SUM(CASE WHEN d.d_date >= '1999-01-01' AND d.d_date < '2000-01-01' THEN stsl.ss_net_paid END)) / SUM(CASE WHEN d.d_date >= '1999-01-01' AND d.d_date < '2000-01-01' THEN stsl.ss_net_paid END) AS revenue_growth_yoy FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk WHERE d.d_date >= '1999-01-01' AND d.d_date < '2001-01-01';` | see below |
| `revenue_ytd` | 292211225.54 | 292211225.54 | `SELECT SUM(ss_net_paid) as revenue_ytd FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk WHERE d.d_date >= '2001-01-01' AND d.d_date <= '2001-07-17';` | see below |

## MetricFlow SQL for `revenue_growth_yoy`

```sql
WITH sma_10001_cte AS (
  SELECT
    DATE_TRUNC('day', sold_date) AS metric_time__day
    , DATE_TRUNC('year', sold_date) AS metric_time__year
    , ss_net_paid AS __revenue
  FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000
)

SELECT
  metric_time__year AS metric_time__year
  , (revenue - revenue_prev_year) / revenue_prev_year AS revenue_growth_yoy
FROM (
  SELECT
    COALESCE(subq_8.metric_time__year, subq_20.metric_time__year) AS metric_time__year
    , MAX(subq_8.revenue) AS revenue
    , MAX(subq_20.revenue_prev_year) AS revenue_prev_year
  FROM (
    SELECT
      metric_time__year
      , SUM(__revenue) AS revenue
    FROM sma_10001_cte
    WHERE metric_time__day BETWEEN '2000-01-01' AND '2000-12-31'
    GROUP BY
      metric_time__year
  ) subq_8
  FULL OUTER JOIN (
    SELECT
      subq_17.metric_time__year AS metric_time__year
      , subq_12.__revenue AS revenue_prev_year
    FROM (
      SELECT
        DATE_TRUNC('year', date_day) AS metric_time__year
      FROM "tpcds"."sl"."time_spine_daily" time_spine_src_10000
      WHERE DATE_TRUNC('year', date_day) BETWEEN '2000-01-01' AND '2000-12-31'
      GROUP BY
        DATE_TRUNC('year', date_day)
    ) subq_17
    INNER JOIN (
      SELECT
        metric_time__year
        , SUM(__revenue) AS __revenue
      FROM sma_10001_cte
      GROUP BY
        metric_time__year
    ) subq_12
    ON
      subq_17.metric_time__year - INTERVAL 1 year = subq_12.metric_time__year
    WHERE subq_17.metric_time__year BETWEEN '2000-01-01' AND '2000-12-31'
  ) subq_20
  ON
    subq_8.metric_time__year = subq_20.metric_time__year
  GROUP BY
    COALESCE(subq_8.metric_time__year, subq_20.metric_time__year)
) subq_21
```


## MetricFlow SQL for `revenue_ytd`

```sql
SELECT
  subq_7.metric_time__day AS metric_time__day
  , SUM(subq_6.__revenue) AS revenue_ytd
FROM (
  SELECT
    date_day AS metric_time__day
  FROM "tpcds"."sl"."time_spine_daily" subq_8
  WHERE date_day BETWEEN '2001-07-01' AND '2001-07-17'
) subq_7
INNER JOIN (
  SELECT
    DATE_TRUNC('day', sold_date) AS metric_time__day
    , ss_net_paid AS __revenue
  FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000
  WHERE DATE_TRUNC('day', sold_date) BETWEEN '2000-07-01' AND '2001-07-17'
) subq_6
ON
  (
    subq_6.metric_time__day <= subq_7.metric_time__day
  ) AND (
    subq_6.metric_time__day >= DATE_TRUNC('year', subq_7.metric_time__day)
  )
WHERE subq_7.metric_time__day BETWEEN '2001-07-01' AND '2001-07-17'
GROUP BY
  subq_7.metric_time__day
```

## Dim check

Reference query used was in the form of:
`SELECT s.s_county, SUM(stsl.ss_net_paid) as revenue FROM store_sales stsl JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk LEFT JOIN store s ON stsl.ss_store_sk = s.s_store_sk WHERE d.d_year = 2001 GROUP BY 1 ORDER BY revenue desc LIMIT 10;`

Command used for the MetricFlow queries was in the form of:
`uv run mf query --metrics revenue --group-by item__category --start-time 2001-01-01 --end-time 2001-12-31 --order -revenue --decimals 2 --limit 10`

And the resulting SQL (via `--explain`) was in the form of:
`SELECT dim_item_src_10000.i_category AS item__category, SUM(subq_3.__revenue) AS revenue FROM (SELECT ss_item_sk AS item, ss_net_paid AS __revenue FROM "tpcds"."sl"."fct_store_sales" fct_store_sales_src_10000 WHERE DATE_TRUNC('day', sold_date) BETWEEN '2001-01-01' AND '2001-12-31') subq_3 LEFT OUTER JOIN "tpcds"."sl"."dim_item" dim_item_src_10000 ON subq_3.item = dim_item_src_10000.i_item_sk GROUP BY dim_item_src_10000.i_category ORDER BY revenue DESC LIMIT 10;`

Results for all queries match.