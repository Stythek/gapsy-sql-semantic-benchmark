# Requirements list

## Potential business questions

1. How much revenue did the stores make this year?
2. How much profit did we make this year?
3. How many units were sold this year?
4. How many sales occurred this year?
5. How many buying customers were there this year?
6. How high were the gross sales this year?
7. How much discounts did we give?
8. How much worth in coupons was redeemed?
9. What was the average value of a transaction?
10. How high was the revenue per customer?
11. How many units were sold per transaction?
12. What was the average selling price?
13. How high was the profit margin?
14. How did the revenue grow year-on-year?
15. How did the revenue develop year-to-date?

## Requirements tables

| Metric | Type | Definition | TPC-DS column(s) | SQL |
| --- | --- | --- | --- | --- |
| `revenue` | simple, sum | amount paid after discounts, before tax | `ss_net_paid` | `SELECT SUM(ss_net_paid) as revenue FROM store_sales;` |
| `net_profit` | simple, sum | profit after cost | `ss_net_profit` | `SELECT SUM(ss_net_profit) as net_profit FROM store_sales;` |
| `units_sold` | simple, sum | number of units | `ss_quantity` | `SELECT SUM(ss_quantity) as units_sold FROM store_sales;` |
| `transactions` | simple, count distinct | number of sales receipts | `ss_ticket_number` | `SELECT COUNT(DISTINCT ss_ticket_number) as transactions FROM store_sales;` |
| `buying_customers` | simple, count distinct | number of different customers | `ss_customer_sk` | `SELECT COUNT(DISTINCT ss_customer_sk) as buying_customers FROM store_sales;` |
| `gross_sales` | simple, sum | sales amount before discounts | `ss_ext_sales_price` | `SELECT SUM(ss_ext_sales_price) as gross_sales FROM store_sales;` |
| `discount_amount` | simple, sum | discounts granted | `ss_ext_discount_amt` | `SELECT SUM(ss_ext_discount_amt) as discount_amount FROM store_sales;` |
| `coupon_amount` | simple, sum | coupons redeemed | `ss_coupon_amt` | `SELECT SUM(ss_coupon_amt) as coupon_amount FROM store_sales;` |
| `average_transaction_value` | ratio | revenue / transactions | | `SELECT (SUM(ss_net_paid) / COUNT(DISTINCT ss_ticket_number)) AS average_transaction_value FROM store_sales;` |
| `revenue_per_customer` | ratio | revenue / buying_customers | | `SELECT (SUM(ss_net_paid) / COUNT(DISTINCT ss_customer_sk)) AS revenue_by_customer FROM store_sales;` |
| `units_per_transaction` | ratio | units_sold / transactions | | `SELECT (SUM(ss_quantity) / COUNT(DISTINCT ss_ticket_number)) AS units_per_transaction FROM store_sales;` |
| `average_selling_price` | ratio | gross_sales / units_sold | | `SELECT (SUM(ss_ext_sales_price) / SUM(ss_quantity)) AS average_selling_price FROM store_sales;` |
| `profit_margin` | derived | net_profit / revenue | | `SELECT (SUM(ss_net_profit) / SUM(ss_net_paid)) AS profit_margin FROM store_sales;` |
| `revenue_growth_yoy` | derived | (revenue − revenue one year earlier) / revenue one year earlier | | `SELECT (SUM(CASE WHEN d.d_date >= '2000-01-01' AND d.d_date <'2001-01-01' THEN stsl.ss_net_paid END) - SUM(CASE WHEN d.d_date >= '1999-01-01' AND d.d_date < '2000-01-01' THEN stsl.ss_net_paid END)) / SUM(CASE WHEN d.d_date >= '1999-01-01' AND d.d_date < '2000-01-01' THEN stsl.ss_net_paid END) AS revenue_growth_yoy FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk WHERE d.d_date >= '1999-01-01' AND d.d_date < '2001-01-01';` |
| `revenue_ytd` | cumulative | revenue from 1 January to the period | | `SELECT SUM(ss_net_paid) as revenue_ytd FROM store_sales stsl LEFT JOIN date_dim d ON stsl.ss_sold_date_sk = d.d_date_sk WHERE d.d_date >= '2001-01-01' AND d.d_date <= '2001-07-17';` |

| Dimension | Column in TPC-DS | Example question |
| --- | --- | --- |
| `item__category` | `i_category` | revenue per category |
| `item__item_class` | `i_class` | units per class within Sports |
| `item__brand` | `i_brand` | top 5 brands by units |
| `item__manufacturer` | `i_manufact` | revenue of manufacturer X |
| `store__store_name` | `s_store_name` | net profit per store |
| `store__county` | `s_county` | revenue per county |
| `store__state` | `s_state` | revenue per state |
| `customer__birth_country` | `c_birth_country` | customers born in Germany |
| `customer__preferred_customer_flag` | `c_preferred_cust_flag` | preferred vs. other customers |
| `promotion__tv_promotion` | `p_channel_tv` | sales with a TV promotion |
| `promotion__email_promotion` | `p_channel_email` | sales with an e-mail promotion |
| `metric_time` (day, week, month, quarter, year) | `d_date` | revenue per quarter |

## Unused attributes

| Gap | Column | Business reason |
| --- | --- | --- |
| Store city | `s_city` | Store reporting is organised by state and county; city is not a reporting level. |
| Store number of employees | `s_number_employees` | An HR attribute, not part of the sales KPIs. |
| Holiday flag | `d_holiday` | Holiday effects are analysed by marketing, not in any sales capacity. |
| Customer birth year | `c_birth_year` | Age analyses are not part of standard sales reporting and not used because of data minimisation. |
| Item colour | `i_color` | A merchandising attribute, not used in sales controlling. |
