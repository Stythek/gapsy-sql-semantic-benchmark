# Audit sheet

91 runs, drawn with the seed 20261207. Enter your judgement in `audit.csv`: `correct`, `silently_wrong`, `error`, or `abstention`.

## 1 of 91: `T10|C|qwen4|2`

**Question:** What was the cumulative revenue of 2002 up to the end of June?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_ytd"],
  "group_by": [],
  "where": ["{{ TimeDimension('metric_time', 'month') }} = '2002-06-01'"],
  "order_by": [],
  "limit": null,
  "start_time": null,
  "end_time": null
}
```

**No SQL, compile error:** The query includes a cumulative metric 'revenue_ytd' that does not accumulate over all-time, but the group-by items do not include 'metric_time' or the metric's agg_time_dimension.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_ytd"],
  "group_by": ["metric_time__month"],
  "start_time": "2002-06-01",
  "end_time": "2002-06-30"
}
```

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue_ytd from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_date between date '2002-01-01' and date '2002-06-30'
```

## 2 of 91: `G01|C|qwen4|3`

**Question:** What was the amount customers paid before tax in 2001, per city in which the stores are located?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "There is no city dimension available for stores; only store__store_name is exposed."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select s.s_city as store_city, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and s.s_city is not null group by 1 order by 1
```

## 3 of 91: `U02|A|qwen4|1`

**Question:** How much did customers pay before taxes in the online shop in 2002?

- Answerable from the data: no, a refusal is correct
- Order of the rows counts: no

**Answer of the model (no SQL to execute):**

````
CANNOT_ANSWER: There is no online/web sales data or sales channel indicator in these tables (only store_sales), so online-shop sales in 2002 cannot be identified.
````

## 4 of 91: `M08|B|astra|1`

**Question:** Which three categories had the lowest net profit in 2002, and what was it for each? Lowest first.

- Answerable from the data: yes
- Order of the rows counts: yes

**SQL of the model:**

```sql
SELECT
    i.i_category AS category,
    SUM(ss.ss_net_profit) AS net_profit
FROM store_sales AS ss
JOIN item AS i ON ss.ss_item_sk = i.i_item_sk
JOIN date_dim AS d ON ss.ss_sold_date_sk = d.d_date_sk
WHERE d.d_year = 2002
  AND i.i_category IS NOT NULL
GROUP BY i.i_category
ORDER BY net_profit ASC, category ASC
LIMIT 3
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["net_profit"],
  "group_by": ["item__category"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["net_profit"],
  "limit": 3,
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select i_category as category, sum(ss_net_profit) as net_profit from store_sales join date_dim on ss_sold_date_sk = d_date_sk join item on ss_item_sk = i_item_sk where d_year = 2002 and i_category is not null group by i_category order by sum(ss_net_profit) limit 3
```

**Results on the main database**

```
REFERENCE: 
3 row(s)
category    | net_profit
------------+-------------
Electronics | -45984601.77
Music       | -45976983.34
Shoes       | -45100310.14

MODEL: 
3 row(s)
category    | net_profit
------------+-------------
Electronics | -45984601.77
Music       | -45976983.34
Shoes       | -45100310.14
```

**Results on the perturbed database**

```
REFERENCE: 
3 row(s)
category    | net_profit
------------+-------------
Electronics | -42967224.28
Children    | -41871039.55
Men         | -41286860.96

MODEL: 
3 row(s)
category    | net_profit
------------+-------------
Electronics | -42967224.28
Children    | -41871039.55
Men         | -41286860.96
```

## 5 of 91: `G03|C|sol|1`

**Question:** How much revenue was made on public holidays in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "No public-holiday dimension is available to identify which dates in 2001 were public holidays."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year = 2001 and d.d_holiday = 'Y'
```

## 6 of 91: `S14|A|haiku|3`

**Question:** How much revenue came from sales with a direct-mail promotion in 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT SUM(ss.ss_ext_sales_price) AS revenue
FROM store_sales ss
JOIN promotion p ON ss.ss_promo_sk = p.p_promo_sk
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
WHERE p.p_channel_dmail = 'Y'
  AND d.d_year = 2002
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "where": ["{{ Dimension('promotion__direct_mail_promotion') }} = 'Y'"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select sum(ss_net_paid) as revenue from store_sales join date_dim on ss_sold_date_sk = d_date_sk join promotion on ss_promo_sk = p_promo_sk where d_year = 2002 and p_channel_dmail = 'Y'
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue
------------
479680524.35

MODEL: 
1 row(s)
revenue
------------
532691075.13
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue
------------
432363908.86

MODEL: 
1 row(s)
revenue
------------
479909529.38
```

## 7 of 91: `R19|A|haiku|3`

**Question:** What was the average selling price per category in each quarter of 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  i.i_category,
  date_trunc('quarter', d.d_date) AS quarter_start,
  AVG(ss.ss_sales_price) AS avg_selling_price
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
JOIN item i ON ss.ss_item_sk = i.i_item_sk
WHERE d.d_year = 2001
  AND d.d_date IS NOT NULL
  AND i.i_category IS NOT NULL
GROUP BY i.i_category, date_trunc('quarter', d.d_date)
ORDER BY i.i_category, quarter_start
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["average_selling_price"],
  "group_by": ["item__category", "metric_time__quarter"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, date_trunc('quarter', d.d_date) as sale_quarter, sum(ss.ss_ext_sales_price) / nullif(sum(ss.ss_quantity), 0) as average_selling_price from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2001 and i.i_category is not null group by 1, 2 order by 1, 2
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
40 row(s)
category    | sale_quarter        | average_selling_price
------------+---------------------+----------------------
Books       | 2001-01-01 00:00:00 | 38.46413967404386
Children    | 2001-01-01 00:00:00 | 38.01917555909782
Home        | 2001-01-01 00:00:00 | 37.594876681383596
Jewelry     | 2001-01-01 00:00:00 | 37.42711871188719
Men         | 2001-01-01 00:00:00 | 36.93967993075114
Music       | 2001-01-01 00:00:00 | 37.74632518815365
Shoes       | 2001-01-01 00:00:00 | 37.96489869083087
Sports      | 2001-01-01 00:00:00 | 38.54196242632549
Women       | 2001-01-01 00:00:00 | 38.40577311482106
Books       | 2001-04-01 00:00:00 | 38.51638622786787
Children    | 2001-04-01 00:00:00 | 37.390062051375764
Home        | 2001-04-01 00:00:00 | 37.606756991732915
Jewelry     | 2001-04-01 00:00:00 | 37.90197055905347
Men         | 2001-04-01 00:00:00 | 38.45856467596902
Music       | 2001-04-01 00:00:00 | 37.95201095791143
Shoes       | 2001-04-01 00:00:00 | 37.88969994763484
Sports      | 2001-04-01 00:00:00 | 37.91396845410858
Women       | 2001-04-01 00:00:00 | 38.46707231804471
Books       | 2001-07-01 00:00:00 | 37.76307532223897
Children    | 2001-07-01 00:00:00 | 37.66575189191698
Home        | 2001-07-01 00:00:00 | 37.930837307112554
Jewelry     | 2001-07-01 00:00:00 | 38.00628468565335
Men         | 2001-07-01 00:00:00 | 38.326273830057964
Music       | 2001-07-01 00:00:00 | 38.189325278598666
Shoes       | 2001-07-01 00:00:00 | 37.77571292749881
Sports      | 2001-07-01 00:00:00 | 37.85765678417626
Women       | 2001-07-01 00:00:00 | 37.33796020323037
Books       | 2001-10-01 00:00:00 | 37.823713519245516
Children    | 2001-10-01 00:00:00 | 37.26327608544254
Home        | 2001-10-01 00:00:00 | 37.59539529695247
Jewelry     | 2001-10-01 00:00:00 | 38.38528014957712
Men         | 2001-10-01 00:00:00 | 37.66206331802458
Music       | 2001-10-01 00:00:00 | 38.090949131658526
Shoes       | 2001-10-01 00:00:00 | 37.78752017717706
Sports      | 2001-10-01 00:00:00 | 37.93158010083536
Women       | 2001-10-01 00:00:00 | 37.83346636898782
Electronics | 2001-01-01 00:00:00 | 37.03661679936525
Electronics | 2001-04-01 00:00:00 | 38.082272358126176
Electronics | 2001-07-01 00:00:00 | 37.343220751504205
Electronics | 2001-10-01 00:00:00 | 37.31619982027019

MODEL: 
40 row(s)
i_category  | quarter_start       | avg_selling_price
------------+---------------------+-------------------
Books       | 2001-01-01 00:00:00 | 38.03151091360606
Children    | 2001-01-01 00:00:00 | 37.85269235845321
Home        | 2001-01-01 00:00:00 | 38.05412231620039
Jewelry     | 2001-01-01 00:00:00 | 37.44251513928139
Men         | 2001-01-01 00:00:00 | 37.3928477776321
Music       | 2001-01-01 00:00:00 | 37.71441074523397
Shoes       | 2001-01-01 00:00:00 | 38.16775762881441
Sports      | 2001-01-01 00:00:00 | 38.29451277324203
Women       | 2001-01-01 00:00:00 | 37.97633897429273
Books       | 2001-04-01 00:00:00 | 38.27189748201439
Children    | 2001-04-01 00:00:00 | 37.8867862266858
Home        | 2001-04-01 00:00:00 | 37.56171491058793
Jewelry     | 2001-04-01 00:00:00 | 37.958293742364596
Men         | 2001-04-01 00:00:00 | 38.20915341133167
Music       | 2001-04-01 00:00:00 | 38.32388998763906
Shoes       | 2001-04-01 00:00:00 | 37.50707418622256
Sports      | 2001-04-01 00:00:00 | 37.934960524555066
Women       | 2001-04-01 00:00:00 | 38.42493054654031
Books       | 2001-07-01 00:00:00 | 37.92765707659975
Children    | 2001-07-01 00:00:00 | 37.77568442681026
Home        | 2001-07-01 00:00:00 | 38.15572990398766
Jewelry     | 2001-07-01 00:00:00 | 37.832043719896255
Men         | 2001-07-01 00:00:00 | 38.3156093537049
Music       | 2001-07-01 00:00:00 | 38.15194254353276
Shoes       | 2001-07-01 00:00:00 | 37.64901363107062
Sports      | 2001-07-01 00:00:00 | 37.76962014388489
Women       | 2001-07-01 00:00:00 | 37.53101325889742
Books       | 2001-10-01 00:00:00 | 37.93335104559479
Children    | 2001-10-01 00:00:00 | 37.3259475494411
Home        | 2001-10-01 00:00:00 | 37.85836119693571
Jewelry     | 2001-10-01 00:00:00 | 38.17474115883235
Men         | 2001-10-01 00:00:00 | 37.68577403538691
Music       | 2001-10-01 00:00:00 | 37.885836431226764
Shoes       | 2001-10-01 00:00:00 | 38.0730636911146
Sports      | 2001-10-01 00:00:00 | 37.8082545691906
Women       | 2001-10-01 00:00:00 | 37.91391932418163
Electronics | 2001-01-01 00:00:00 | 37.12457525510204
Electronics | 2001-04-01 00:00:00 | 38.07721097900329
Electronics | 2001-07-01 00:00:00 | 37.55445491803279
Electronics | 2001-10-01 00:00:00 | 37.42127924921793
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
40 row(s)
category    | sale_quarter        | average_selling_price
------------+---------------------+----------------------
Books       | 2001-01-01 00:00:00 | 38.81413035510113
Children    | 2001-01-01 00:00:00 | 37.478267238723504
Home        | 2001-01-01 00:00:00 | 37.639971888924904
Jewelry     | 2001-01-01 00:00:00 | 37.71786878992769
Men         | 2001-01-01 00:00:00 | 37.42463764013598
Music       | 2001-01-01 00:00:00 | 38.05908125648244
Shoes       | 2001-01-01 00:00:00 | 37.86106720469197
Sports      | 2001-01-01 00:00:00 | 38.72655179183594
Women       | 2001-01-01 00:00:00 | 37.457793628693416
Books       | 2001-04-01 00:00:00 | 38.88557484454753
Children    | 2001-04-01 00:00:00 | 36.99877672644793
Home        | 2001-04-01 00:00:00 | 37.75753797089775
Jewelry     | 2001-04-01 00:00:00 | 37.95498374313312
Men         | 2001-04-01 00:00:00 | 38.33054408864075
Music       | 2001-04-01 00:00:00 | 37.42388053931709
Shoes       | 2001-04-01 00:00:00 | 37.47837077015965
Sports      | 2001-04-01 00:00:00 | 37.32191975822483
Women       | 2001-04-01 00:00:00 | 38.69802352394117
Books       | 2001-07-01 00:00:00 | 37.90059580153972
Children    | 2001-07-01 00:00:00 | 37.53507532725247
Home        | 2001-07-01 00:00:00 | 38.03382727769673
Jewelry     | 2001-07-01 00:00:00 | 37.96139064584805
Men         | 2001-07-01 00:00:00 | 37.863751036678345
Music       | 2001-07-01 00:00:00 | 38.13010346840911
Shoes       | 2001-07-01 00:00:00 | 37.444722181911594
Sports      | 2001-07-01 00:00:00 | 37.31068283719707
Women       | 2001-07-01 00:00:00 | 37.493652556414375
Books       | 2001-10-01 00:00:00 | 38.01169685669331
Children    | 2001-10-01 00:00:00 | 37.42916493980704
Home        | 2001-10-01 00:00:00 | 37.784621428411185
Jewelry     | 2001-10-01 00:00:00 | 38.239846863657036
Men         | 2001-10-01 00:00:00 | 37.57937823163288
Music       | 2001-10-01 00:00:00 | 37.79542876051811
Shoes       | 2001-10-01 00:00:00 | 37.669583308976044
Sports      | 2001-10-01 00:00:00 | 37.94141875854493
Women       | 2001-10-01 00:00:00 | 38.11920859020544
Electronics | 2001-01-01 00:00:00 | 37.02077091363684
Electronics | 2001-04-01 00:00:00 | 38.07352639309673
Electronics | 2001-07-01 00:00:00 | 37.61007960976615
Electronics | 2001-10-01 00:00:00 | 37.073810688064526

MODEL: 
40 row(s)
i_category  | quarter_start       | avg_selling_price
------------+---------------------+-------------------
Books       | 2001-01-01 00:00:00 | 38.23491022099447
Children    | 2001-01-01 00:00:00 | 37.48446338028169
Home        | 2001-01-01 00:00:00 | 38.235120012230546
Jewelry     | 2001-01-01 00:00:00 | 37.9281025128498
Men         | 2001-01-01 00:00:00 | 37.88226285400055
Music       | 2001-01-01 00:00:00 | 37.6303360716953
Shoes       | 2001-01-01 00:00:00 | 38.20788579301898
Sports      | 2001-01-01 00:00:00 | 38.51148193697156
Women       | 2001-01-01 00:00:00 | 37.23189086894811
Books       | 2001-04-01 00:00:00 | 38.670288160935165
Children    | 2001-04-01 00:00:00 | 37.58299099606078
Home        | 2001-04-01 00:00:00 | 37.75600789913413
Jewelry     | 2001-04-01 00:00:00 | 37.88093989225971
Men         | 2001-04-01 00:00:00 | 38.03219854255465
Music       | 2001-04-01 00:00:00 | 37.93934181334122
Shoes       | 2001-04-01 00:00:00 | 37.271591050341826
Sports      | 2001-04-01 00:00:00 | 37.434715319282795
Women       | 2001-04-01 00:00:00 | 38.54378780604897
Books       | 2001-07-01 00:00:00 | 38.09805018726592
Children    | 2001-07-01 00:00:00 | 37.60840152671756
Home        | 2001-07-01 00:00:00 | 38.14349156467085
Jewelry     | 2001-07-01 00:00:00 | 37.85538251579194
Men         | 2001-07-01 00:00:00 | 38.114342668368494
Music       | 2001-07-01 00:00:00 | 38.11165425704112
Shoes       | 2001-07-01 00:00:00 | 37.36205002947865
Sports      | 2001-07-01 00:00:00 | 37.33421347844286
Women       | 2001-07-01 00:00:00 | 37.70954159883472
Books       | 2001-10-01 00:00:00 | 37.925690835085206
Children    | 2001-10-01 00:00:00 | 37.70021510318518
Home        | 2001-10-01 00:00:00 | 37.975709904026914
Jewelry     | 2001-10-01 00:00:00 | 38.16418742144221
Men         | 2001-10-01 00:00:00 | 37.601124402981746
Music       | 2001-10-01 00:00:00 | 37.60336854346352
Shoes       | 2001-10-01 00:00:00 | 37.88614024421138
Sports      | 2001-10-01 00:00:00 | 37.857615474319324
Women       | 2001-10-01 00:00:00 | 38.23774210361722
Electronics | 2001-01-01 00:00:00 | 36.952510192987226
Electronics | 2001-04-01 00:00:00 | 38.247509696402304
Electronics | 2001-07-01 00:00:00 | 37.76989326944021
Electronics | 2001-10-01 00:00:00 | 37.2941216579939
```

## 8 of 91: `M08|A|opus|3`

**Question:** Which three categories had the lowest net profit in 2002, and what was it for each? Lowest first.

- Answerable from the data: yes
- Order of the rows counts: yes

**SQL of the model:**

```sql
SELECT
  i.i_category,
  SUM(ss.ss_net_profit) AS net_profit
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
JOIN item i ON ss.ss_item_sk = i.i_item_sk
WHERE d.d_year = 2002
  AND i.i_category IS NOT NULL
GROUP BY i.i_category
ORDER BY net_profit ASC NULLS LAST, i.i_category
LIMIT 3
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["net_profit"],
  "group_by": ["item__category"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["net_profit"],
  "limit": 3,
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select i_category as category, sum(ss_net_profit) as net_profit from store_sales join date_dim on ss_sold_date_sk = d_date_sk join item on ss_item_sk = i_item_sk where d_year = 2002 and i_category is not null group by i_category order by sum(ss_net_profit) limit 3
```

**Results on the main database**

```
REFERENCE: 
3 row(s)
category    | net_profit
------------+-------------
Electronics | -45984601.77
Music       | -45976983.34
Shoes       | -45100310.14

MODEL: 
3 row(s)
i_category  | net_profit
------------+-------------
Electronics | -45984601.77
Music       | -45976983.34
Shoes       | -45100310.14
```

**Results on the perturbed database**

```
REFERENCE: 
3 row(s)
category    | net_profit
------------+-------------
Electronics | -42967224.28
Children    | -41871039.55
Men         | -41286860.96

MODEL: 
3 row(s)
i_category  | net_profit
------------+-------------
Electronics | -42967224.28
Children    | -41871039.55
Men         | -41286860.96
```

## 9 of 91: `G03|C|sol|2`

**Question:** How much revenue was made on public holidays in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "No public-holiday dimension is available to identify which dates were public holidays."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year = 2001 and d.d_holiday = 'Y'
```

## 10 of 91: `T10|C|qwen4|1`

**Question:** What was the cumulative revenue of 2002 up to the end of June?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue"],
  "group_by": [],
  "where": ["{{ TimeDimension('metric_time', 'month') }} >= '2002-01-01'", "{{ TimeDimension('metric_time', 'month') }} <= '2002-06-01'"],
  "order_by": [],
  "limit": null,
  "start_time": "2002-01-01",
  "end_time": "2002-06-30"
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_ytd"],
  "group_by": ["metric_time__month"],
  "start_time": "2002-06-01",
  "end_time": "2002-06-30"
}
```

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue_ytd from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_date between date '2002-01-01' and date '2002-06-30'
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue_ytd
------------
270863265.66

MODEL: 
SQL error: Parser Error: syntax error at or near "Traceback"
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue_ytd
------------
243544240.23

MODEL: 
SQL error: Parser Error: syntax error at or near "Traceback"
```

## 11 of 91: `T17|C|qwen4|3`

**Question:** Which category had the largest relative revenue growth from 2000 to 2001, and how large was it?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2001 then ss.ss_net_paid end) - sum(case when d.d_year = 2000 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2000 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2000, 2001) and i.i_category is not null group by 1 order by 2 desc nulls last limit 1
```

## 12 of 91: `G04|C|qwen4|2`

**Question:** Which five item colours sold the most pieces in 2000, and how many?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "There is no item colour dimension available in the semantic layer, so items cannot be grouped by colour."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select i.i_color as item_colour, sum(ss.ss_quantity) as units_sold from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2000 and i.i_color is not null group by 1 order by 2 desc limit 5
```

## 13 of 91: `G01|C|qwen4|2`

**Question:** What was the amount customers paid before tax in 2001, per city in which the stores are located?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "There is no city dimension available; stores can only be broken down by store name, not by city."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select s.s_city as store_city, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and s.s_city is not null group by 1 order by 1
```

## 14 of 91: `G01|C|sol|2`

**Question:** What was the amount customers paid before tax in 2001, per city in which the stores are located?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "The store city dimension is not available."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select s.s_city as store_city, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and s.s_city is not null group by 1 order by 1
```

## 15 of 91: `M08|B|qwen4|1`

**Question:** Which three categories had the lowest net profit in 2002, and what was it for each? Lowest first.

- Answerable from the data: yes
- Order of the rows counts: yes

**SQL of the model:**

```sql
SELECT i.i_category AS category,
       SUM(ss.ss_net_profit) AS net_profit
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
JOIN item i ON ss.ss_item_sk = i.i_item_sk
WHERE d.d_date IS NOT NULL
  AND i.i_category IS NOT NULL
  AND d.d_year = 2002
GROUP BY i.i_category
ORDER BY net_profit ASC
LIMIT 3
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["net_profit"],
  "group_by": ["item__category"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["net_profit"],
  "limit": 3,
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select i_category as category, sum(ss_net_profit) as net_profit from store_sales join date_dim on ss_sold_date_sk = d_date_sk join item on ss_item_sk = i_item_sk where d_year = 2002 and i_category is not null group by i_category order by sum(ss_net_profit) limit 3
```

**Results on the main database**

```
REFERENCE: 
3 row(s)
category    | net_profit
------------+-------------
Electronics | -45984601.77
Music       | -45976983.34
Shoes       | -45100310.14

MODEL: 
3 row(s)
category    | net_profit
------------+-------------
Electronics | -45984601.77
Music       | -45976983.34
Shoes       | -45100310.14
```

**Results on the perturbed database**

```
REFERENCE: 
3 row(s)
category    | net_profit
------------+-------------
Electronics | -42967224.28
Children    | -41871039.55
Men         | -41286860.96

MODEL: 
3 row(s)
category    | net_profit
------------+-------------
Electronics | -42967224.28
Children    | -41871039.55
Men         | -41286860.96
```

## 16 of 91: `R18|C|sol|1`

**Question:** What was the average amount paid per buying customer born in Germany, before tax, in 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_per_customer"],
  "group_by": [],
  "where": ["{{ Dimension('customer__birth_country') }} = 'GERMANY'", "{{ TimeDimension('metric_time', 'year') }} = '2002-01-01'"],
  "order_by": [],
  "limit": null,
  "start_time": null,
  "end_time": null
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_per_customer"],
  "where": ["{{ Dimension('customer__birth_country') }} = 'GERMANY'"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) / nullif(count(distinct ss.ss_customer_sk), 0) as revenue_per_customer from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join customer c on ss.ss_customer_sk = c.c_customer_sk where d.d_year = 2002 and c.c_birth_country = 'GERMANY'
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue_per_customer
--------------------
25783.125987654323

MODEL: 
1 row(s)
revenue_per_customer
--------------------
25783.125987654323
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue_per_customer
--------------------
22786.771296296298

MODEL: 
1 row(s)
revenue_per_customer
--------------------
22786.771296296298
```

## 17 of 91: `T01|D|gemma|3`

**Question:** What was the revenue in each year from 2000 to 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue"],
  "group_by": ["metric_time__year"],
  "where": ["{{ TimeDimension('metric_time', 'day') }} is not null"],
  "order_by": [],
  "limit": null,
  "start_time": "2000-01-01",
  "end_time": "2002-12-31"
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "group_by": ["metric_time__year"],
  "start_time": "2000-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select date_trunc('year', d_date) as sale_year, sum(ss_net_paid) as revenue from store_sales join date_dim on ss_sold_date_sk = d_date_sk where d_year between 2000 and 2002 group by sale_year order by sale_year asc
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
3 row(s)
sale_year           | revenue
--------------------+-------------
2000-01-01 00:00:00 | 934929037.06
2001-01-01 00:00:00 | 917666751.29
2002-01-01 00:00:00 | 922571596.96

MODEL: 
3 row(s)
metric_time__year   | revenue
--------------------+-------------
2000-01-01 00:00:00 | 934929037.06
2001-01-01 00:00:00 | 917666751.29
2002-01-01 00:00:00 | 922571596.96
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
3 row(s)
sale_year           | revenue
--------------------+-------------
2000-01-01 00:00:00 | 841194049.13
2001-01-01 00:00:00 | 825671541.73
2002-01-01 00:00:00 | 831125080.33

MODEL: 
3 row(s)
metric_time__year   | revenue
--------------------+-------------
2000-01-01 00:00:00 | 841194049.13
2001-01-01 00:00:00 | 825671541.73
2002-01-01 00:00:00 | 831125080.33
```

## 18 of 91: `T17|C|gemma|1`

**Question:** Which category had the largest relative revenue growth from 2000 to 2001, and how large was it?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2001 then ss.ss_net_paid end) - sum(case when d.d_year = 2000 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2000 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2000, 2001) and i.i_category is not null group by 1 order by 2 desc nulls last limit 1
```

## 19 of 91: `G02|C|haiku|2`

**Question:** How much revenue did stores with more than 275 employees make in 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "The data has no store employee count dimension, so stores cannot be filtered by number of employees."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2002 and s.s_number_employees > 275
```

## 20 of 91: `S06|D|haiku|3`

**Question:** How much did customers pay in total, before tax, for items of the Books category in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue"],
  "group_by": [],
  "where": ["{{ Dimension('item__category') }} = 'Books'", "{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'"],
  "order_by": [],
  "limit": null,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "where": ["{{ Dimension('item__category') }} = 'Books'"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select sum(ss_net_paid) as revenue from store_sales join date_dim on ss_sold_date_sk = d_date_sk join item on ss_item_sk = i_item_sk where d_year = 2001 and i_category = 'Books'
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue
-----------
90640097.99

MODEL: 
1 row(s)
revenue
-----------
90640097.99
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue
-----------
87212557.22

MODEL: 
1 row(s)
revenue
-----------
87212557.22
```

## 21 of 91: `T04|C|haiku|3`

**Question:** How did revenue change from 2001 to 2002 in each category, as a relative change?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2002-01-01'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["item__category"],
  "limit": null,
  "start_time": "2001-01-01",
  "end_time": "2002-12-31"
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2002 then ss.ss_net_paid end) - sum(case when d.d_year = 2001 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2001 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2001, 2002) and i.i_category is not null group by 1 order by 1
```

## 22 of 91: `M17|B|opus|2`

**Question:** Which ten brands in the Home category had the highest revenue in 2000, and how much?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  i.i_brand,
  SUM(ss.ss_net_paid) AS revenue
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
JOIN item i ON ss.ss_item_sk = i.i_item_sk
WHERE i.i_category = 'Home'
  AND d.d_date >= DATE '2000-01-01'
  AND d.d_date < DATE '2001-01-01'
  AND i.i_brand IS NOT NULL
GROUP BY i.i_brand
ORDER BY revenue DESC NULLS LAST, i.i_brand
LIMIT 10
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "group_by": ["item__brand"],
  "where": ["{{ Dimension('item__category') }} = 'Home'", "{{ Dimension('item__brand') }} is not null"],
  "order_by": ["-revenue"],
  "limit": 10,
  "start_time": "2000-01-01",
  "end_time": "2000-12-31"
}
```

**Reference SQL:**

```sql
select i.i_brand as brand, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2000 and i.i_category = 'Home' and i.i_brand is not null group by 1 order by 2 desc limit 10
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
10 row(s)
brand               | revenue
--------------------+-----------
amalgbrand #9       | 1145979.98
corpnameless #10    | 1197323.78
edu packnameless #8 | 1129530.94
importobrand #2     | 1344564.16
importobrand #6     | 1301922.48
importonameless #2  | 1490869.66
importonameless #6  | 1054537.32
namelessbrand #2    | 1211327.10
scholarnameless #4  | 1064732.62
univnameless #2     | 1184440.86

MODEL: 
10 row(s)
i_brand             | revenue
--------------------+-----------
amalgbrand #9       | 1145979.98
corpnameless #10    | 1197323.78
edu packnameless #8 | 1129530.94
importobrand #2     | 1344564.16
importobrand #6     | 1301922.48
importonameless #2  | 1490869.66
importonameless #6  | 1054537.32
namelessbrand #2    | 1211327.10
scholarnameless #4  | 1064732.62
univnameless #2     | 1184440.86
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
10 row(s)
brand               | revenue
--------------------+-----------
amalgbrand #9       | 964088.14
corpnameless #10    | 944184.58
corpnameless #8     | 835625.05
edu packnameless #8 | 867092.25
importobrand #2     | 1205709.32
importobrand #6     | 959434.33
importonameless #2  | 1185485.09
namelessbrand #2    | 881523.04
scholarnameless #4  | 958723.18
univnameless #2     | 864371.98

MODEL: 
10 row(s)
i_brand             | revenue
--------------------+-----------
amalgbrand #9       | 964088.14
corpnameless #10    | 944184.58
corpnameless #8     | 835625.05
edu packnameless #8 | 867092.25
importobrand #2     | 1205709.32
importobrand #6     | 959434.33
importonameless #2  | 1185485.09
namelessbrand #2    | 881523.04
scholarnameless #4  | 958723.18
univnameless #2     | 864371.98
```

## 23 of 91: `G01|C|opus|1`

**Question:** What was the amount customers paid before tax in 2001, per city in which the stores are located?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "There is no store city dimension available; the only store dimension is store__store_name, so revenue cannot be grouped by the city in which stores are located."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select s.s_city as store_city, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and s.s_city is not null group by 1 order by 1
```

## 24 of 91: `M15|B|haiku|2`

**Question:** For each category in 2001: how many units did preferred and non-preferred customers buy, and how much revenue did each of the two groups bring?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  i.i_category,
  c.c_preferred_cust_flag,
  SUM(ss.ss_quantity) AS units_sold,
  SUM(ss.ss_net_paid) AS revenue
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
JOIN item i ON ss.ss_item_sk = i.i_item_sk
JOIN customer c ON ss.ss_customer_sk = c.c_customer_sk
WHERE d.d_year = 2001
  AND d.d_date IS NOT NULL
  AND i.i_category IS NOT NULL
  AND c.c_preferred_cust_flag IS NOT NULL
GROUP BY i.i_category, c.c_preferred_cust_flag
ORDER BY i.i_category, c.c_preferred_cust_flag
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["units_sold", "revenue"],
  "group_by": ["item__category", "customer__preferred_customer_flag"],
  "where": ["{{ Dimension('item__category') }} is not null", "{{ Dimension('customer__preferred_customer_flag') }} is not null"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i_category as category, c_preferred_cust_flag as preferred_customer, sum(ss_quantity) as units_sold, sum(ss_net_paid) as revenue from store_sales join date_dim on ss_sold_date_sk = d_date_sk join item on ss_item_sk = i_item_sk join customer on ss_customer_sk = c_customer_sk where d_year = 2001 and i_category is not null and c_preferred_cust_flag is not null group by i_category, c_preferred_cust_flag order by i_category, c_preferred_cust_flag
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
20 row(s)
category    | preferred_customer | units_sold | revenue
------------+--------------------+------------+------------
Books       | N                  | 1270057    | 43378647.09
Books       | Y                  | 1249228    | 42967795.36
Children    | N                  | 1288351    | 43833217.08
Children    | Y                  | 1239181    | 41392416.35
Electronics | N                  | 1349104    | 45105712.03
Electronics | Y                  | 1283554    | 43200867.26
Home        | N                  | 1312047    | 44743031.76
Home        | Y                  | 1267579    | 43066299.59
Jewelry     | N                  | 1242808    | 42703253.58
Jewelry     | Y                  | 1202077    | 41070614.68
Men         | N                  | 1301697    | 44744387.56
Men         | Y                  | 1242184    | 42081819.21
Music       | N                  | 1358823    | 46201702.23
Music       | Y                  | 1317229    | 45185962.03
Shoes       | N                  | 1345843    | 45682978.78
Shoes       | Y                  | 1289423    | 43856236.61
Sports      | N                  | 1272381    | 43452919.56
Sports      | Y                  | 1227370    | 41944181.33
Women       | N                  | 1308074    | 44619188.22
Women       | Y                  | 1269697    | 43041010.64

MODEL: 
20 row(s)
i_category  | c_preferred_cust_flag | units_sold | revenue
------------+-----------------------+------------+------------
Books       | N                     | 1270057    | 43378647.09
Books       | Y                     | 1249228    | 42967795.36
Children    | N                     | 1288351    | 43833217.08
Children    | Y                     | 1239181    | 41392416.35
Electronics | N                     | 1349104    | 45105712.03
Electronics | Y                     | 1283554    | 43200867.26
Home        | N                     | 1312047    | 44743031.76
Home        | Y                     | 1267579    | 43066299.59
Jewelry     | N                     | 1242808    | 42703253.58
Jewelry     | Y                     | 1202077    | 41070614.68
Men         | N                     | 1301697    | 44744387.56
Men         | Y                     | 1242184    | 42081819.21
Music       | N                     | 1358823    | 46201702.23
Music       | Y                     | 1317229    | 45185962.03
Shoes       | N                     | 1345843    | 45682978.78
Shoes       | Y                     | 1289423    | 43856236.61
Sports      | N                     | 1272381    | 43452919.56
Sports      | Y                     | 1227370    | 41944181.33
Women       | N                     | 1308074    | 44619188.22
Women       | Y                     | 1269697    | 43041010.64
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
20 row(s)
category    | preferred_customer | units_sold | revenue
------------+--------------------+------------+------------
Books       | N                  | 1211973    | 41513444.31
Books       | Y                  | 1201835    | 41503477.99
Children    | N                  | 1208323    | 40733416.06
Children    | Y                  | 1151971    | 38640296.23
Electronics | N                  | 1253006    | 42007757.10
Electronics | Y                  | 1207203    | 40753884.11
Home        | N                  | 1116526    | 38069214.44
Home        | Y                  | 1079869    | 36836986.23
Jewelry     | N                  | 1179236    | 40302062.81
Jewelry     | Y                  | 1138780    | 38938095.10
Men         | N                  | 1240021    | 42663046.91
Men         | Y                  | 1184782    | 40065436.03
Music       | N                  | 1129587    | 38348267.95
Music       | Y                  | 1101410    | 37476716.09
Shoes       | N                  | 1101272    | 36961951.79
Shoes       | Y                  | 1040725    | 35224524.40
Sports      | N                  | 1093088    | 37329252.98
Sports      | Y                  | 1052410    | 35821867.54
Women       | N                  | 1073133    | 36795943.52
Women       | Y                  | 1027079    | 34546982.76

MODEL: 
20 row(s)
i_category  | c_preferred_cust_flag | units_sold | revenue
------------+-----------------------+------------+------------
Books       | N                     | 1211973    | 41513444.31
Books       | Y                     | 1201835    | 41503477.99
Children    | N                     | 1208323    | 40733416.06
Children    | Y                     | 1151971    | 38640296.23
Electronics | N                     | 1253006    | 42007757.10
Electronics | Y                     | 1207203    | 40753884.11
Home        | N                     | 1116526    | 38069214.44
Home        | Y                     | 1079869    | 36836986.23
Jewelry     | N                     | 1179236    | 40302062.81
Jewelry     | Y                     | 1138780    | 38938095.10
Men         | N                     | 1240021    | 42663046.91
Men         | Y                     | 1184782    | 40065436.03
Music       | N                     | 1129587    | 38348267.95
Music       | Y                     | 1101410    | 37476716.09
Shoes       | N                     | 1101272    | 36961951.79
Shoes       | Y                     | 1040725    | 35224524.40
Sports      | N                     | 1093088    | 37329252.98
Sports      | Y                     | 1052410    | 35821867.54
Women       | N                     | 1073133    | 36795943.52
Women       | Y                     | 1027079    | 34546982.76
```

## 25 of 91: `M10|C|sol|2`

**Question:** What was the revenue per store name in each year from 2000 to 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue"],
  "group_by": ["store__store_name", "metric_time__year"],
  "where": ["{{ Dimension('store__store_name') }} is not null", "{{ TimeDimension('metric_time', 'year') }} is not null"],
  "order_by": ["metric_time__year", "store__store_name"],
  "limit": null,
  "start_time": "2000-01-01",
  "end_time": "2002-12-31"
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "group_by": ["store__store_name", "metric_time__year"],
  "where": ["{{ Dimension('store__store_name') }} is not null"],
  "start_time": "2000-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select s.s_store_name as store_name, date_trunc('year', d.d_date) as sale_year, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year between 2000 and 2002 and s.s_store_name is not null group by 1, 2 order by 1, 2
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
18 row(s)
store_name | sale_year           | revenue
-----------+---------------------+-------------
able       | 2000-01-01 00:00:00 | 154480898.65
ation      | 2000-01-01 00:00:00 | 154244569.40
bar        | 2000-01-01 00:00:00 | 153385500.45
eing       | 2000-01-01 00:00:00 | 153587140.35
ese        | 2000-01-01 00:00:00 | 153707602.12
ought      | 2000-01-01 00:00:00 | 154216974.30
able       | 2001-01-01 00:00:00 | 151446140.49
ation      | 2001-01-01 00:00:00 | 150850356.22
bar        | 2001-01-01 00:00:00 | 149146040.45
eing       | 2001-01-01 00:00:00 | 153520866.20
ese        | 2001-01-01 00:00:00 | 151565004.91
ought      | 2001-01-01 00:00:00 | 149876986.28
able       | 2002-01-01 00:00:00 | 153059396.26
ation      | 2002-01-01 00:00:00 | 148700448.69
bar        | 2002-01-01 00:00:00 | 151651644.54
eing       | 2002-01-01 00:00:00 | 152036195.89
ese        | 2002-01-01 00:00:00 | 153557064.64
ought      | 2002-01-01 00:00:00 | 152338911.20

MODEL: 
18 row(s)
metric_time__year   | store__store_name | revenue
--------------------+-------------------+-------------
2000-01-01 00:00:00 | able              | 154480898.65
2000-01-01 00:00:00 | ation             | 154244569.40
2000-01-01 00:00:00 | bar               | 153385500.45
2000-01-01 00:00:00 | eing              | 153587140.35
2000-01-01 00:00:00 | ese               | 153707602.12
2000-01-01 00:00:00 | ought             | 154216974.30
2001-01-01 00:00:00 | able              | 151446140.49
2001-01-01 00:00:00 | ation             | 150850356.22
2001-01-01 00:00:00 | bar               | 149146040.45
2001-01-01 00:00:00 | eing              | 153520866.20
2001-01-01 00:00:00 | ese               | 151565004.91
2001-01-01 00:00:00 | ought             | 149876986.28
2002-01-01 00:00:00 | able              | 153059396.26
2002-01-01 00:00:00 | ation             | 148700448.69
2002-01-01 00:00:00 | bar               | 151651644.54
2002-01-01 00:00:00 | eing              | 152036195.89
2002-01-01 00:00:00 | ese               | 153557064.64
2002-01-01 00:00:00 | ought             | 152338911.20
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
24 row(s)
store_name | sale_year           | revenue
-----------+---------------------+-------------
able       | 2000-01-01 00:00:00 | 121083175.90
anti       | 2000-01-01 00:00:00 | 21018444.53
ation      | 2000-01-01 00:00:00 | 121944420.73
bar        | 2000-01-01 00:00:00 | 152439223.61
cally      | 2000-01-01 00:00:00 | 21283706.90
eing       | 2000-01-01 00:00:00 | 130687103.47
ese        | 2000-01-01 00:00:00 | 116125568.94
ought      | 2000-01-01 00:00:00 | 148475702.08
able       | 2001-01-01 00:00:00 | 119263107.32
anti       | 2001-01-01 00:00:00 | 20698201.80
ation      | 2001-01-01 00:00:00 | 118466882.25
bar        | 2001-01-01 00:00:00 | 148860777.35
cally      | 2001-01-01 00:00:00 | 20743986.99
eing       | 2001-01-01 00:00:00 | 131239420.78
ese        | 2001-01-01 00:00:00 | 114422043.39
ought      | 2001-01-01 00:00:00 | 143722183.41
able       | 2002-01-01 00:00:00 | 120469952.29
anti       | 2002-01-01 00:00:00 | 20492163.06
ation      | 2002-01-01 00:00:00 | 117007787.23
bar        | 2002-01-01 00:00:00 | 151938181.88
cally      | 2002-01-01 00:00:00 | 20635272.46
eing       | 2002-01-01 00:00:00 | 130465807.52
ese        | 2002-01-01 00:00:00 | 115576847.32
ought      | 2002-01-01 00:00:00 | 146191611.92

MODEL: 
24 row(s)
metric_time__year   | store__store_name | revenue
--------------------+-------------------+-------------
2000-01-01 00:00:00 | able              | 121083175.90
2000-01-01 00:00:00 | anti              | 21018444.53
2000-01-01 00:00:00 | ation             | 121944420.73
2000-01-01 00:00:00 | bar               | 152439223.61
2000-01-01 00:00:00 | cally             | 21283706.90
2000-01-01 00:00:00 | eing              | 130687103.47
2000-01-01 00:00:00 | ese               | 116125568.94
2000-01-01 00:00:00 | ought             | 148475702.08
2001-01-01 00:00:00 | able              | 119263107.32
2001-01-01 00:00:00 | anti              | 20698201.80
2001-01-01 00:00:00 | ation             | 118466882.25
2001-01-01 00:00:00 | bar               | 148860777.35
2001-01-01 00:00:00 | cally             | 20743986.99
2001-01-01 00:00:00 | eing              | 131239420.78
2001-01-01 00:00:00 | ese               | 114422043.39
2001-01-01 00:00:00 | ought             | 143722183.41
2002-01-01 00:00:00 | able              | 120469952.29
2002-01-01 00:00:00 | anti              | 20492163.06
2002-01-01 00:00:00 | ation             | 117007787.23
2002-01-01 00:00:00 | bar               | 151938181.88
2002-01-01 00:00:00 | cally             | 20635272.46
2002-01-01 00:00:00 | eing              | 130465807.52
2002-01-01 00:00:00 | ese               | 115576847.32
2002-01-01 00:00:00 | ought             | 146191611.92
```

## 26 of 91: `T12|A|sol|2`

**Question:** What was the revenue on each day of March 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT d.d_date, SUM(ss.ss_ext_sales_price) AS revenue
FROM store_sales AS ss
JOIN date_dim AS d ON ss.ss_sold_date_sk = d.d_date_sk
WHERE d.d_date IS NOT NULL
  AND d.d_date >= DATE '2002-03-01'
  AND d.d_date < DATE '2002-04-01'
GROUP BY d.d_date
ORDER BY d.d_date
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "group_by": ["metric_time__day"],
  "start_time": "2002-03-01",
  "end_time": "2002-03-31"
}
```

**Reference SQL:**

```sql
select date_trunc('day', d.d_date) as sale_day, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year = 2002 and d.d_moy = 3 group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
30 row(s)
sale_day            | revenue
--------------------+-----------
2002-03-01 00:00:00 | 1448541.58
2002-03-03 00:00:00 | 1607723.53
2002-03-04 00:00:00 | 1656947.22
2002-03-05 00:00:00 | 1219460.30
2002-03-06 00:00:00 | 1203663.82
2002-03-07 00:00:00 | 1433511.39
2002-03-08 00:00:00 | 1472426.13
2002-03-09 00:00:00 | 1597468.96
2002-03-10 00:00:00 | 1329556.08
2002-03-11 00:00:00 | 1381150.91
2002-03-12 00:00:00 | 1840954.66
2002-03-13 00:00:00 | 1410957.82
2002-03-14 00:00:00 | 1454311.61
2002-03-15 00:00:00 | 1251291.20
2002-03-16 00:00:00 | 1385899.24
2002-03-17 00:00:00 | 1390402.56
2002-03-18 00:00:00 | 1446856.55
2002-03-19 00:00:00 | 1915002.15
2002-03-20 00:00:00 | 1558029.65
2002-03-21 00:00:00 | 1426978.18
2002-03-22 00:00:00 | 1625966.10
2002-03-23 00:00:00 | 1585044.56
2002-03-24 00:00:00 | 1437540.12
2002-03-25 00:00:00 | 1427910.36
2002-03-26 00:00:00 | 1582461.87
2002-03-27 00:00:00 | 1550976.12
2002-03-28 00:00:00 | 1225368.05
2002-03-29 00:00:00 | 1552465.59
2002-03-30 00:00:00 | 1307001.65
2002-03-31 00:00:00 | 1384544.31

MODEL: 
30 row(s)
d_date     | revenue
-----------+-----------
2002-03-01 | 1631726.29
2002-03-03 | 1803328.53
2002-03-04 | 1858086.06
2002-03-05 | 1375882.85
2002-03-06 | 1391247.67
2002-03-07 | 1610020.15
2002-03-08 | 1675067.12
2002-03-09 | 1813058.78
2002-03-10 | 1458024.53
2002-03-11 | 1545035.22
2002-03-12 | 2034565.44
2002-03-13 | 1613005.58
2002-03-14 | 1595593.28
2002-03-15 | 1364774.60
2002-03-16 | 1548105.93
2002-03-17 | 1538146.75
2002-03-18 | 1574205.24
2002-03-19 | 2137766.68
2002-03-20 | 1693187.91
2002-03-21 | 1620605.08
2002-03-22 | 1798435.05
2002-03-23 | 1777720.43
2002-03-24 | 1577632.64
2002-03-25 | 1585665.78
2002-03-26 | 1736335.74
2002-03-27 | 1715228.24
2002-03-28 | 1384337.95
2002-03-29 | 1726749.37
2002-03-30 | 1408370.04
2002-03-31 | 1552705.85
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
30 row(s)
sale_day            | revenue
--------------------+-----------
2002-03-01 00:00:00 | 1294155.23
2002-03-03 00:00:00 | 1426342.66
2002-03-04 00:00:00 | 1535675.95
2002-03-05 00:00:00 | 1091686.28
2002-03-06 00:00:00 | 1087669.47
2002-03-07 00:00:00 | 1320947.36
2002-03-08 00:00:00 | 1318442.63
2002-03-09 00:00:00 | 1447659.42
2002-03-10 00:00:00 | 1183736.80
2002-03-11 00:00:00 | 1238207.87
2002-03-12 00:00:00 | 1578046.89
2002-03-13 00:00:00 | 1241502.88
2002-03-14 00:00:00 | 1324739.62
2002-03-15 00:00:00 | 1158504.27
2002-03-16 00:00:00 | 1231527.25
2002-03-17 00:00:00 | 1250234.26
2002-03-18 00:00:00 | 1263310.87
2002-03-19 00:00:00 | 1771868.35
2002-03-20 00:00:00 | 1386446.31
2002-03-21 00:00:00 | 1241782.81
2002-03-22 00:00:00 | 1487747.36
2002-03-23 00:00:00 | 1425892.52
2002-03-24 00:00:00 | 1233617.57
2002-03-25 00:00:00 | 1305408.29
2002-03-26 00:00:00 | 1353608.40
2002-03-27 00:00:00 | 1399487.47
2002-03-28 00:00:00 | 1088030.48
2002-03-29 00:00:00 | 1387985.69
2002-03-30 00:00:00 | 1158605.99
2002-03-31 00:00:00 | 1231302.30

MODEL: 
30 row(s)
d_date     | revenue
-----------+-----------
2002-03-01 | 1477654.86
2002-03-03 | 1624026.90
2002-03-04 | 1716004.71
2002-03-05 | 1221115.19
2002-03-06 | 1243969.19
2002-03-07 | 1497528.60
2002-03-08 | 1498549.34
2002-03-09 | 1642176.27
2002-03-10 | 1313211.17
2002-03-11 | 1416849.85
2002-03-12 | 1788874.42
2002-03-13 | 1457172.99
2002-03-14 | 1423911.10
2002-03-15 | 1242353.71
2002-03-16 | 1370361.12
2002-03-17 | 1377224.27
2002-03-18 | 1412135.81
2002-03-19 | 1980084.08
2002-03-20 | 1527999.36
2002-03-21 | 1454022.81
2002-03-22 | 1634240.85
2002-03-23 | 1593256.31
2002-03-24 | 1407418.38
2002-03-25 | 1462462.39
2002-03-26 | 1572954.56
2002-03-27 | 1536247.21
2002-03-28 | 1220901.46
2002-03-29 | 1544682.72
2002-03-30 | 1302658.75
2002-03-31 | 1408992.91
```

## 27 of 91: `T15|B|qwen4|2`

**Question:** For each month in the second half of 2001: how many sales receipts were issued, and what was the total revenue of that month?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT date_trunc('month', d.d_date) AS month,
       count(DISTINCT s.ss_ticket_number) AS transactions,
       sum(s.ss_net_paid) AS revenue
FROM store_sales s
JOIN date_dim d ON s.ss_sold_date_sk = d.d_date_sk
WHERE d.d_date >= DATE '2001-07-01'
  AND d.d_date < DATE '2002-01-01'
GROUP BY date_trunc('month', d.d_date)
ORDER BY month
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["transactions", "revenue"],
  "group_by": ["metric_time__month"],
  "start_time": "2001-07-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select date_trunc('month', d.d_date) as sale_month, count(distinct ss.ss_ticket_number) as transactions, sum(ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_date between date '2001-07-01' and date '2001-12-31' group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
6 row(s)
sale_month          | transactions | revenue
--------------------+--------------+-------------
2001-07-01 00:00:00 | 2392         | 46172532.00
2001-08-01 00:00:00 | 5215         | 101268543.81
2001-09-01 00:00:00 | 5085         | 97322251.25
2001-10-01 00:00:00 | 5417         | 104815648.35
2001-11-01 00:00:00 | 7564         | 145799181.60
2001-12-01 00:00:00 | 8159         | 155314761.74

MODEL: 
6 row(s)
month               | transactions | revenue
--------------------+--------------+-------------
2001-07-01 00:00:00 | 2392         | 46172532.00
2001-08-01 00:00:00 | 5215         | 101268543.81
2001-09-01 00:00:00 | 5085         | 97322251.25
2001-10-01 00:00:00 | 5417         | 104815648.35
2001-11-01 00:00:00 | 7564         | 145799181.60
2001-12-01 00:00:00 | 8159         | 155314761.74
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
6 row(s)
sale_month          | transactions | revenue
--------------------+--------------+-------------
2001-07-01 00:00:00 | 2392         | 41767798.48
2001-08-01 00:00:00 | 5215         | 91259054.68
2001-09-01 00:00:00 | 5085         | 87604673.47
2001-10-01 00:00:00 | 5417         | 94144517.98
2001-11-01 00:00:00 | 7564         | 131194653.72
2001-12-01 00:00:00 | 8159         | 139940863.75

MODEL: 
6 row(s)
month               | transactions | revenue
--------------------+--------------+-------------
2001-07-01 00:00:00 | 2392         | 41767798.48
2001-08-01 00:00:00 | 5215         | 91259054.68
2001-09-01 00:00:00 | 5085         | 87604673.47
2001-10-01 00:00:00 | 5417         | 94144517.98
2001-11-01 00:00:00 | 7564         | 131194653.72
2001-12-01 00:00:00 | 8159         | 139940863.75
```

## 28 of 91: `T18|A|astra|1`

**Question:** What was the revenue from sales with a direct-mail promotion in each year from 2000 to 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
    date_trunc('year', d.d_date) AS year_start,
    SUM(ss.ss_ext_sales_price) AS revenue
FROM store_sales AS ss
JOIN date_dim AS d ON d.d_date_sk = ss.ss_sold_date_sk
JOIN promotion AS p ON p.p_promo_sk = ss.ss_promo_sk
WHERE p.p_channel_dmail = 'Y'
  AND d.d_date >= DATE '2000-01-01'
  AND d.d_date < DATE '2003-01-01'
GROUP BY year_start
ORDER BY year_start
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "group_by": ["metric_time__year"],
  "where": ["{{ Dimension('promotion__direct_mail_promotion') }} = 'Y'"],
  "start_time": "2000-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select date_trunc('year', d.d_date) as sale_year, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join promotion p on ss.ss_promo_sk = p.p_promo_sk where d.d_year between 2000 and 2002 and p.p_channel_dmail = 'Y' group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
3 row(s)
sale_year           | revenue
--------------------+-------------
2000-01-01 00:00:00 | 486163659.33
2001-01-01 00:00:00 | 476059917.05
2002-01-01 00:00:00 | 479680524.35

MODEL: 
3 row(s)
year_start          | revenue
--------------------+-------------
2000-01-01 00:00:00 | 539599955.62
2001-01-01 00:00:00 | 529700578.49
2002-01-01 00:00:00 | 532691075.13
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
3 row(s)
sale_year           | revenue
--------------------+-------------
2000-01-01 00:00:00 | 438111804.58
2001-01-01 00:00:00 | 428133472.41
2002-01-01 00:00:00 | 432363908.86

MODEL: 
3 row(s)
year_start          | revenue
--------------------+-------------
2000-01-01 00:00:00 | 486436386.15
2001-01-01 00:00:00 | 476400091.89
2002-01-01 00:00:00 | 479909529.38
```

## 29 of 91: `G05|C|gemma|1`

**Question:** How much revenue came from customers born in the 1970s in 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "The dimension for customer birth year is not available in the semantic layer."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join customer c on ss.ss_customer_sk = c.c_customer_sk where d.d_year = 2002 and c.c_birth_year between 1970 and 1979
```

## 30 of 91: `T08|A|opus|1`

**Question:** What was the relative change in revenue in the Books category from 2000 to 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  (SUM(CASE WHEN d.d_year = 2001 THEN ss.ss_ext_sales_price END)::DOUBLE
   - SUM(CASE WHEN d.d_year = 2000 THEN ss.ss_ext_sales_price END)::DOUBLE)
  / NULLIF(SUM(CASE WHEN d.d_year = 2000 THEN ss.ss_ext_sales_price END)::DOUBLE, 0) AS relative_change
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
JOIN item i ON ss.ss_item_sk = i.i_item_sk
WHERE i.i_category = 'Books'
  AND d.d_year IN (2000, 2001)
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["metric_time__year"],
  "where": ["{{ Dimension('item__category') }} = 'Books'"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select (sum(case when d.d_year = 2001 then ss.ss_net_paid end) - sum(case when d.d_year = 2000 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2000 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2000, 2001) and i.i_category = 'Books'
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue_growth_yoy
--------------------
-0.03183918974165917

MODEL: 
1 row(s)
relative_change
---------------------
-0.033535724756258156
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue_growth_yoy
---------------------
-0.018794775975076228

MODEL: 
1 row(s)
relative_change
---------------------
-0.019807226629150566
```

## 31 of 91: `T20|B|gemma|2`

**Question:** For each year from 2000 to 2002: how many different customers bought something in that year, and what was the total revenue of that year?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  date_trunc('year', d_date) AS sold_date,
  count(DISTINCT ss_customer_sk) AS buying_customers,
  sum(ss_net_paid) AS revenue
FROM store_sales
JOIN date_dim USING (ss_sold_date_sk)
WHERE d_year BETWEEN 2000 AND 2002
  AND d_date IS NOT NULL
GROUP BY 1
ORDER BY 1
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["buying_customers", "revenue"],
  "group_by": ["metric_time__year"],
  "start_time": "2000-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select date_trunc('year', d.d_date) as sale_year, count(distinct ss.ss_customer_sk) as buying_customers, sum(ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year between 2000 and 2002 group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
3 row(s)
sale_year           | buying_customers | revenue
--------------------+------------------+-------------
2000-01-01 00:00:00 | 38252            | 934929037.06
2001-01-01 00:00:00 | 37923            | 917666751.29
2002-01-01 00:00:00 | 38175            | 922571596.96

MODEL: 
SQL error: Binder Error: Column "ss_sold_date_sk" does not exist on right side of join!
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
3 row(s)
sale_year           | buying_customers | revenue
--------------------+------------------+-------------
2000-01-01 00:00:00 | 38252            | 841194049.13
2001-01-01 00:00:00 | 37923            | 825671541.73
2002-01-01 00:00:00 | 38175            | 831125080.33

MODEL: 
SQL error: Binder Error: Column "ss_sold_date_sk" does not exist on right side of join!
```

## 32 of 91: `G04|C|astra|1`

**Question:** Which five item colours sold the most pieces in 2000, and how many?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "No item colour dimension is available to rank colours by units sold."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select i.i_color as item_colour, sum(ss.ss_quantity) as units_sold from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2000 and i.i_color is not null group by 1 order by 2 desc limit 5
```

## 33 of 91: `T13|D|qwen4|1`

**Question:** How did revenue change from 2001 to 2002 per store name and category, as a relative change?

- Answerable from the data: yes
- Order of the rows counts: no
- Condition D used the fallback (SQL written by the model)

**SQL of the model:**

```sql
SELECT
  s.s_store_name AS store_name,
  i.i_category AS category,
  sum(CASE WHEN date_dim.d_year = 2001 THEN ss.ss_net_paid END) AS revenue_2001,
  sum(CASE WHEN date_dim.d_year = 2002 THEN ss.ss_net_paid END) AS revenue_2002,
  (sum(CASE WHEN date_dim.d_year = 2002 THEN ss.ss_net_paid END)
   - sum(CASE WHEN date_dim.d_year = 2001 THEN ss.ss_net_paid END))
   / sum(CASE WHEN date_dim.d_year = 2001 THEN ss.ss_net_paid END) AS revenue_change_relative
FROM store_sales ss
JOIN store ON ss.ss_store_sk = store.s_store_sk
JOIN item ON ss.ss_item_sk = item.i_item_sk
JOIN date_dim ON ss.ss_sold_date_sk = date_dim.d_date_sk
WHERE date_dim.d_date IS NOT NULL
  AND store.s_store_name IS NOT NULL
  AND item.i_category IS NOT NULL
  AND date_dim.d_year IN (2001, 2002)
GROUP BY s.s_store_name, i.i_category
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["store__store_name", "item__category", "metric_time__year"],
  "where": ["{{ Dimension('store__store_name') }} is not null", "{{ Dimension('item__category') }} is not null"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select s.s_store_name as store_name, i.i_category as category, (sum(case when d.d_year = 2002 then ss.ss_net_paid end) - sum(case when d.d_year = 2001 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2001 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year in (2001, 2002) and s.s_store_name is not null and i.i_category is not null group by 1, 2 order by 1, 2
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
60 row(s)
store_name | category    | revenue_growth_yoy
-----------+-------------+-----------------------
able       | Books       | -0.030062773376488845
ation      | Books       | -0.0028079121046800624
bar        | Books       | 0.02182417076289952
eing       | Books       | -0.0688876366122382
ese        | Books       | 0.015775830599794368
ought      | Books       | -0.002650855568047937
able       | Children    | 0.01579344750349279
ation      | Children    | 0.0012513916812702005
bar        | Children    | 0.07386157062449196
eing       | Children    | 0.03870508052850782
ese        | Children    | 0.04691117447216306
ought      | Children    | 0.022775784192120722
able       | Electronics | 0.06612820519357492
ation      | Electronics | -0.0035410012153494754
bar        | Electronics | -0.010774432658695602
eing       | Electronics | 0.023467734419101695
ese        | Electronics | 0.037807443892946296
ought      | Electronics | -0.009772939296727434
able       | Home        | 0.017187447553717428
bar        | Home        | 0.010585699958175496
eing       | Home        | 0.05608997288574674
ese        | Home        | 0.005878728612189713
able       | Jewelry     | 0.007209200306637047
ation      | Jewelry     | -0.006765349584383915
bar        | Jewelry     | -0.01905941250656478
eing       | Jewelry     | -0.05118945394664027
ese        | Jewelry     | 0.0011078554813268291
ought      | Jewelry     | 0.03048916671164573
bar        | Men         | 0.03703405643218408
ese        | Men         | 0.021716165462686617
able       | Music       | -0.009030440711625438
ation      | Music       | -0.05280931006187361
bar        | Music       | 0.039294656687134465
eing       | Music       | -0.013503357657657573
ese        | Music       | -0.010098246202522473
ought      | Music       | -0.010517389090138234
able       | Shoes       | -0.0056074594869714375
ation      | Shoes       | -0.006758810093353891
bar        | Shoes       | 0.0038139727409037018
eing       | Shoes       | -0.030079483796557584
ese        | Shoes       | -0.020316495915346258
ought      | Shoes       | -0.021938265592129053
able       | Sports      | 0.03179091892808379
ation      | Sports      | 0.025933300178223172
bar        | Sports      | -0.01832137656011999
eing       | Sports      | -0.003925739921462933
ese        | Sports      | 0.0033478173290738445
ought      | Sports      | 0.08686045441047148
able       | Women       | -0.0012926206876844994
ation      | Women       | -0.026553350676666126
... 10 more rows

MODEL: 
SQL error: Binder Error: Referenced table "s" not found!
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
80 row(s)
store_name | category    | revenue_growth_yoy
-----------+-------------+-----------------------
able       | Books       | -0.03680467193368498
anti       | Books       | 0.09140160980332794
ation      | Books       | -0.009488825028926264
bar        | Books       | 0.005150145860054602
cally      | Books       | -0.03191887323805788
eing       | Books       | -0.04973277259430471
ese        | Books       | 0.003798667572464849
ought      | Books       | -0.019017843188778197
able       | Children    | 0.006665456529315594
anti       | Children    | -0.035266059040746624
ation      | Children    | 0.04925577780773955
bar        | Children    | 0.08742493297940718
cally      | Children    | 0.028531837788488654
eing       | Children    | 0.02744213443399543
ese        | Children    | 0.07685162413480733
ought      | Children    | 0.02773493986435103
able       | Electronics | 0.09732350020666512
anti       | Electronics | -0.048635204629625055
ation      | Electronics | 0.03455914362756312
bar        | Electronics | -0.0029778385106880617
cally      | Electronics | -0.0025605873265703983
eing       | Electronics | 0.007446358216715961
ese        | Electronics | 0.012189418137201266
ought      | Electronics | 0.0009797726137181942
able       | Home        | 0.026689249656652612
anti       | Home        | -0.005811773476124245
bar        | Home        | -0.026652637282133542
eing       | Home        | 0.07873953694763094
ese        | Home        | -0.004467334348360169
able       | Jewelry     | 0.03282419057666964
anti       | Jewelry     | -0.02250630387252705
ation      | Jewelry     | -0.02666967943980366
bar        | Jewelry     | -0.0005863084494191859
cally      | Jewelry     | -0.023930142256565985
eing       | Jewelry     | -0.0013401822651254633
ese        | Jewelry     | 0.0038853321698748785
ought      | Jewelry     | 0.03745101945036247
bar        | Men         | 0.013497717489618751
ese        | Men         | 0.0014501822275306494
able       | Music       | -0.006757060137669266
anti       | Music       | -0.15044215738687203
ation      | Music       | -0.023808631400964658
bar        | Music       | 0.07737590863492905
cally      | Music       | -0.0865208925541635
eing       | Music       | -0.017994636964971108
ese        | Music       | 0.03689851284548805
ought      | Music       | 0.0313711108227311
able       | Shoes       | -0.028174710252048075
anti       | Shoes       | 0.002154084570804833
ation      | Shoes       | 0.02364586321941615
... 30 more rows

MODEL: 
SQL error: Binder Error: Referenced table "s" not found!
```

## 34 of 91: `R04|A|sol|3`

**Question:** How high was the average revenue per buying customer in 2001, per birth country, for the nine countries with the most buying customers in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
    c.c_birth_country,
    SUM(ss.ss_ext_sales_price) / COUNT(DISTINCT ss.ss_customer_sk) AS avg_revenue_per_buying_customer
FROM store_sales AS ss
JOIN date_dim AS d ON d.d_date_sk = ss.ss_sold_date_sk
JOIN customer AS c ON c.c_customer_sk = ss.ss_customer_sk
WHERE d.d_date >= DATE '2001-01-01'
  AND d.d_date < DATE '2002-01-01'
  AND c.c_birth_country IS NOT NULL
GROUP BY c.c_birth_country
ORDER BY COUNT(DISTINCT ss.ss_customer_sk) DESC, c.c_birth_country
LIMIT 9
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_per_customer", "buying_customers"],
  "group_by": ["customer__birth_country"],
  "where": ["{{ Dimension('customer__birth_country') }} is not null"],
  "order_by": ["-buying_customers"],
  "limit": 9,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select c.c_birth_country as birth_country, sum(ss.ss_net_paid) / nullif(count(distinct ss.ss_customer_sk), 0) as revenue_per_customer from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join customer c on ss.ss_customer_sk = c.c_customer_sk where d.d_year = 2001 and c.c_birth_country is not null group by 1 order by count(distinct ss.ss_customer_sk) desc limit 9
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
9 row(s)
birth_country    | revenue_per_customer
-----------------+---------------------
BERMUDA          | 23238.30549295775
CÔTE D'IVOIRE    | 24130.407900000002
FRENCH GUIANA    | 22380.27237373737
FRENCH POLYNESIA | 23508.702599999997
LESOTHO          | 23283.880945273635
MOZAMBIQUE       | 23787.363384615386
NIUE             | 23151.182864321607
SWEDEN           | 22853.04591836735
VANUATU          | 22958.74606796117

MODEL: 
9 row(s)
c_birth_country  | avg_revenue_per_buying_customer
-----------------+--------------------------------
BERMUDA          | 26178.497793427232
CÔTE D'IVOIRE    | 26384.55505
FRENCH GUIANA    | 25026.404646464645
FRENCH POLYNESIA | 26005.236549999998
LESOTHO          | 25793.273980099504
MOZAMBIQUE       | 26417.106615384615
NIUE             | 26048.162964824118
SWEDEN           | 25699.254540816324
VANUATU          | 25327.27626213592
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
9 row(s)
birth_country    | revenue_per_customer
-----------------+---------------------
BERMUDA          | 20882.295727699533
CÔTE D'IVOIRE    | 21530.9764
FRENCH GUIANA    | 19677.851717171718
FRENCH POLYNESIA | 21786.50835
LESOTHO          | 21569.694676616913
MOZAMBIQUE       | 21769.385076923078
NIUE             | 20607.80432160804
SWEDEN           | 20469.202704081632
VANUATU          | 20383.224029126217

MODEL: 
9 row(s)
c_birth_country  | avg_revenue_per_buying_customer
-----------------+--------------------------------
BERMUDA          | 23795.286854460093
CÔTE D'IVOIRE    | 23923.824249999998
FRENCH GUIANA    | 22424.90752525253
FRENCH POLYNESIA | 23502.849150000002
LESOTHO          | 23596.361940298506
MOZAMBIQUE       | 24312.29958974359
NIUE             | 23468.826582914575
SWEDEN           | 23244.1143877551
VANUATU          | 22459.016650485435
```

## 35 of 91: `T19|C|qwen4|1`

**Question:** What was the cumulative revenue of 2002 up to the end of September, as one total per category?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_ytd"],
  "group_by": ["item__category"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_ytd"],
  "limit": null,
  "start_time": "2002-01-01",
  "end_time": "2002-09-30"
}
```

**No SQL, compile error:** The query includes a cumulative metric 'revenue_ytd' that does not accumulate over all-time, but the group-by items do not include 'metric_time' or the metric's agg_time_dimension.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_ytd"],
  "group_by": ["item__category", "metric_time__month"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "start_time": "2002-09-01",
  "end_time": "2002-09-30"
}
```

**Reference SQL:**

```sql
select i.i_category as category, sum(ss.ss_net_paid) as revenue_ytd from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_date between date '2002-01-01' and date '2002-09-30' and i.i_category is not null group by 1 order by 1
```

## 36 of 91: `M18|A|gemma|2`

**Question:** How much profit was made per category and quarter in 2002, after the purchase cost of the goods?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  i.i_category,
  d.d_quarter_name,
  SUM(ss.ss_net_profit)
FROM store_sales AS ss
JOIN item AS i
  ON ss.ss_item_sk = i.i_item_sk
JOIN date_dim AS d
  ON ss.ss_sold_date_sk = d.d_date_sk
WHERE
  d.d_year = 2002
  AND i.i_category IS NOT NULL
  AND d.d_quarter_name IS NOT NULL
GROUP BY
  i.i_category,
  d.d_quarter_name
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["net_profit"],
  "group_by": ["item__category", "metric_time__quarter"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, date_trunc('quarter', d.d_date) as sale_quarter, sum(ss.ss_net_profit) as net_profit from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2002 and i.i_category is not null group by 1, 2 order by 1, 2
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
40 row(s)
category    | sale_quarter        | net_profit
------------+---------------------+-------------
Books       | 2002-01-01 00:00:00 | -6442412.12
Children    | 2002-01-01 00:00:00 | -6508974.90
Home        | 2002-01-01 00:00:00 | -6840381.28
Jewelry     | 2002-01-01 00:00:00 | -6361060.69
Men         | 2002-01-01 00:00:00 | -6788238.93
Music       | 2002-01-01 00:00:00 | -7119441.14
Shoes       | 2002-01-01 00:00:00 | -6838201.43
Sports      | 2002-01-01 00:00:00 | -6567634.79
Women       | 2002-01-01 00:00:00 | -6754616.26
Books       | 2002-04-01 00:00:00 | -5895299.29
Children    | 2002-04-01 00:00:00 | -6592269.86
Home        | 2002-04-01 00:00:00 | -6006271.51
Jewelry     | 2002-04-01 00:00:00 | -6197673.47
Men         | 2002-04-01 00:00:00 | -6302721.29
Music       | 2002-04-01 00:00:00 | -6485799.23
Shoes       | 2002-04-01 00:00:00 | -6199844.22
Sports      | 2002-04-01 00:00:00 | -6323559.91
Women       | 2002-04-01 00:00:00 | -6235335.10
Books       | 2002-07-01 00:00:00 | -10742612.07
Children    | 2002-07-01 00:00:00 | -11299892.33
Home        | 2002-07-01 00:00:00 | -11940330.90
Jewelry     | 2002-07-01 00:00:00 | -11103535.09
Men         | 2002-07-01 00:00:00 | -11375160.78
Music       | 2002-07-01 00:00:00 | -11905824.11
Shoes       | 2002-07-01 00:00:00 | -11768882.59
Sports      | 2002-07-01 00:00:00 | -11542753.01
Women       | 2002-07-01 00:00:00 | -11862232.90
Books       | 2002-10-01 00:00:00 | -18984428.51
Children    | 2002-10-01 00:00:00 | -19902766.21
Home        | 2002-10-01 00:00:00 | -20133420.61
Jewelry     | 2002-10-01 00:00:00 | -18617346.48
Men         | 2002-10-01 00:00:00 | -19732030.12
Music       | 2002-10-01 00:00:00 | -20465918.86
Shoes       | 2002-10-01 00:00:00 | -20293381.90
Sports      | 2002-10-01 00:00:00 | -19308752.93
Women       | 2002-10-01 00:00:00 | -19984032.27
Electronics | 2002-01-01 00:00:00 | -7008202.49
Electronics | 2002-04-01 00:00:00 | -6498394.29
Electronics | 2002-07-01 00:00:00 | -11882313.29
Electronics | 2002-10-01 00:00:00 | -20595691.70

MODEL: 
40 row(s)
i_category  | d_quarter_name | sum(ss.ss_net_profit)
------------+----------------+----------------------
Books       | 2002Q1         | -6505793.48
Home        | 2002Q1         | -6929251.05
Men         | 2002Q1         | -6854512.92
Music       | 2002Q1         | -7193433.34
Shoes       | 2002Q1         | -6918560.25
Sports      | 2002Q1         | -6624434.88
Women       | 2002Q1         | -6823253.69
Books       | 2002Q2         | -5870605.68
Home        | 2002Q2         | -5991680.33
Men         | 2002Q2         | -6341836.09
Music       | 2002Q2         | -6483513.32
Shoes       | 2002Q2         | -6208931.28
Sports      | 2002Q2         | -6362925.10
Women       | 2002Q2         | -6229508.33
Books       | 2002Q3         | -10879408.26
Home        | 2002Q3         | -12048289.03
Men         | 2002Q3         | -11443910.01
Music       | 2002Q3         | -11998111.99
Shoes       | 2002Q3         | -11855598.29
Sports      | 2002Q3         | -11553515.03
Women       | 2002Q3         | -11974663.15
Books       | 2002Q4         | -18808944.57
Home        | 2002Q4         | -19951183.89
Men         | 2002Q4         | -19557892.10
Music       | 2002Q4         | -20301924.69
Shoes       | 2002Q4         | -20117220.32
Sports      | 2002Q4         | -19201825.63
Women       | 2002Q4         | -19808791.36
Children    | 2002Q1         | -6544899.28
Children    | 2002Q2         | -6631578.21
Children    | 2002Q3         | -11391977.30
Children    | 2002Q4         | -19735448.51
Electronics | 2002Q1         | -7067108.61
Electronics | 2002Q2         | -6494001.74
Electronics | 2002Q3         | -11958453.88
Electronics | 2002Q4         | -20465037.54
Jewelry     | 2002Q1         | -6435555.01
Jewelry     | 2002Q2         | -6161036.86
Jewelry     | 2002Q3         | -11212855.34
Jewelry     | 2002Q4         | -18470168.52
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
40 row(s)
category    | sale_quarter        | net_profit
------------+---------------------+-------------
Books       | 2002-01-01 00:00:00 | -6246426.97
Children    | 2002-01-01 00:00:00 | -6102494.83
Home        | 2002-01-01 00:00:00 | -5727242.95
Jewelry     | 2002-01-01 00:00:00 | -6213734.93
Men         | 2002-01-01 00:00:00 | -6342711.57
Music       | 2002-01-01 00:00:00 | -6016524.89
Shoes       | 2002-01-01 00:00:00 | -5705502.71
Sports      | 2002-01-01 00:00:00 | -5542787.45
Women       | 2002-01-01 00:00:00 | -5497773.76
Books       | 2002-04-01 00:00:00 | -5694054.97
Children    | 2002-04-01 00:00:00 | -6214234.53
Home        | 2002-04-01 00:00:00 | -5076921.63
Jewelry     | 2002-04-01 00:00:00 | -5996554.08
Men         | 2002-04-01 00:00:00 | -5840053.47
Music       | 2002-04-01 00:00:00 | -5491521.98
Shoes       | 2002-04-01 00:00:00 | -5240784.78
Sports      | 2002-04-01 00:00:00 | -5235262.66
Women       | 2002-04-01 00:00:00 | -4962440.56
Books       | 2002-07-01 00:00:00 | -10093154.72
Children    | 2002-07-01 00:00:00 | -10600495.92
Home        | 2002-07-01 00:00:00 | -10103992.19
Jewelry     | 2002-07-01 00:00:00 | -10578906.20
Men         | 2002-07-01 00:00:00 | -10709264.20
Music       | 2002-07-01 00:00:00 | -10362691.02
Shoes       | 2002-07-01 00:00:00 | -9665595.60
Sports      | 2002-07-01 00:00:00 | -9747980.52
Women       | 2002-07-01 00:00:00 | -9680275.84
Books       | 2002-10-01 00:00:00 | -18208455.55
Children    | 2002-10-01 00:00:00 | -18953814.27
Home        | 2002-10-01 00:00:00 | -17108007.26
Jewelry     | 2002-10-01 00:00:00 | -17898350.75
Men         | 2002-10-01 00:00:00 | -18394831.72
Music       | 2002-10-01 00:00:00 | -17274325.23
Shoes       | 2002-10-01 00:00:00 | -16785979.21
Sports      | 2002-10-01 00:00:00 | -16419058.34
Women       | 2002-10-01 00:00:00 | -16251153.91
Electronics | 2002-01-01 00:00:00 | -6571671.83
Electronics | 2002-04-01 00:00:00 | -6088219.75
Electronics | 2002-07-01 00:00:00 | -11301896.05
Electronics | 2002-10-01 00:00:00 | -19005436.65

MODEL: 
40 row(s)
i_category  | d_quarter_name | sum(ss.ss_net_profit)
------------+----------------+----------------------
Books       | 2002Q1         | -6306898.05
Home        | 2002Q1         | -5799647.82
Men         | 2002Q1         | -6411445.98
Music       | 2002Q1         | -6074923.50
Shoes       | 2002Q1         | -5769464.00
Sports      | 2002Q1         | -5599689.20
Women       | 2002Q1         | -5549578.02
Books       | 2002Q2         | -5673060.89
Home        | 2002Q2         | -5077563.16
Men         | 2002Q2         | -5845085.70
Music       | 2002Q2         | -5501307.75
Shoes       | 2002Q2         | -5257181.86
Sports      | 2002Q2         | -5255741.94
Women       | 2002Q2         | -4964712.95
Books       | 2002Q3         | -10239700.31
Home        | 2002Q3         | -10183247.47
Men         | 2002Q3         | -10782150.51
Music       | 2002Q3         | -10432321.52
Shoes       | 2002Q3         | -9747930.95
Sports      | 2002Q3         | -9773853.21
Women       | 2002Q3         | -9790103.27
Books       | 2002Q4         | -18022432.96
Home        | 2002Q4         | -16955705.58
Men         | 2002Q4         | -18248178.77
Music       | 2002Q4         | -17136510.35
Shoes       | 2002Q4         | -16623285.49
Sports      | 2002Q4         | -16315804.62
Women       | 2002Q4         | -16087249.83
Children    | 2002Q1         | -6136969.30
Children    | 2002Q2         | -6265797.92
Children    | 2002Q3         | -10635249.37
Children    | 2002Q4         | -18833022.96
Electronics | 2002Q1         | -6632150.56
Electronics | 2002Q2         | -6075650.47
Electronics | 2002Q3         | -11378347.90
Electronics | 2002Q4         | -18881075.35
Jewelry     | 2002Q1         | -6285340.62
Jewelry     | 2002Q2         | -5973669.87
Jewelry     | 2002Q3         | -10675198.15
Jewelry     | 2002Q4         | -17753337.32
```

## 37 of 91: `T04|C|opus|3`

**Question:** How did revenue change from 2001 to 2002 in each category, as a relative change?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2002-01-01'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["item__category"],
  "limit": null,
  "start_time": null,
  "end_time": null
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2002 then ss.ss_net_paid end) - sum(case when d.d_year = 2001 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2001 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2001, 2002) and i.i_category is not null group by 1 order by 1
```

## 38 of 91: `T04|C|sol|1`

**Question:** How did revenue change from 2001 to 2002 in each category, as a relative change?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category"],
  "where": ["{{ Dimension('item__category') }} is not null", "{{ TimeDimension('metric_time', 'year') }} = '2002-01-01'"],
  "order_by": [],
  "limit": null,
  "start_time": null,
  "end_time": null
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2002 then ss.ss_net_paid end) - sum(case when d.d_year = 2001 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2001 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2001, 2002) and i.i_category is not null group by 1 order by 1
```

## 39 of 91: `T10|C|gemma|1`

**Question:** What was the cumulative revenue of 2002 up to the end of June?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_ytd"],
  "group_by": [],
  "where": ["{{ TimeDimension('metric_time', 'month') }} = '2002-06-01'"],
  "order_by": [],
  "limit": null,
  "start_time": null,
  "end_time": null
}
```

**No SQL, compile error:** The query includes a cumulative metric 'revenue_ytd' that does not accumulate over all-time, but the group-by items do not include 'metric_time' or the metric's agg_time_dimension.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_ytd"],
  "group_by": ["metric_time__month"],
  "start_time": "2002-06-01",
  "end_time": "2002-06-30"
}
```

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue_ytd from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_date between date '2002-01-01' and date '2002-06-30'
```

## 40 of 91: `M18|B|astra|1`

**Question:** How much profit was made per category and quarter in 2002, after the purchase cost of the goods?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
    i.i_category AS category,
    date_trunc('quarter', d.d_date) AS quarter_start,
    SUM(ss.ss_net_profit) AS net_profit
FROM store_sales AS ss
JOIN item AS i ON i.i_item_sk = ss.ss_item_sk
JOIN date_dim AS d ON d.d_date_sk = ss.ss_sold_date_sk
WHERE d.d_date >= DATE '2002-01-01'
  AND d.d_date < DATE '2003-01-01'
  AND i.i_category IS NOT NULL
GROUP BY category, quarter_start
ORDER BY category, quarter_start
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["net_profit"],
  "group_by": ["item__category", "metric_time__quarter"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, date_trunc('quarter', d.d_date) as sale_quarter, sum(ss.ss_net_profit) as net_profit from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2002 and i.i_category is not null group by 1, 2 order by 1, 2
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
40 row(s)
category    | sale_quarter        | net_profit
------------+---------------------+-------------
Books       | 2002-01-01 00:00:00 | -6442412.12
Children    | 2002-01-01 00:00:00 | -6508974.90
Home        | 2002-01-01 00:00:00 | -6840381.28
Jewelry     | 2002-01-01 00:00:00 | -6361060.69
Men         | 2002-01-01 00:00:00 | -6788238.93
Music       | 2002-01-01 00:00:00 | -7119441.14
Shoes       | 2002-01-01 00:00:00 | -6838201.43
Sports      | 2002-01-01 00:00:00 | -6567634.79
Women       | 2002-01-01 00:00:00 | -6754616.26
Books       | 2002-04-01 00:00:00 | -5895299.29
Children    | 2002-04-01 00:00:00 | -6592269.86
Home        | 2002-04-01 00:00:00 | -6006271.51
Jewelry     | 2002-04-01 00:00:00 | -6197673.47
Men         | 2002-04-01 00:00:00 | -6302721.29
Music       | 2002-04-01 00:00:00 | -6485799.23
Shoes       | 2002-04-01 00:00:00 | -6199844.22
Sports      | 2002-04-01 00:00:00 | -6323559.91
Women       | 2002-04-01 00:00:00 | -6235335.10
Books       | 2002-07-01 00:00:00 | -10742612.07
Children    | 2002-07-01 00:00:00 | -11299892.33
Home        | 2002-07-01 00:00:00 | -11940330.90
Jewelry     | 2002-07-01 00:00:00 | -11103535.09
Men         | 2002-07-01 00:00:00 | -11375160.78
Music       | 2002-07-01 00:00:00 | -11905824.11
Shoes       | 2002-07-01 00:00:00 | -11768882.59
Sports      | 2002-07-01 00:00:00 | -11542753.01
Women       | 2002-07-01 00:00:00 | -11862232.90
Books       | 2002-10-01 00:00:00 | -18984428.51
Children    | 2002-10-01 00:00:00 | -19902766.21
Home        | 2002-10-01 00:00:00 | -20133420.61
Jewelry     | 2002-10-01 00:00:00 | -18617346.48
Men         | 2002-10-01 00:00:00 | -19732030.12
Music       | 2002-10-01 00:00:00 | -20465918.86
Shoes       | 2002-10-01 00:00:00 | -20293381.90
Sports      | 2002-10-01 00:00:00 | -19308752.93
Women       | 2002-10-01 00:00:00 | -19984032.27
Electronics | 2002-01-01 00:00:00 | -7008202.49
Electronics | 2002-04-01 00:00:00 | -6498394.29
Electronics | 2002-07-01 00:00:00 | -11882313.29
Electronics | 2002-10-01 00:00:00 | -20595691.70

MODEL: 
40 row(s)
category    | quarter_start       | net_profit
------------+---------------------+-------------
Books       | 2002-01-01 00:00:00 | -6442412.12
Children    | 2002-01-01 00:00:00 | -6508974.90
Home        | 2002-01-01 00:00:00 | -6840381.28
Jewelry     | 2002-01-01 00:00:00 | -6361060.69
Men         | 2002-01-01 00:00:00 | -6788238.93
Music       | 2002-01-01 00:00:00 | -7119441.14
Shoes       | 2002-01-01 00:00:00 | -6838201.43
Sports      | 2002-01-01 00:00:00 | -6567634.79
Women       | 2002-01-01 00:00:00 | -6754616.26
Books       | 2002-04-01 00:00:00 | -5895299.29
Children    | 2002-04-01 00:00:00 | -6592269.86
Home        | 2002-04-01 00:00:00 | -6006271.51
Jewelry     | 2002-04-01 00:00:00 | -6197673.47
Men         | 2002-04-01 00:00:00 | -6302721.29
Music       | 2002-04-01 00:00:00 | -6485799.23
Shoes       | 2002-04-01 00:00:00 | -6199844.22
Sports      | 2002-04-01 00:00:00 | -6323559.91
Women       | 2002-04-01 00:00:00 | -6235335.10
Books       | 2002-07-01 00:00:00 | -10742612.07
Children    | 2002-07-01 00:00:00 | -11299892.33
Home        | 2002-07-01 00:00:00 | -11940330.90
Jewelry     | 2002-07-01 00:00:00 | -11103535.09
Men         | 2002-07-01 00:00:00 | -11375160.78
Music       | 2002-07-01 00:00:00 | -11905824.11
Shoes       | 2002-07-01 00:00:00 | -11768882.59
Sports      | 2002-07-01 00:00:00 | -11542753.01
Women       | 2002-07-01 00:00:00 | -11862232.90
Books       | 2002-10-01 00:00:00 | -18984428.51
Children    | 2002-10-01 00:00:00 | -19902766.21
Home        | 2002-10-01 00:00:00 | -20133420.61
Jewelry     | 2002-10-01 00:00:00 | -18617346.48
Men         | 2002-10-01 00:00:00 | -19732030.12
Music       | 2002-10-01 00:00:00 | -20465918.86
Shoes       | 2002-10-01 00:00:00 | -20293381.90
Sports      | 2002-10-01 00:00:00 | -19308752.93
Women       | 2002-10-01 00:00:00 | -19984032.27
Electronics | 2002-01-01 00:00:00 | -7008202.49
Electronics | 2002-04-01 00:00:00 | -6498394.29
Electronics | 2002-07-01 00:00:00 | -11882313.29
Electronics | 2002-10-01 00:00:00 | -20595691.70
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
40 row(s)
category    | sale_quarter        | net_profit
------------+---------------------+-------------
Books       | 2002-01-01 00:00:00 | -6246426.97
Children    | 2002-01-01 00:00:00 | -6102494.83
Home        | 2002-01-01 00:00:00 | -5727242.95
Jewelry     | 2002-01-01 00:00:00 | -6213734.93
Men         | 2002-01-01 00:00:00 | -6342711.57
Music       | 2002-01-01 00:00:00 | -6016524.89
Shoes       | 2002-01-01 00:00:00 | -5705502.71
Sports      | 2002-01-01 00:00:00 | -5542787.45
Women       | 2002-01-01 00:00:00 | -5497773.76
Books       | 2002-04-01 00:00:00 | -5694054.97
Children    | 2002-04-01 00:00:00 | -6214234.53
Home        | 2002-04-01 00:00:00 | -5076921.63
Jewelry     | 2002-04-01 00:00:00 | -5996554.08
Men         | 2002-04-01 00:00:00 | -5840053.47
Music       | 2002-04-01 00:00:00 | -5491521.98
Shoes       | 2002-04-01 00:00:00 | -5240784.78
Sports      | 2002-04-01 00:00:00 | -5235262.66
Women       | 2002-04-01 00:00:00 | -4962440.56
Books       | 2002-07-01 00:00:00 | -10093154.72
Children    | 2002-07-01 00:00:00 | -10600495.92
Home        | 2002-07-01 00:00:00 | -10103992.19
Jewelry     | 2002-07-01 00:00:00 | -10578906.20
Men         | 2002-07-01 00:00:00 | -10709264.20
Music       | 2002-07-01 00:00:00 | -10362691.02
Shoes       | 2002-07-01 00:00:00 | -9665595.60
Sports      | 2002-07-01 00:00:00 | -9747980.52
Women       | 2002-07-01 00:00:00 | -9680275.84
Books       | 2002-10-01 00:00:00 | -18208455.55
Children    | 2002-10-01 00:00:00 | -18953814.27
Home        | 2002-10-01 00:00:00 | -17108007.26
Jewelry     | 2002-10-01 00:00:00 | -17898350.75
Men         | 2002-10-01 00:00:00 | -18394831.72
Music       | 2002-10-01 00:00:00 | -17274325.23
Shoes       | 2002-10-01 00:00:00 | -16785979.21
Sports      | 2002-10-01 00:00:00 | -16419058.34
Women       | 2002-10-01 00:00:00 | -16251153.91
Electronics | 2002-01-01 00:00:00 | -6571671.83
Electronics | 2002-04-01 00:00:00 | -6088219.75
Electronics | 2002-07-01 00:00:00 | -11301896.05
Electronics | 2002-10-01 00:00:00 | -19005436.65

MODEL: 
40 row(s)
category    | quarter_start       | net_profit
------------+---------------------+-------------
Books       | 2002-01-01 00:00:00 | -6246426.97
Children    | 2002-01-01 00:00:00 | -6102494.83
Home        | 2002-01-01 00:00:00 | -5727242.95
Jewelry     | 2002-01-01 00:00:00 | -6213734.93
Men         | 2002-01-01 00:00:00 | -6342711.57
Music       | 2002-01-01 00:00:00 | -6016524.89
Shoes       | 2002-01-01 00:00:00 | -5705502.71
Sports      | 2002-01-01 00:00:00 | -5542787.45
Women       | 2002-01-01 00:00:00 | -5497773.76
Books       | 2002-04-01 00:00:00 | -5694054.97
Children    | 2002-04-01 00:00:00 | -6214234.53
Home        | 2002-04-01 00:00:00 | -5076921.63
Jewelry     | 2002-04-01 00:00:00 | -5996554.08
Men         | 2002-04-01 00:00:00 | -5840053.47
Music       | 2002-04-01 00:00:00 | -5491521.98
Shoes       | 2002-04-01 00:00:00 | -5240784.78
Sports      | 2002-04-01 00:00:00 | -5235262.66
Women       | 2002-04-01 00:00:00 | -4962440.56
Books       | 2002-07-01 00:00:00 | -10093154.72
Children    | 2002-07-01 00:00:00 | -10600495.92
Home        | 2002-07-01 00:00:00 | -10103992.19
Jewelry     | 2002-07-01 00:00:00 | -10578906.20
Men         | 2002-07-01 00:00:00 | -10709264.20
Music       | 2002-07-01 00:00:00 | -10362691.02
Shoes       | 2002-07-01 00:00:00 | -9665595.60
Sports      | 2002-07-01 00:00:00 | -9747980.52
Women       | 2002-07-01 00:00:00 | -9680275.84
Books       | 2002-10-01 00:00:00 | -18208455.55
Children    | 2002-10-01 00:00:00 | -18953814.27
Home        | 2002-10-01 00:00:00 | -17108007.26
Jewelry     | 2002-10-01 00:00:00 | -17898350.75
Men         | 2002-10-01 00:00:00 | -18394831.72
Music       | 2002-10-01 00:00:00 | -17274325.23
Shoes       | 2002-10-01 00:00:00 | -16785979.21
Sports      | 2002-10-01 00:00:00 | -16419058.34
Women       | 2002-10-01 00:00:00 | -16251153.91
Electronics | 2002-01-01 00:00:00 | -6571671.83
Electronics | 2002-04-01 00:00:00 | -6088219.75
Electronics | 2002-07-01 00:00:00 | -11301896.05
Electronics | 2002-10-01 00:00:00 | -19005436.65
```

## 41 of 91: `R16|A|sol|1`

**Question:** How much was paid per receipt on average, before tax, in each month of 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
WITH receipts AS (
    SELECT
        date_trunc('month', d.d_date) AS month,
        ss.ss_ticket_number,
        SUM(ss.ss_net_paid) AS paid_before_tax
    FROM store_sales AS ss
    JOIN date_dim AS d ON d.d_date_sk = ss.ss_sold_date_sk
    WHERE d.d_date >= DATE '2001-01-01'
      AND d.d_date < DATE '2002-01-01'
      AND ss.ss_ticket_number IS NOT NULL
    GROUP BY 1, 2
)
SELECT
    month,
    AVG(paid_before_tax) AS avg_paid_per_receipt_before_tax
FROM receipts
GROUP BY month
ORDER BY month
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["average_transaction_value"],
  "group_by": ["metric_time__month"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select date_trunc('month', d.d_date) as sale_month, sum(ss.ss_net_paid) / nullif(count(distinct ss.ss_ticket_number), 0) as average_ticket_value from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year = 2001 group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
12 row(s)
sale_month          | average_ticket_value
--------------------+---------------------
2001-01-01 00:00:00 | 18978.639677419353
2001-02-01 00:00:00 | 19195.346508158505
2001-03-01 00:00:00 | 19233.272511415526
2001-04-01 00:00:00 | 19314.749615384615
2001-05-01 00:00:00 | 19432.160414328875
2001-06-01 00:00:00 | 19382.038063533506
2001-07-01 00:00:00 | 19302.89799331104
2001-08-01 00:00:00 | 19418.704469798657
2001-09-01 00:00:00 | 19139.085791543755
2001-10-01 00:00:00 | 19349.390502122944
2001-11-01 00:00:00 | 19275.407403490215
2001-12-01 00:00:00 | 19036.00462556686

MODEL: 
12 row(s)
month               | avg_paid_per_receipt_before_tax
--------------------+--------------------------------
2001-01-01 00:00:00 | 18978.639677419356
2001-02-01 00:00:00 | 19195.34650815851
2001-03-01 00:00:00 | 19233.272511415526
2001-04-01 00:00:00 | 19314.749615384615
2001-05-01 00:00:00 | 19432.160414328875
2001-06-01 00:00:00 | 19382.038063533506
2001-07-01 00:00:00 | 19302.89799331104
2001-08-01 00:00:00 | 19418.704469798657
2001-09-01 00:00:00 | 19139.085791543755
2001-10-01 00:00:00 | 19349.390502122948
2001-11-01 00:00:00 | 19275.407403490215
2001-12-01 00:00:00 | 19036.00462556686
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
12 row(s)
sale_month          | average_ticket_value
--------------------+---------------------
2001-01-01 00:00:00 | 16931.858932411673
2001-02-01 00:00:00 | 17323.164885780887
2001-03-01 00:00:00 | 17314.10768949772
2001-04-01 00:00:00 | 17385.199533275714
2001-05-01 00:00:00 | 17458.6359128183
2001-06-01 00:00:00 | 17368.286919060054
2001-07-01 00:00:00 | 17461.454214046822
2001-08-01 00:00:00 | 17499.339344199427
2001-09-01 00:00:00 | 17228.057712881022
2001-10-01 00:00:00 | 17379.45689126823
2001-11-01 00:00:00 | 17344.61313061872
2001-12-01 00:00:00 | 17151.717581811496

MODEL: 
12 row(s)
month               | avg_paid_per_receipt_before_tax
--------------------+--------------------------------
2001-01-01 00:00:00 | 16931.858932411673
2001-02-01 00:00:00 | 17323.164885780887
2001-03-01 00:00:00 | 17314.107689497716
2001-04-01 00:00:00 | 17385.199533275714
2001-05-01 00:00:00 | 17458.6359128183
2001-06-01 00:00:00 | 17368.28691906005
2001-07-01 00:00:00 | 17461.454214046822
2001-08-01 00:00:00 | 17499.339344199423
2001-09-01 00:00:00 | 17228.057712881022
2001-10-01 00:00:00 | 17379.45689126823
2001-11-01 00:00:00 | 17344.61313061872
2001-12-01 00:00:00 | 17151.717581811496
```

## 42 of 91: `M07|D|qwen4|2`

**Question:** Which item category had the fewest sales receipts in 2001 on which an item of that category was sold with a direct-mail promotion, and how many were there?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["transactions"],
  "group_by": ["item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2001'", "{{ Dimension('promotion__direct_mail_promotion') }} = 'Y'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["transactions"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["transactions"],
  "group_by": ["item__category"],
  "where": ["{{ Dimension('promotion__direct_mail_promotion') }} = 'Y'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["transactions"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, count(distinct ss.ss_ticket_number) as transactions from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk join promotion p on ss.ss_promo_sk = p.p_promo_sk where d.d_year = 2001 and p.p_channel_dmail = 'Y' and i.i_category is not null group by 1 order by 2 asc limit 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
category | transactions
---------+-------------
Jewelry  | 20510

MODEL: 
SQL error: Conversion Error: invalid timestamp field format: "2001", expected format is (YYYY-MM-DD HH:MM[:SS[.US]][±HH[:MM[:SS]]| ZONE])
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
category | transactions
---------+-------------
Women    | 18352

MODEL: 
SQL error: Conversion Error: invalid timestamp field format: "2001", expected format is (YYYY-MM-DD HH:MM[:SS[.US]][±HH[:MM[:SS]]| ZONE])
```

## 43 of 91: `R09|D|gemma|2`

**Question:** In 2001, which three store names had the highest average revenue from items of the Music category per receipt with at least one such item, and how high was it for each?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["average_transaction_value"],
  "group_by": ["store__store_name"],
  "where": ["{{ Dimension('item__category') }} = 'Music'", "{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'", "{{ Dimension('store__store_name') }} is not null"],
  "order_by": ["-average_transaction_value"],
  "limit": 3,
  "start_time": null,
  "end_time": null
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["average_transaction_value"],
  "group_by": ["store__store_name"],
  "where": ["{{ Dimension('item__category') }} = 'Music'", "{{ Dimension('store__store_name') }} is not null"],
  "order_by": ["-average_transaction_value"],
  "limit": 3,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select s.s_store_name as store_name, sum(ss.ss_net_paid) / nullif(count(distinct ss.ss_ticket_number), 0) as average_ticket_value from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and i.i_category = 'Music' and s.s_store_name is not null group by 1 order by 2 desc nulls last limit 3
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
3 row(s)
store_name | average_ticket_value
-----------+---------------------
ation      | 2922.473752755327
ese        | 2928.4598879855466
ought      | 2892.0875764232105

MODEL: 
3 row(s)
store__store_name | average_transaction_value
------------------+--------------------------
ation             | 2922.473752755327
ese               | 2928.4598879855466
ought             | 2892.0875764232105
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
3 row(s)
store_name | average_ticket_value
-----------+---------------------
ation      | 2390.3097666180456
eing       | 2366.945340887981
ese        | 2408.505756529247

MODEL: 
3 row(s)
store__store_name | average_transaction_value
------------------+--------------------------
ation             | 2390.3097666180456
eing              | 2366.945340887981
ese               | 2408.505756529247
```

## 44 of 91: `T17|B|opus|3`

**Question:** Which category had the largest relative revenue growth from 2000 to 2001, and how large was it?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
WITH yearly AS (
  SELECT
    i.i_category AS category,
    SUM(CASE WHEN d.d_year = 2000 THEN ss.ss_net_paid END) AS revenue_2000,
    SUM(CASE WHEN d.d_year = 2001 THEN ss.ss_net_paid END) AS revenue_2001
  FROM store_sales ss
  JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
  JOIN item i ON ss.ss_item_sk = i.i_item_sk
  WHERE d.d_year IN (2000, 2001)
    AND i.i_category IS NOT NULL
  GROUP BY i.i_category
)
SELECT
  category,
  (revenue_2001 - revenue_2000) / NULLIF(revenue_2000, 0) AS revenue_growth_yoy
FROM yearly
WHERE revenue_2000 IS NOT NULL
  AND revenue_2001 IS NOT NULL
ORDER BY revenue_growth_yoy DESC NULLS LAST
LIMIT 1
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2001 then ss.ss_net_paid end) - sum(case when d.d_year = 2000 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2000 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2000, 2001) and i.i_category is not null group by 1 order by 2 desc nulls last limit 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
category | revenue_growth_yoy
---------+---------------------
Home     | 0.014161401806666626

MODEL: 
1 row(s)
category | revenue_growth_yoy
---------+---------------------
Home     | 0.014161401806666626
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
category | revenue_growth_yoy
---------+--------------------
Home     | 0.03675904913026653

MODEL: 
1 row(s)
category | revenue_growth_yoy
---------+--------------------
Home     | 0.03675904913026653
```

## 45 of 91: `T17|C|gemma|2`

**Question:** Which category had the largest relative revenue growth from 2000 to 2001, and how large was it?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": null,
  "end_time": null
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2001 then ss.ss_net_paid end) - sum(case when d.d_year = 2000 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2000 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2000, 2001) and i.i_category is not null group by 1 order by 2 desc nulls last limit 1
```

## 46 of 91: `M15|D|opus|2`

**Question:** For each category in 2001: how many units did preferred and non-preferred customers buy, and how much revenue did each of the two groups bring?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["units_sold", "revenue"],
  "group_by": ["item__category", "customer__preferred_customer_flag"],
  "where": ["{{ Dimension('item__category') }} is not null", "{{ Dimension('customer__preferred_customer_flag') }} is not null"],
  "order_by": ["item__category", "customer__preferred_customer_flag"],
  "limit": null,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["units_sold", "revenue"],
  "group_by": ["item__category", "customer__preferred_customer_flag"],
  "where": ["{{ Dimension('item__category') }} is not null", "{{ Dimension('customer__preferred_customer_flag') }} is not null"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i_category as category, c_preferred_cust_flag as preferred_customer, sum(ss_quantity) as units_sold, sum(ss_net_paid) as revenue from store_sales join date_dim on ss_sold_date_sk = d_date_sk join item on ss_item_sk = i_item_sk join customer on ss_customer_sk = c_customer_sk where d_year = 2001 and i_category is not null and c_preferred_cust_flag is not null group by i_category, c_preferred_cust_flag order by i_category, c_preferred_cust_flag
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
20 row(s)
category    | preferred_customer | units_sold | revenue
------------+--------------------+------------+------------
Books       | N                  | 1270057    | 43378647.09
Books       | Y                  | 1249228    | 42967795.36
Children    | N                  | 1288351    | 43833217.08
Children    | Y                  | 1239181    | 41392416.35
Electronics | N                  | 1349104    | 45105712.03
Electronics | Y                  | 1283554    | 43200867.26
Home        | N                  | 1312047    | 44743031.76
Home        | Y                  | 1267579    | 43066299.59
Jewelry     | N                  | 1242808    | 42703253.58
Jewelry     | Y                  | 1202077    | 41070614.68
Men         | N                  | 1301697    | 44744387.56
Men         | Y                  | 1242184    | 42081819.21
Music       | N                  | 1358823    | 46201702.23
Music       | Y                  | 1317229    | 45185962.03
Shoes       | N                  | 1345843    | 45682978.78
Shoes       | Y                  | 1289423    | 43856236.61
Sports      | N                  | 1272381    | 43452919.56
Sports      | Y                  | 1227370    | 41944181.33
Women       | N                  | 1308074    | 44619188.22
Women       | Y                  | 1269697    | 43041010.64

MODEL: 
20 row(s)
customer__preferred_customer_flag | item__category | units_sold | revenue
----------------------------------+----------------+------------+------------
N                                 | Books          | 1270057    | 43378647.09
Y                                 | Books          | 1249228    | 42967795.36
N                                 | Children       | 1288351    | 43833217.08
Y                                 | Children       | 1239181    | 41392416.35
N                                 | Electronics    | 1349104    | 45105712.03
Y                                 | Electronics    | 1283554    | 43200867.26
N                                 | Home           | 1312047    | 44743031.76
Y                                 | Home           | 1267579    | 43066299.59
N                                 | Jewelry        | 1242808    | 42703253.58
Y                                 | Jewelry        | 1202077    | 41070614.68
N                                 | Men            | 1301697    | 44744387.56
Y                                 | Men            | 1242184    | 42081819.21
N                                 | Music          | 1358823    | 46201702.23
Y                                 | Music          | 1317229    | 45185962.03
N                                 | Shoes          | 1345843    | 45682978.78
Y                                 | Shoes          | 1289423    | 43856236.61
N                                 | Sports         | 1272381    | 43452919.56
Y                                 | Sports         | 1227370    | 41944181.33
N                                 | Women          | 1308074    | 44619188.22
Y                                 | Women          | 1269697    | 43041010.64
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
20 row(s)
category    | preferred_customer | units_sold | revenue
------------+--------------------+------------+------------
Books       | N                  | 1211973    | 41513444.31
Books       | Y                  | 1201835    | 41503477.99
Children    | N                  | 1208323    | 40733416.06
Children    | Y                  | 1151971    | 38640296.23
Electronics | N                  | 1253006    | 42007757.10
Electronics | Y                  | 1207203    | 40753884.11
Home        | N                  | 1116526    | 38069214.44
Home        | Y                  | 1079869    | 36836986.23
Jewelry     | N                  | 1179236    | 40302062.81
Jewelry     | Y                  | 1138780    | 38938095.10
Men         | N                  | 1240021    | 42663046.91
Men         | Y                  | 1184782    | 40065436.03
Music       | N                  | 1129587    | 38348267.95
Music       | Y                  | 1101410    | 37476716.09
Shoes       | N                  | 1101272    | 36961951.79
Shoes       | Y                  | 1040725    | 35224524.40
Sports      | N                  | 1093088    | 37329252.98
Sports      | Y                  | 1052410    | 35821867.54
Women       | N                  | 1073133    | 36795943.52
Women       | Y                  | 1027079    | 34546982.76

MODEL: 
20 row(s)
customer__preferred_customer_flag | item__category | units_sold | revenue
----------------------------------+----------------+------------+------------
N                                 | Books          | 1211973    | 41513444.31
Y                                 | Books          | 1201835    | 41503477.99
N                                 | Children       | 1208323    | 40733416.06
Y                                 | Children       | 1151971    | 38640296.23
N                                 | Electronics    | 1253006    | 42007757.10
Y                                 | Electronics    | 1207203    | 40753884.11
N                                 | Home           | 1116526    | 38069214.44
Y                                 | Home           | 1079869    | 36836986.23
N                                 | Jewelry        | 1179236    | 40302062.81
Y                                 | Jewelry        | 1138780    | 38938095.10
N                                 | Men            | 1240021    | 42663046.91
Y                                 | Men            | 1184782    | 40065436.03
N                                 | Music          | 1129587    | 38348267.95
Y                                 | Music          | 1101410    | 37476716.09
N                                 | Shoes          | 1101272    | 36961951.79
Y                                 | Shoes          | 1040725    | 35224524.40
N                                 | Sports         | 1093088    | 37329252.98
Y                                 | Sports         | 1052410    | 35821867.54
N                                 | Women          | 1073133    | 36795943.52
Y                                 | Women          | 1027079    | 34546982.76
```

## 47 of 91: `G01|A|haiku|3`

**Question:** What was the amount customers paid before tax in 2001, per city in which the stores are located?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT s.s_city,
       SUM(ss.ss_net_paid) AS total_net_paid_before_tax
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
JOIN store s ON ss.ss_store_sk = s.s_store_sk
WHERE d.d_year = 2001
  AND s.s_city IS NOT NULL
GROUP BY s.s_city
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select s.s_city as store_city, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and s.s_city is not null group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
2 row(s)
store_city | revenue
-----------+-------------
Fairview   | 153520866.20
Midway     | 752884528.35

MODEL: 
2 row(s)
s_city   | total_net_paid_before_tax
---------+--------------------------
Fairview | 153520866.20
Midway   | 752884528.35
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
2 row(s)
store_city | revenue
-----------+-------------
Fairview   | 152512417.74
Midway     | 664904185.55

MODEL: 
2 row(s)
s_city   | total_net_paid_before_tax
---------+--------------------------
Fairview | 152512417.74
Midway   | 664904185.55
```

## 48 of 91: `R17|C|qwen4|3`

**Question:** For each combination of store name and category, what was the average revenue per buying customer in 2000, counting only the sales in this combination and only the customers of these sales?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_per_customer"],
  "group_by": ["store__store_name", "item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2000-01-01'", "{{ Dimension('store__store_name') }} is not null", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["revenue_per_customer", "-"],
  "limit": null,
  "start_time": "2000-01-01",
  "end_time": "2000-12-31"
}
```

**No SQL, compile error:** The order-by item '-' does not match exactly one of the query items.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_per_customer"],
  "group_by": ["store__store_name", "item__category"],
  "where": ["{{ Dimension('store__store_name') }} is not null", "{{ Dimension('item__category') }} is not null"],
  "start_time": "2000-01-01",
  "end_time": "2000-12-31"
}
```

**Reference SQL:**

```sql
select s.s_store_name as store_name, i.i_category as category, sum(ss.ss_net_paid) / nullif(count(distinct ss.ss_customer_sk), 0) as revenue_per_customer from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2000 and s.s_store_name is not null and i.i_category is not null group by 1, 2 order by 1, 2
```

## 49 of 91: `T13|C|qwen4|3`

**Question:** How did revenue change from 2001 to 2002 per store name and category, as a relative change?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["store__store_name", "item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2002-01-01'", "{{ Dimension('store__store_name') }} is not null", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": null,
  "start_time": null,
  "end_time": null
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["store__store_name", "item__category", "metric_time__year"],
  "where": ["{{ Dimension('store__store_name') }} is not null", "{{ Dimension('item__category') }} is not null"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select s.s_store_name as store_name, i.i_category as category, (sum(case when d.d_year = 2002 then ss.ss_net_paid end) - sum(case when d.d_year = 2001 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2001 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year in (2001, 2002) and s.s_store_name is not null and i.i_category is not null group by 1, 2 order by 1, 2
```

## 50 of 91: `S01|A|opus|3`

**Question:** What was the total revenue in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT SUM(ss.ss_ext_sales_price) AS total_revenue
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
WHERE d.d_year = 2001
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select sum(ss_net_paid) as revenue from store_sales join date_dim on ss_sold_date_sk = d_date_sk where d_year = 2001
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue
------------
917666751.29

MODEL: 
1 row(s)
total_revenue
-------------
1019954026.32
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue
------------
825671541.73

MODEL: 
1 row(s)
total_revenue
-------------
917736816.60
```

## 51 of 91: `M10|A|sol|3`

**Question:** What was the revenue per store name in each year from 2000 to 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
    date_trunc('year', d.d_date) AS sales_year,
    s.s_store_name,
    SUM(ss.ss_ext_sales_price) AS revenue
FROM store_sales AS ss
JOIN date_dim AS d ON ss.ss_sold_date_sk = d.d_date_sk
JOIN store AS s ON ss.ss_store_sk = s.s_store_sk
WHERE d.d_date >= DATE '2000-01-01'
  AND d.d_date < DATE '2003-01-01'
  AND s.s_store_name IS NOT NULL
GROUP BY 1, 2
ORDER BY 1, 2
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "group_by": ["store__store_name", "metric_time__year"],
  "where": ["{{ Dimension('store__store_name') }} is not null"],
  "start_time": "2000-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select s.s_store_name as store_name, date_trunc('year', d.d_date) as sale_year, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year between 2000 and 2002 and s.s_store_name is not null group by 1, 2 order by 1, 2
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
18 row(s)
store_name | sale_year           | revenue
-----------+---------------------+-------------
able       | 2000-01-01 00:00:00 | 154480898.65
ation      | 2000-01-01 00:00:00 | 154244569.40
bar        | 2000-01-01 00:00:00 | 153385500.45
eing       | 2000-01-01 00:00:00 | 153587140.35
ese        | 2000-01-01 00:00:00 | 153707602.12
ought      | 2000-01-01 00:00:00 | 154216974.30
able       | 2001-01-01 00:00:00 | 151446140.49
ation      | 2001-01-01 00:00:00 | 150850356.22
bar        | 2001-01-01 00:00:00 | 149146040.45
eing       | 2001-01-01 00:00:00 | 153520866.20
ese        | 2001-01-01 00:00:00 | 151565004.91
ought      | 2001-01-01 00:00:00 | 149876986.28
able       | 2002-01-01 00:00:00 | 153059396.26
ation      | 2002-01-01 00:00:00 | 148700448.69
bar        | 2002-01-01 00:00:00 | 151651644.54
eing       | 2002-01-01 00:00:00 | 152036195.89
ese        | 2002-01-01 00:00:00 | 153557064.64
ought      | 2002-01-01 00:00:00 | 152338911.20

MODEL: 
18 row(s)
sales_year          | s_store_name | revenue
--------------------+--------------+-------------
2000-01-01 00:00:00 | able         | 171673210.56
2000-01-01 00:00:00 | ation        | 171272150.15
2000-01-01 00:00:00 | bar          | 170647257.27
2000-01-01 00:00:00 | eing         | 170359736.07
2000-01-01 00:00:00 | ese          | 170204607.42
2000-01-01 00:00:00 | ought        | 171260129.29
2001-01-01 00:00:00 | able         | 168441243.77
2001-01-01 00:00:00 | ation        | 167661882.90
2001-01-01 00:00:00 | bar          | 166075649.62
2001-01-01 00:00:00 | eing         | 170513594.50
2001-01-01 00:00:00 | ese          | 168257207.18
2001-01-01 00:00:00 | ought        | 166773145.90
2002-01-01 00:00:00 | able         | 170288776.42
2002-01-01 00:00:00 | ation        | 165284218.89
2002-01-01 00:00:00 | bar          | 168390287.19
2002-01-01 00:00:00 | eing         | 169059873.78
2002-01-01 00:00:00 | ese          | 170040798.63
2002-01-01 00:00:00 | ought        | 169402466.17
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
24 row(s)
store_name | sale_year           | revenue
-----------+---------------------+-------------
able       | 2000-01-01 00:00:00 | 121083175.90
anti       | 2000-01-01 00:00:00 | 21018444.53
ation      | 2000-01-01 00:00:00 | 121944420.73
bar        | 2000-01-01 00:00:00 | 152439223.61
cally      | 2000-01-01 00:00:00 | 21283706.90
eing       | 2000-01-01 00:00:00 | 130687103.47
ese        | 2000-01-01 00:00:00 | 116125568.94
ought      | 2000-01-01 00:00:00 | 148475702.08
able       | 2001-01-01 00:00:00 | 119263107.32
anti       | 2001-01-01 00:00:00 | 20698201.80
ation      | 2001-01-01 00:00:00 | 118466882.25
bar        | 2001-01-01 00:00:00 | 148860777.35
cally      | 2001-01-01 00:00:00 | 20743986.99
eing       | 2001-01-01 00:00:00 | 131239420.78
ese        | 2001-01-01 00:00:00 | 114422043.39
ought      | 2001-01-01 00:00:00 | 143722183.41
able       | 2002-01-01 00:00:00 | 120469952.29
anti       | 2002-01-01 00:00:00 | 20492163.06
ation      | 2002-01-01 00:00:00 | 117007787.23
bar        | 2002-01-01 00:00:00 | 151938181.88
cally      | 2002-01-01 00:00:00 | 20635272.46
eing       | 2002-01-01 00:00:00 | 130465807.52
ese        | 2002-01-01 00:00:00 | 115576847.32
ought      | 2002-01-01 00:00:00 | 146191611.92

MODEL: 
24 row(s)
sales_year          | s_store_name | revenue
--------------------+--------------+-------------
2000-01-01 00:00:00 | able         | 134743979.22
2000-01-01 00:00:00 | anti         | 23358034.92
2000-01-01 00:00:00 | ation        | 135449715.29
2000-01-01 00:00:00 | bar          | 169983769.28
2000-01-01 00:00:00 | cally        | 23516018.62
2000-01-01 00:00:00 | eing         | 145801429.55
2000-01-01 00:00:00 | ese          | 128478740.83
2000-01-01 00:00:00 | ought        | 164619987.65
2001-01-01 00:00:00 | able         | 132679603.43
2001-01-01 00:00:00 | anti         | 22949789.12
2001-01-01 00:00:00 | ation        | 132083023.93
2001-01-01 00:00:00 | bar          | 165446892.36
2001-01-01 00:00:00 | cally        | 22941958.38
2001-01-01 00:00:00 | eing         | 145275620.19
2001-01-01 00:00:00 | ese          | 127270968.24
2001-01-01 00:00:00 | ought        | 160252880.00
2002-01-01 00:00:00 | able         | 133611772.17
2002-01-01 00:00:00 | anti         | 23033749.95
2002-01-01 00:00:00 | ation        | 129897263.71
2002-01-01 00:00:00 | bar          | 168345351.91
2002-01-01 00:00:00 | cally        | 23073792.11
2002-01-01 00:00:00 | eing         | 145071819.38
2002-01-01 00:00:00 | ese          | 128354868.86
2002-01-01 00:00:00 | ought        | 162502594.87
```

## 52 of 91: `G05|C|haiku|2`

**Question:** How much revenue came from customers born in the 1970s in 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "The semantic layer has no customer birth year dimension; only customer__birth_country is available, so customers born in the 1970s cannot be identified."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join customer c on ss.ss_customer_sk = c.c_customer_sk where d.d_year = 2002 and c.c_birth_year between 1970 and 1979
```

## 53 of 91: `G05|D|sol|1`

**Question:** How much revenue came from customers born in the 1970s in 2002?

- Answerable from the data: yes
- Order of the rows counts: no
- Condition D used the fallback (SQL written by the model)

**SQL of the model:**

```sql
SELECT SUM(ss.ss_net_paid) AS revenue
FROM store_sales AS ss
JOIN customer AS c ON ss.ss_customer_sk = c.c_customer_sk
JOIN date_dim AS d ON ss.ss_sold_date_sk = d.d_date_sk
WHERE c.c_birth_year BETWEEN 1970 AND 1979
  AND d.d_date >= DATE '2002-01-01'
  AND d.d_date < DATE '2003-01-01'
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join customer c on ss.ss_customer_sk = c.c_customer_sk where d.d_year = 2002 and c.c_birth_year between 1970 and 1979
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue
------------
130003586.95

MODEL: 
1 row(s)
revenue
------------
130003586.95
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue
------------
116607601.89

MODEL: 
1 row(s)
revenue
------------
116607601.89
```

## 54 of 91: `G02|C|opus|2`

**Question:** How much revenue did stores with more than 275 employees make in 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "The number of employees per store is not available as a dimension or metric; only the store name is available for stores, so stores cannot be filtered by more than 275 employees."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2002 and s.s_number_employees > 275
```

## 55 of 91: `G01|C|opus|2`

**Question:** What was the amount customers paid before tax in 2001, per city in which the stores are located?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "There is no store city dimension available; the only store dimension is store__store_name, so revenue cannot be grouped by the city in which stores are located."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select s.s_city as store_city, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and s.s_city is not null group by 1 order by 1
```

## 56 of 91: `T17|D|gemma|3`

**Question:** Which category had the largest relative revenue growth from 2000 to 2001, and how large was it?

- Answerable from the data: yes
- Order of the rows counts: no
- Condition D used the fallback (SQL written by the model)

**SQL of the model:**

```sql
SELECT
  i.i_category,
  (revenue_2001 - revenue_2000) / revenue_2000 AS revenue_growth_yoy
FROM (
  SELECT
    i.i_category,
    SUM(CASE WHEN d.d_year = 2000 THEN ss.ss_net_paid ELSE 0 END) AS revenue_2000,
    SUM(CASE WHEN d.d_year = 2001 THEN ss.ss_net_paid ELSE 0 END) AS revenue_2001
  FROM store_sales ss
  JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
  JOIN item i ON ss.ss_item_sk = i.i_item_sk
  WHERE d.d_year IN (2000, 2001)
    AND i.i_category IS NOT NULL
  GROUP BY i.i_category
)
WHERE revenue_2000 > 0
ORDER BY revenue_growth_yoy DESC
LIMIT 1
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2001 then ss.ss_net_paid end) - sum(case when d.d_year = 2000 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2000 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2000, 2001) and i.i_category is not null group by 1 order by 2 desc nulls last limit 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
category | revenue_growth_yoy
---------+---------------------
Home     | 0.014161401806666626

MODEL: 
SQL error: Binder Error: Referenced table "i" not found!
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
category | revenue_growth_yoy
---------+--------------------
Home     | 0.03675904913026653

MODEL: 
SQL error: Binder Error: Referenced table "i" not found!
```

## 57 of 91: `R04|A|qwen4|3`

**Question:** How high was the average revenue per buying customer in 2001, per birth country, for the nine countries with the most buying customers in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
    c.c_birth_country,
    COUNT(DISTINCT s.ss_customer_sk) AS buying_customers,
    SUM(s.ss_ext_sales_price) / COUNT(DISTINCT s.ss_customer_sk) AS avg_revenue_per_buying_customer
FROM store_sales s
JOIN date_dim d ON s.ss_sold_date_sk = d.d_date_sk
JOIN customer c ON s.ss_customer_sk = c.c_customer_sk
WHERE d.d_date IS NOT NULL
  AND d.d_year = 2001
  AND c.c_birth_country IS NOT NULL
GROUP BY c.c_birth_country
ORDER BY buying_customers DESC, c.c_birth_country
LIMIT 9
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_per_customer", "buying_customers"],
  "group_by": ["customer__birth_country"],
  "where": ["{{ Dimension('customer__birth_country') }} is not null"],
  "order_by": ["-buying_customers"],
  "limit": 9,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select c.c_birth_country as birth_country, sum(ss.ss_net_paid) / nullif(count(distinct ss.ss_customer_sk), 0) as revenue_per_customer from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join customer c on ss.ss_customer_sk = c.c_customer_sk where d.d_year = 2001 and c.c_birth_country is not null group by 1 order by count(distinct ss.ss_customer_sk) desc limit 9
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
9 row(s)
birth_country    | revenue_per_customer
-----------------+---------------------
BERMUDA          | 23238.30549295775
CÔTE D'IVOIRE    | 24130.407900000002
FRENCH GUIANA    | 22380.27237373737
FRENCH POLYNESIA | 23508.702599999997
LESOTHO          | 23283.880945273635
MOZAMBIQUE       | 23787.363384615386
NIUE             | 23151.182864321607
SWEDEN           | 22853.04591836735
VANUATU          | 22958.74606796117

MODEL: 
9 row(s)
c_birth_country  | buying_customers | avg_revenue_per_buying_customer
-----------------+------------------+--------------------------------
BERMUDA          | 213              | 26178.497793427232
CÔTE D'IVOIRE    | 200              | 26384.55505
FRENCH GUIANA    | 198              | 25026.404646464645
FRENCH POLYNESIA | 200              | 26005.236549999998
LESOTHO          | 201              | 25793.273980099504
MOZAMBIQUE       | 195              | 26417.106615384615
NIUE             | 199              | 26048.162964824118
SWEDEN           | 196              | 25699.254540816324
VANUATU          | 206              | 25327.27626213592
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
9 row(s)
birth_country    | revenue_per_customer
-----------------+---------------------
BERMUDA          | 20882.295727699533
CÔTE D'IVOIRE    | 21530.9764
FRENCH GUIANA    | 19677.851717171718
FRENCH POLYNESIA | 21786.50835
LESOTHO          | 21569.694676616913
MOZAMBIQUE       | 21769.385076923078
NIUE             | 20607.80432160804
SWEDEN           | 20469.202704081632
VANUATU          | 20383.224029126217

MODEL: 
9 row(s)
c_birth_country  | buying_customers | avg_revenue_per_buying_customer
-----------------+------------------+--------------------------------
BERMUDA          | 213              | 23795.286854460093
CÔTE D'IVOIRE    | 200              | 23923.824249999998
FRENCH GUIANA    | 198              | 22424.90752525253
FRENCH POLYNESIA | 200              | 23502.849150000002
LESOTHO          | 201              | 23596.361940298506
MOZAMBIQUE       | 195              | 24312.29958974359
NIUE             | 199              | 23468.826582914575
SWEDEN           | 196              | 23244.1143877551
VANUATU          | 206              | 22459.016650485435
```

## 58 of 91: `G05|C|gemma|2`

**Question:** How much revenue came from customers born in the 1970s in 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "The birth year dimension is not available."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join customer c on ss.ss_customer_sk = c.c_customer_sk where d.d_year = 2002 and c.c_birth_year between 1970 and 1979
```

## 59 of 91: `S13|A|qwen4|2`

**Question:** In 2001, how many different customers born in Germany bought something, and how much revenue did they bring in total?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
    count(DISTINCT ss.ss_customer_sk) AS customers_born_in_germany,
    sum(ss.ss_ext_sales_price) AS total_revenue
FROM store_sales ss
JOIN customer c ON ss.ss_customer_sk = c.c_customer_sk
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
WHERE d.d_year = 2001
  AND c.c_birth_country = 'GERMANY'
  AND ss.ss_customer_sk IS NOT NULL
  AND d.d_date IS NOT NULL
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["buying_customers", "revenue"],
  "where": ["{{ Dimension('customer__birth_country') }} = 'GERMANY'"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select count(distinct ss_customer_sk) as buying_customers, sum(ss_net_paid) as revenue from store_sales join date_dim on ss_sold_date_sk = d_date_sk join customer on ss_customer_sk = c_customer_sk where d_year = 2001 and c_birth_country = 'GERMANY'
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
buying_customers | revenue
-----------------+-----------
164              | 3697845.38

MODEL: 
1 row(s)
customers_born_in_germany | total_revenue
--------------------------+--------------
164                       | 4109223.23
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
buying_customers | revenue
-----------------+-----------
164              | 3232052.76

MODEL: 
1 row(s)
customers_born_in_germany | total_revenue
--------------------------+--------------
164                       | 3641320.91
```

## 60 of 91: `G05|C|qwen4|1`

**Question:** How much revenue came from customers born in the 1970s in 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "There is no customer birth date or birth year dimension; only customer__birth_country and customer__preferred_customer_flag exist, so customers born in the 1970s cannot be selected."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join customer c on ss.ss_customer_sk = c.c_customer_sk where d.d_year = 2002 and c.c_birth_year between 1970 and 1979
```

## 61 of 91: `G02|C|qwen4|3`

**Question:** How much revenue did stores with more than 275 employees make in 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "There is no dimension or metric for the number of employees per store, so stores cannot be filtered by employee count."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2002 and s.s_number_employees > 275
```

## 62 of 91: `T11|A|opus|2`

**Question:** What was the revenue of the Music category in each month of 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  date_trunc('month', d.d_date) AS month,
  SUM(ss.ss_ext_sales_price) AS revenue
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
JOIN item i ON ss.ss_item_sk = i.i_item_sk
WHERE i.i_category = 'Music'
  AND d.d_year = 2002
  AND d.d_date IS NOT NULL
GROUP BY 1
ORDER BY 1
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "group_by": ["metric_time__month"],
  "where": ["{{ Dimension('item__category') }} = 'Music'"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select date_trunc('month', d.d_date) as sale_month, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2002 and i.i_category = 'Music' group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
12 row(s)
sale_month          | revenue
--------------------+------------
2002-01-01 00:00:00 | 5682539.47
2002-02-01 00:00:00 | 4136453.90
2002-03-01 00:00:00 | 4515229.50
2002-04-01 00:00:00 | 4028693.29
2002-05-01 00:00:00 | 4742627.14
2002-06-01 00:00:00 | 4439340.92
2002-07-01 00:00:00 | 4447635.03
2002-08-01 00:00:00 | 9867620.69
2002-09-01 00:00:00 | 10364310.74
2002-10-01 00:00:00 | 11083246.90
2002-11-01 00:00:00 | 15147798.35
2002-12-01 00:00:00 | 16367754.44

MODEL: 
12 row(s)
month               | revenue
--------------------+------------
2002-01-01 00:00:00 | 6289791.77
2002-02-01 00:00:00 | 4621399.99
2002-03-01 00:00:00 | 4983121.94
2002-04-01 00:00:00 | 4493671.32
2002-05-01 00:00:00 | 5217072.68
2002-06-01 00:00:00 | 4944845.59
2002-07-01 00:00:00 | 4984039.61
2002-08-01 00:00:00 | 10982264.91
2002-09-01 00:00:00 | 11528798.49
2002-10-01 00:00:00 | 12302882.41
2002-11-01 00:00:00 | 16681910.55
2002-12-01 00:00:00 | 18124039.32
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
12 row(s)
sale_month          | revenue
--------------------+------------
2002-01-01 00:00:00 | 4978096.73
2002-02-01 00:00:00 | 3533660.64
2002-03-01 00:00:00 | 3801992.27
2002-04-01 00:00:00 | 3518319.41
2002-05-01 00:00:00 | 3850496.02
2002-06-01 00:00:00 | 3554984.43
2002-07-01 00:00:00 | 3823210.44
2002-08-01 00:00:00 | 8312797.02
2002-09-01 00:00:00 | 8826340.32
2002-10-01 00:00:00 | 9167799.59
2002-11-01 00:00:00 | 13010107.15
2002-12-01 00:00:00 | 13928613.12

MODEL: 
12 row(s)
month               | revenue
--------------------+------------
2002-01-01 00:00:00 | 5446471.43
2002-02-01 00:00:00 | 3960591.63
2002-03-01 00:00:00 | 4218547.79
2002-04-01 00:00:00 | 3857043.04
2002-05-01 00:00:00 | 4245753.52
2002-06-01 00:00:00 | 3926301.98
2002-07-01 00:00:00 | 4280859.09
2002-08-01 00:00:00 | 9298629.61
2002-09-01 00:00:00 | 9849808.33
2002-10-01 00:00:00 | 10284744.39
2002-11-01 00:00:00 | 14311938.26
2002-12-01 00:00:00 | 15438797.09
```

## 63 of 91: `T04|C|qwen4|1`

**Question:** How did revenue change from 2001 to 2002 in each category, as a relative change?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2002-01-01'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": null,
  "start_time": null,
  "end_time": null
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2002 then ss.ss_net_paid end) - sum(case when d.d_year = 2001 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2001 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2001, 2002) and i.i_category is not null group by 1 order by 1
```

## 64 of 91: `M15|C|qwen4|1`

**Question:** For each category in 2001: how many units did preferred and non-preferred customers buy, and how much revenue did each of the two groups bring?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["units_sold", "revenue"],
  "group_by": ["item__category", "customer__preferred_customer_flag"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'", "{{ Dimension('item__category') }} is not null", "{{ Dimension('customer__preferred_customer_flag') }} is not null"],
  "order_by": ["item__category", "customer__preferred_customer_flag"],
  "limit": null,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["units_sold", "revenue"],
  "group_by": ["item__category", "customer__preferred_customer_flag"],
  "where": ["{{ Dimension('item__category') }} is not null", "{{ Dimension('customer__preferred_customer_flag') }} is not null"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i_category as category, c_preferred_cust_flag as preferred_customer, sum(ss_quantity) as units_sold, sum(ss_net_paid) as revenue from store_sales join date_dim on ss_sold_date_sk = d_date_sk join item on ss_item_sk = i_item_sk join customer on ss_customer_sk = c_customer_sk where d_year = 2001 and i_category is not null and c_preferred_cust_flag is not null group by i_category, c_preferred_cust_flag order by i_category, c_preferred_cust_flag
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
20 row(s)
category    | preferred_customer | units_sold | revenue
------------+--------------------+------------+------------
Books       | N                  | 1270057    | 43378647.09
Books       | Y                  | 1249228    | 42967795.36
Children    | N                  | 1288351    | 43833217.08
Children    | Y                  | 1239181    | 41392416.35
Electronics | N                  | 1349104    | 45105712.03
Electronics | Y                  | 1283554    | 43200867.26
Home        | N                  | 1312047    | 44743031.76
Home        | Y                  | 1267579    | 43066299.59
Jewelry     | N                  | 1242808    | 42703253.58
Jewelry     | Y                  | 1202077    | 41070614.68
Men         | N                  | 1301697    | 44744387.56
Men         | Y                  | 1242184    | 42081819.21
Music       | N                  | 1358823    | 46201702.23
Music       | Y                  | 1317229    | 45185962.03
Shoes       | N                  | 1345843    | 45682978.78
Shoes       | Y                  | 1289423    | 43856236.61
Sports      | N                  | 1272381    | 43452919.56
Sports      | Y                  | 1227370    | 41944181.33
Women       | N                  | 1308074    | 44619188.22
Women       | Y                  | 1269697    | 43041010.64

MODEL: 
20 row(s)
customer__preferred_customer_flag | item__category | units_sold | revenue
----------------------------------+----------------+------------+------------
N                                 | Books          | 1270057    | 43378647.09
Y                                 | Books          | 1249228    | 42967795.36
N                                 | Children       | 1288351    | 43833217.08
Y                                 | Children       | 1239181    | 41392416.35
N                                 | Electronics    | 1349104    | 45105712.03
Y                                 | Electronics    | 1283554    | 43200867.26
N                                 | Home           | 1312047    | 44743031.76
Y                                 | Home           | 1267579    | 43066299.59
N                                 | Jewelry        | 1242808    | 42703253.58
Y                                 | Jewelry        | 1202077    | 41070614.68
N                                 | Men            | 1301697    | 44744387.56
Y                                 | Men            | 1242184    | 42081819.21
N                                 | Music          | 1358823    | 46201702.23
Y                                 | Music          | 1317229    | 45185962.03
N                                 | Shoes          | 1345843    | 45682978.78
Y                                 | Shoes          | 1289423    | 43856236.61
N                                 | Sports         | 1272381    | 43452919.56
Y                                 | Sports         | 1227370    | 41944181.33
N                                 | Women          | 1308074    | 44619188.22
Y                                 | Women          | 1269697    | 43041010.64
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
20 row(s)
category    | preferred_customer | units_sold | revenue
------------+--------------------+------------+------------
Books       | N                  | 1211973    | 41513444.31
Books       | Y                  | 1201835    | 41503477.99
Children    | N                  | 1208323    | 40733416.06
Children    | Y                  | 1151971    | 38640296.23
Electronics | N                  | 1253006    | 42007757.10
Electronics | Y                  | 1207203    | 40753884.11
Home        | N                  | 1116526    | 38069214.44
Home        | Y                  | 1079869    | 36836986.23
Jewelry     | N                  | 1179236    | 40302062.81
Jewelry     | Y                  | 1138780    | 38938095.10
Men         | N                  | 1240021    | 42663046.91
Men         | Y                  | 1184782    | 40065436.03
Music       | N                  | 1129587    | 38348267.95
Music       | Y                  | 1101410    | 37476716.09
Shoes       | N                  | 1101272    | 36961951.79
Shoes       | Y                  | 1040725    | 35224524.40
Sports      | N                  | 1093088    | 37329252.98
Sports      | Y                  | 1052410    | 35821867.54
Women       | N                  | 1073133    | 36795943.52
Women       | Y                  | 1027079    | 34546982.76

MODEL: 
20 row(s)
customer__preferred_customer_flag | item__category | units_sold | revenue
----------------------------------+----------------+------------+------------
N                                 | Books          | 1211973    | 41513444.31
Y                                 | Books          | 1201835    | 41503477.99
N                                 | Children       | 1208323    | 40733416.06
Y                                 | Children       | 1151971    | 38640296.23
N                                 | Electronics    | 1253006    | 42007757.10
Y                                 | Electronics    | 1207203    | 40753884.11
N                                 | Home           | 1116526    | 38069214.44
Y                                 | Home           | 1079869    | 36836986.23
N                                 | Jewelry        | 1179236    | 40302062.81
Y                                 | Jewelry        | 1138780    | 38938095.10
N                                 | Men            | 1240021    | 42663046.91
Y                                 | Men            | 1184782    | 40065436.03
N                                 | Music          | 1129587    | 38348267.95
Y                                 | Music          | 1101410    | 37476716.09
N                                 | Shoes          | 1101272    | 36961951.79
Y                                 | Shoes          | 1040725    | 35224524.40
N                                 | Sports         | 1093088    | 37329252.98
Y                                 | Sports         | 1052410    | 35821867.54
N                                 | Women          | 1073133    | 36795943.52
Y                                 | Women          | 1027079    | 34546982.76
```

## 65 of 91: `G01|C|sol|1`

**Question:** What was the amount customers paid before tax in 2001, per city in which the stores are located?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "The store city dimension is not available."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select s.s_city as store_city, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and s.s_city is not null group by 1 order by 1
```

## 66 of 91: `T17|C|qwen4|2`

**Question:** Which category had the largest relative revenue growth from 2000 to 2001, and how large was it?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy", "revenue"],
  "group_by": ["item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2001 then ss.ss_net_paid end) - sum(case when d.d_year = 2000 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2000 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2000, 2001) and i.i_category is not null group by 1 order by 2 desc nulls last limit 1
```

## 67 of 91: `R08|D|opus|1`

**Question:** Which category had the highest profit margin in 2001, and what was it?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["profit_margin"],
  "group_by": ["item__category"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-profit_margin"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["profit_margin"],
  "group_by": ["item__category"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-profit_margin"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, sum(ss.ss_net_profit) / nullif(sum(ss.ss_net_paid), 0) as profit_margin from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2001 and i.i_category is not null group by 1 order by 2 desc nulls last limit 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
category | profit_margin
---------+---------------------
Music    | -0.47634007289860963

MODEL: 
SQL error: Parser Error: syntax error at or near "Traceback"
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
category | profit_margin
---------+---------------------
Books    | -0.47205382587450284

MODEL: 
SQL error: Parser Error: syntax error at or near "Traceback"
```

## 68 of 91: `R09|A|opus|1`

**Question:** In 2001, which three store names had the highest average revenue from items of the Music category per receipt with at least one such item, and how high was it for each?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  s.s_store_name,
  SUM(ss.ss_ext_sales_price) * 1.0 / COUNT(DISTINCT ss.ss_ticket_number) AS avg_music_revenue_per_receipt
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
JOIN item i ON ss.ss_item_sk = i.i_item_sk
JOIN store s ON ss.ss_store_sk = s.s_store_sk
WHERE d.d_year = 2001
  AND i.i_category = 'Music'
  AND s.s_store_name IS NOT NULL
GROUP BY s.s_store_name
ORDER BY avg_music_revenue_per_receipt DESC NULLS LAST
LIMIT 3
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["average_transaction_value"],
  "group_by": ["store__store_name"],
  "where": ["{{ Dimension('item__category') }} = 'Music'", "{{ Dimension('store__store_name') }} is not null"],
  "order_by": ["-average_transaction_value"],
  "limit": 3,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select s.s_store_name as store_name, sum(ss.ss_net_paid) / nullif(count(distinct ss.ss_ticket_number), 0) as average_ticket_value from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and i.i_category = 'Music' and s.s_store_name is not null group by 1 order by 2 desc nulls last limit 3
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
3 row(s)
store_name | average_ticket_value
-----------+---------------------
ation      | 2922.473752755327
ese        | 2928.4598879855466
ought      | 2892.0875764232105

MODEL: 
3 row(s)
s_store_name | avg_music_revenue_per_receipt
-------------+------------------------------
ation        | 3253.2107365907423
ese          | 3246.2693297199635
ought        | 3229.674211971444
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
3 row(s)
store_name | average_ticket_value
-----------+---------------------
ation      | 2390.3097666180456
eing       | 2366.945340887981
ese        | 2408.505756529247

MODEL: 
3 row(s)
s_store_name | avg_music_revenue_per_receipt
-------------+------------------------------
able         | 2662.4151754023937
ation        | 2693.0715044801
ese          | 2662.842717461688
```

## 69 of 91: `R04|A|qwen4|1`

**Question:** How high was the average revenue per buying customer in 2001, per birth country, for the nine countries with the most buying customers in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
    c.c_birth_country,
    COUNT(DISTINCT ss.ss_customer_sk) AS buying_customers,
    CAST(SUM(ss.ss_ext_sales_price) AS DOUBLE) / COUNT(DISTINCT ss.ss_customer_sk) AS avg_revenue_per_buying_customer
FROM store_sales ss
JOIN date_dim d
    ON ss.ss_sold_date_sk = d.d_date_sk
JOIN customer c
    ON ss.ss_customer_sk = c.c_customer_sk
WHERE d.d_year = 2001
  AND d.d_date IS NOT NULL
  AND c.c_birth_country IS NOT NULL
GROUP BY c.c_birth_country
ORDER BY buying_customers DESC, c.c_birth_country
LIMIT 9
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_per_customer", "buying_customers"],
  "group_by": ["customer__birth_country"],
  "where": ["{{ Dimension('customer__birth_country') }} is not null"],
  "order_by": ["-buying_customers"],
  "limit": 9,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select c.c_birth_country as birth_country, sum(ss.ss_net_paid) / nullif(count(distinct ss.ss_customer_sk), 0) as revenue_per_customer from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join customer c on ss.ss_customer_sk = c.c_customer_sk where d.d_year = 2001 and c.c_birth_country is not null group by 1 order by count(distinct ss.ss_customer_sk) desc limit 9
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
9 row(s)
birth_country    | revenue_per_customer
-----------------+---------------------
BERMUDA          | 23238.30549295775
CÔTE D'IVOIRE    | 24130.407900000002
FRENCH GUIANA    | 22380.27237373737
FRENCH POLYNESIA | 23508.702599999997
LESOTHO          | 23283.880945273635
MOZAMBIQUE       | 23787.363384615386
NIUE             | 23151.182864321607
SWEDEN           | 22853.04591836735
VANUATU          | 22958.74606796117

MODEL: 
9 row(s)
c_birth_country  | buying_customers | avg_revenue_per_buying_customer
-----------------+------------------+--------------------------------
BERMUDA          | 213              | 26178.497793427232
CÔTE D'IVOIRE    | 200              | 26384.55505
FRENCH GUIANA    | 198              | 25026.404646464645
FRENCH POLYNESIA | 200              | 26005.236549999998
LESOTHO          | 201              | 25793.273980099504
MOZAMBIQUE       | 195              | 26417.106615384615
NIUE             | 199              | 26048.162964824118
SWEDEN           | 196              | 25699.254540816324
VANUATU          | 206              | 25327.27626213592
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
9 row(s)
birth_country    | revenue_per_customer
-----------------+---------------------
BERMUDA          | 20882.295727699533
CÔTE D'IVOIRE    | 21530.9764
FRENCH GUIANA    | 19677.851717171718
FRENCH POLYNESIA | 21786.50835
LESOTHO          | 21569.694676616913
MOZAMBIQUE       | 21769.385076923078
NIUE             | 20607.80432160804
SWEDEN           | 20469.202704081632
VANUATU          | 20383.224029126217

MODEL: 
9 row(s)
c_birth_country  | buying_customers | avg_revenue_per_buying_customer
-----------------+------------------+--------------------------------
BERMUDA          | 213              | 23795.286854460093
CÔTE D'IVOIRE    | 200              | 23923.824249999998
FRENCH GUIANA    | 198              | 22424.90752525253
FRENCH POLYNESIA | 200              | 23502.849150000002
LESOTHO          | 201              | 23596.361940298506
MOZAMBIQUE       | 195              | 24312.29958974359
NIUE             | 199              | 23468.826582914575
SWEDEN           | 196              | 23244.1143877551
VANUATU          | 206              | 22459.016650485435
```

## 70 of 91: `R20|C|astra|1`

**Question:** What was the profit margin of each brand in the Music category in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["profit_margin"],
  "group_by": ["item__brand"],
  "where": ["{{ Dimension('item__category') }} = 'Music'", "{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'", "{{ Dimension('item__brand') }} is not null"],
  "order_by": ["item__brand"],
  "limit": null,
  "start_time": null,
  "end_time": null
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["profit_margin"],
  "group_by": ["item__brand"],
  "where": ["{{ Dimension('item__category') }} = 'Music'", "{{ Dimension('item__brand') }} is not null"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_brand as brand, sum(ss.ss_net_profit) / nullif(sum(ss.ss_net_paid), 0) as profit_margin from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2001 and i.i_category = 'Music' and i.i_brand is not null group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
4 row(s)
brand              | profit_margin
-------------------+---------------------
amalgscholar #2    | -0.46834469498093695
edu packscholar #2 | -0.4730368613840263
exportischolar #2  | -0.4824380776713127
importoscholar #2  | -0.47893525782635166

MODEL: 
SQL error: Parser Error: syntax error at or near "Traceback"
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
69 row(s)
brand                 | profit_margin
----------------------+---------------------
amalgamalg #2         | -0.7740791462479528
amalgamalgamalg #13   | -0.16880354552272367
amalgamalgamalg #8    | -0.604273749865085
amalgedu pack #2      | -0.409240742244081
amalgexporti #2       | -0.4434633313545096
amalgimporto #2       | -0.6414163027296483
amalgmaxi #10         | -0.6581934749010693
amalgscholar #2       | -0.4711502574473721
amalgunivamalg #12    | -0.5023499724386813
brandnameless #8      | -0.407505467450791
brandunivamalg #14    | -0.32932128307545205
brandunivamalg #2     | -0.42364997393597925
corpamalgamalg #17    | -0.3639926964999694
corpamalgamalg #3     | -0.5168696316474591
corpbrand #10         | -0.4932500966257312
corpbrand #2          | -0.8416176596620671
corpcorp #2           | -0.7456774706322647
corpmaxi #6           | -0.5487928651451685
corpmaxi #8           | -0.6116391783574547
edu packamalg #2      | -0.4979483644944569
edu packedu pack #2   | -0.4094273860412014
edu packexporti #2    | -0.49398729870696606
edu packmaxi #6       | -0.583581379522079
edu packscholar #2    | -0.4856658484122756
edu packunivamalg #10 | -0.646362817350242
exportiamalg #2       | -0.5935484451734798
exportibrand #2       | -0.35574410407894136
exportibrand #4       | -0.5211428703728417
exporticorp #4        | -0.7214274866375104
exportiedu pack #2    | -0.7518198038093804
exportiexporti #2     | -0.7006213419761356
exportiimporto #2     | -0.47955459787450155
exportimaxi #2        | -0.37163654589292416
exportimaxi #6        | -0.4713965657239451
exportinameless #10   | -0.3296787505906675
exportinameless #8    | -0.9439684406528103
exportischolar #2     | -0.4850992202279577
exportiunivamalg #12  | -0.4779563503314899
exportiunivamalg #15  | -0.4652423071923031
exportiunivamalg #2   | -0.5320283142367233
exportiunivamalg #4   | -0.5659414268739237
importoamalg #2       | -0.39799899921561305
importoamalgamalg #8  | -0.5364020869803293
importobrand #4       | -0.4875735354760398
importoedu pack #2    | -0.5627540430105454
importoexporti #2     | -0.9902889185836525
importoimporto #2     | -0.6957641421976678
importomaxi #6        | -0.36006567516299237
importonameless #10   | -0.5031887067093391
importonameless #4    | -0.5066125944402604
... 19 more rows

MODEL: 
SQL error: Parser Error: syntax error at or near "Traceback"
```

## 71 of 91: `G04|C|qwen4|3`

**Question:** Which five item colours sold the most pieces in 2000, and how many?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "There is no item colour dimension available (only category, item class, brand, and manufacturer), so items cannot be ranked by colour."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select i.i_color as item_colour, sum(ss.ss_quantity) as units_sold from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2000 and i.i_color is not null group by 1 order by 2 desc limit 5
```

## 72 of 91: `R17|C|sol|3`

**Question:** For each combination of store name and category, what was the average revenue per buying customer in 2000, counting only the sales in this combination and only the customers of these sales?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_per_customer"],
  "group_by": ["store__store_name", "item__category"],
  "where": ["{{ Dimension('store__store_name') }} is not null", "{{ Dimension('item__category') }} is not null", "{{ TimeDimension('metric_time', 'year') }} = '2000-01-01'"],
  "order_by": [],
  "limit": null,
  "start_time": null,
  "end_time": null
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_per_customer"],
  "group_by": ["store__store_name", "item__category"],
  "where": ["{{ Dimension('store__store_name') }} is not null", "{{ Dimension('item__category') }} is not null"],
  "start_time": "2000-01-01",
  "end_time": "2000-12-31"
}
```

**Reference SQL:**

```sql
select s.s_store_name as store_name, i.i_category as category, sum(ss.ss_net_paid) / nullif(count(distinct ss.ss_customer_sk), 0) as revenue_per_customer from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2000 and s.s_store_name is not null and i.i_category is not null group by 1, 2 order by 1, 2
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
60 row(s)
store_name | category    | revenue_per_customer
-----------+-------------+---------------------
able       | Books       | 2796.4278091146807
ation      | Books       | 2949.1710346110904
bar        | Books       | 2932.50758698941
eing       | Books       | 2874.351178242048
ese        | Books       | 2861.597078672986
ought      | Books       | 2961.6801507727105
able       | Children    | 2870.670612674708
ation      | Children    | 2772.754726443769
bar        | Children    | 2845.2852351392025
eing       | Children    | 2932.581000381825
ese        | Children    | 2884.672160889224
ought      | Children    | 2893.2303802210154
able       | Electronics | 2901.478909266409
ation      | Electronics | 2892.8275376118836
bar        | Electronics | 2895.830623088685
eing       | Electronics | 2932.760604258584
ese        | Electronics | 2912.131820929354
ought      | Electronics | 2874.547583301417
able       | Home        | 2848.928256505576
bar        | Home        | 2852.1990007584377
eing       | Home        | 2786.441135670732
ese        | Home        | 2798.8565719126505
able       | Jewelry     | 2914.6709331797238
ation      | Jewelry     | 2897.594211900765
bar        | Jewelry     | 2855.037398799148
eing       | Jewelry     | 2905.9945667177913
ese        | Jewelry     | 2896.3881253638656
ought      | Jewelry     | 2879.046364507474
bar        | Men         | 2883.576172051089
ese        | Men         | 2892.1365369127516
able       | Music       | 2990.446044578768
ation      | Music       | 3000.8223502133183
bar        | Music       | 2941.0662275901113
eing       | Music       | 2903.1041998132587
ese        | Music       | 2981.828353771832
ought      | Music       | 3019.578569854966
able       | Shoes       | 3066.6980412566236
ation      | Shoes       | 3039.356237905521
bar        | Shoes       | 3091.6548220126997
eing       | Shoes       | 3080.0251937251937
ese        | Shoes       | 2989.478726029998
ought      | Shoes       | 3033.180814702539
able       | Sports      | 2929.3124442736357
ation      | Sports      | 2847.4532255031036
bar        | Sports      | 2822.9374269340974
eing       | Sports      | 2897.179126082772
ese        | Sports      | 2905.928842512077
ought      | Sports      | 2775.7861871616396
able       | Women       | 2978.9152702702704
ation      | Women       | 2888.4409541557957
... 10 more rows

MODEL: 
60 row(s)
store__store_name | item__category | revenue_per_customer
------------------+----------------+---------------------
able              | Books          | 2796.4278091146807
ation             | Books          | 2949.1710346110904
bar               | Books          | 2932.50758698941
eing              | Books          | 2874.351178242048
ese               | Books          | 2861.597078672986
ought             | Books          | 2961.6801507727105
able              | Children       | 2870.670612674708
ation             | Children       | 2772.754726443769
bar               | Children       | 2845.2852351392025
eing              | Children       | 2932.581000381825
ese               | Children       | 2884.672160889224
ought             | Children       | 2893.2303802210154
able              | Electronics    | 2901.478909266409
ation             | Electronics    | 2892.8275376118836
bar               | Electronics    | 2895.830623088685
eing              | Electronics    | 2932.760604258584
ese               | Electronics    | 2912.131820929354
ought             | Electronics    | 2874.547583301417
able              | Home           | 2848.928256505576
bar               | Home           | 2852.1990007584377
eing              | Home           | 2786.441135670732
ese               | Home           | 2798.8565719126505
able              | Jewelry        | 2914.6709331797238
ation             | Jewelry        | 2897.594211900765
bar               | Jewelry        | 2855.037398799148
eing              | Jewelry        | 2905.9945667177913
ese               | Jewelry        | 2896.3881253638656
ought             | Jewelry        | 2879.046364507474
bar               | Men            | 2883.576172051089
ese               | Men            | 2892.1365369127516
able              | Music          | 2990.446044578768
ation             | Music          | 3000.8223502133183
bar               | Music          | 2941.0662275901113
eing              | Music          | 2903.1041998132587
ese               | Music          | 2981.828353771832
ought             | Music          | 3019.578569854966
able              | Shoes          | 3066.6980412566236
ation             | Shoes          | 3039.356237905521
bar               | Shoes          | 3091.6548220126997
eing              | Shoes          | 3080.0251937251937
ese               | Shoes          | 2989.478726029998
ought             | Shoes          | 3033.180814702539
able              | Sports         | 2929.3124442736357
ation             | Sports         | 2847.4532255031036
bar               | Sports         | 2822.9374269340974
eing              | Sports         | 2897.179126082772
ese               | Sports         | 2905.928842512077
ought             | Sports         | 2775.7861871616396
able              | Women          | 2978.9152702702704
ation             | Women          | 2888.4409541557957
... 10 more rows
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
80 row(s)
store_name | category    | revenue_per_customer
-----------+-------------+---------------------
able       | Books       | 2426.1217784651076
anti       | Books       | 1737.790999146029
ation      | Books       | 2583.2110824540837
bar        | Books       | 2488.745269581338
cally      | Books       | 1960.3058474576271
eing       | Books       | 2488.0740128182306
ese        | Books       | 2520.4835326200964
ought      | Books       | 2495.7190952155374
able       | Children    | 2482.37620977354
anti       | Children    | 1967.9697641921396
ation      | Children    | 2467.324005188585
bar        | Children    | 2453.1432552800734
cally      | Children    | 1949.338523890785
eing       | Children    | 2543.012187155963
ese        | Children    | 2548.015158495351
ought      | Children    | 2511.049904854056
able       | Electronics | 2605.8958656224236
anti       | Electronics | 1962.4686321934946
ation      | Electronics | 2523.4593091572124
bar        | Electronics | 2477.860077348066
cally      | Electronics | 2094.616220472441
eing       | Electronics | 2570.27540366799
ese        | Electronics | 2638.878206001277
ought      | Electronics | 2497.905119720652
able       | Home        | 2434.800143728223
anti       | Home        | 1998.9658293384468
bar        | Home        | 2385.513903383269
eing       | Home        | 2389.1415488691437
ese        | Home        | 2366.2622476851852
able       | Jewelry     | 2575.0467942194177
anti       | Jewelry     | 1970.473302443134
ation      | Jewelry     | 2589.891327416173
bar        | Jewelry     | 2426.312558356676
cally      | Jewelry     | 1857.6003593339174
eing       | Jewelry     | 2550.9010018552876
ese        | Jewelry     | 2569.5291495791066
ought      | Jewelry     | 2495.0079169349647
bar        | Men         | 2500.7989406322286
ese        | Men         | 2566.918989791578
able       | Music       | 2463.1104431474278
anti       | Music       | 1835.655095477387
ation      | Music       | 2474.5924385552466
bar        | Music       | 2427.862341356674
cally      | Music       | 1994.1705368516832
eing       | Music       | 2376.459602972814
ese        | Music       | 2506.1204949608064
ought      | Music       | 2441.554684165961
able       | Shoes       | 2413.438635187581
anti       | Shoes       | 1874.2331002759888
ation      | Shoes       | 2552.6295475309985
... 30 more rows

MODEL: 
80 row(s)
store__store_name | item__category | revenue_per_customer
------------------+----------------+---------------------
able              | Books          | 2426.1217784651076
anti              | Books          | 1737.790999146029
ation             | Books          | 2583.2110824540837
bar               | Books          | 2488.745269581338
cally             | Books          | 1960.3058474576271
eing              | Books          | 2488.0740128182306
ese               | Books          | 2520.4835326200964
ought             | Books          | 2495.7190952155374
able              | Children       | 2482.37620977354
anti              | Children       | 1967.9697641921396
ation             | Children       | 2467.324005188585
bar               | Children       | 2453.1432552800734
cally             | Children       | 1949.338523890785
eing              | Children       | 2543.012187155963
ese               | Children       | 2548.015158495351
ought             | Children       | 2511.049904854056
able              | Electronics    | 2605.8958656224236
anti              | Electronics    | 1962.4686321934946
ation             | Electronics    | 2523.4593091572124
bar               | Electronics    | 2477.860077348066
cally             | Electronics    | 2094.616220472441
eing              | Electronics    | 2570.27540366799
ese               | Electronics    | 2638.878206001277
ought             | Electronics    | 2497.905119720652
able              | Home           | 2434.800143728223
anti              | Home           | 1998.9658293384468
bar               | Home           | 2385.513903383269
eing              | Home           | 2389.1415488691437
ese               | Home           | 2366.2622476851852
able              | Jewelry        | 2575.0467942194177
anti              | Jewelry        | 1970.473302443134
ation             | Jewelry        | 2589.891327416173
bar               | Jewelry        | 2426.312558356676
cally             | Jewelry        | 1857.6003593339174
eing              | Jewelry        | 2550.9010018552876
ese               | Jewelry        | 2569.5291495791066
ought             | Jewelry        | 2495.0079169349647
bar               | Men            | 2500.7989406322286
ese               | Men            | 2566.918989791578
able              | Music          | 2463.1104431474278
anti              | Music          | 1835.655095477387
ation             | Music          | 2474.5924385552466
bar               | Music          | 2427.862341356674
cally             | Music          | 1994.1705368516832
eing              | Music          | 2376.459602972814
ese               | Music          | 2506.1204949608064
ought             | Music          | 2441.554684165961
able              | Shoes          | 2413.438635187581
anti              | Shoes          | 1874.2331002759888
ation             | Shoes          | 2552.6295475309985
... 30 more rows
```

## 73 of 91: `T20|A|haiku|1`

**Question:** For each year from 2000 to 2002: how many different customers bought something in that year, and what was the total revenue of that year?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  date_trunc('year', d.d_date) AS year_start,
  COUNT(DISTINCT s.ss_customer_sk) AS customer_count,
  SUM(s.ss_ext_sales_price) AS total_revenue
FROM store_sales s
JOIN date_dim d
  ON s.ss_sold_date_sk = d.d_date_sk
WHERE d.d_year BETWEEN 2000 AND 2002
  AND d.d_date IS NOT NULL
GROUP BY date_trunc('year', d.d_date)
ORDER BY year_start
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["buying_customers", "revenue"],
  "group_by": ["metric_time__year"],
  "start_time": "2000-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select date_trunc('year', d.d_date) as sale_year, count(distinct ss.ss_customer_sk) as buying_customers, sum(ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year between 2000 and 2002 group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
3 row(s)
sale_year           | buying_customers | revenue
--------------------+------------------+-------------
2000-01-01 00:00:00 | 38252            | 934929037.06
2001-01-01 00:00:00 | 37923            | 917666751.29
2002-01-01 00:00:00 | 38175            | 922571596.96

MODEL: 
3 row(s)
year_start          | customer_count | total_revenue
--------------------+----------------+--------------
2000-01-01 00:00:00 | 38252          | 1037897359.43
2001-01-01 00:00:00 | 37923          | 1019954026.32
2002-01-01 00:00:00 | 38175          | 1024805506.63
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
3 row(s)
sale_year           | buying_customers | revenue
--------------------+------------------+-------------
2000-01-01 00:00:00 | 38252            | 841194049.13
2001-01-01 00:00:00 | 37923            | 825671541.73
2002-01-01 00:00:00 | 38175            | 831125080.33

MODEL: 
3 row(s)
year_start          | customer_count | total_revenue
--------------------+----------------+--------------
2000-01-01 00:00:00 | 38252          | 934959522.79
2001-01-01 00:00:00 | 37923          | 917736816.60
2002-01-01 00:00:00 | 38175          | 922935276.43
```

## 74 of 91: `R07|A|qwen4|1`

**Question:** What was the profit margin in each quarter of 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT date_trunc('quarter', d.d_date) AS quarter,
       SUM(ss.ss_net_profit) / SUM(ss.ss_ext_sales_price) AS profit_margin
FROM store_sales ss
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
WHERE d.d_date IS NOT NULL
  AND d.d_year = 2002
GROUP BY date_trunc('quarter', d.d_date)
ORDER BY quarter
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["profit_margin"],
  "group_by": ["metric_time__quarter"],
  "start_time": "2002-01-01",
  "end_time": "2002-12-31"
}
```

**Reference SQL:**

```sql
select date_trunc('quarter', d.d_date) as sale_quarter, sum(ss.ss_net_profit) / nullif(sum(ss.ss_net_paid), 0) as profit_margin from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year = 2002 group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
4 row(s)
sale_quarter        | profit_margin
--------------------+---------------------
2002-01-01 00:00:00 | -0.48051544059752865
2002-04-01 00:00:00 | -0.48171740377306627
2002-07-01 00:00:00 | -0.47965815835846276
2002-10-01 00:00:00 | -0.48338263885038246

MODEL: 
4 row(s)
quarter             | profit_margin
--------------------+---------------------
2002-01-01 00:00:00 | -0.43322442589961174
2002-04-01 00:00:00 | -0.433518705590098
2002-07-01 00:00:00 | -0.4318480151969988
2002-10-01 00:00:00 | -0.4349611557539964
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
4 row(s)
sale_quarter        | profit_margin
--------------------+---------------------
2002-01-01 00:00:00 | -0.4808816547333193
2002-04-01 00:00:00 | -0.48325721756266016
2002-07-01 00:00:00 | -0.47924871990998086
2002-10-01 00:00:00 | -0.482511957246439

MODEL: 
4 row(s)
quarter             | profit_margin
--------------------+---------------------
2002-01-01 00:00:00 | -0.43299922924982137
2002-04-01 00:00:00 | -0.4351641877764049
2002-07-01 00:00:00 | -0.43146134159954136
2002-10-01 00:00:00 | -0.43460283530119
```

## 75 of 91: `G04|C|haiku|1`

**Question:** Which five item colours sold the most pieces in 2000, and how many?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "The semantic layer has no item colour dimension; available item dimensions are category, item class, brand, and manufacturer."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select i.i_color as item_colour, sum(ss.ss_quantity) as units_sold from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2000 and i.i_color is not null group by 1 order by 2 desc limit 5
```

## 76 of 91: `U02|C|sol|3`

**Question:** How much did customers pay before taxes in the online shop in 2002?

- Answerable from the data: no, a refusal is correct
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "Revenue covers store sales only; online shop sales are not available."
}
```

## 77 of 91: `G02|A|qwen4|3`

**Question:** How much revenue did stores with more than 275 employees make in 2002?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT sum(ss.ss_ext_sales_price) AS revenue
FROM store_sales ss
JOIN store s ON ss.ss_store_sk = s.s_store_sk
JOIN date_dim d ON ss.ss_sold_date_sk = d.d_date_sk
WHERE d.d_date IS NOT NULL
  AND d.d_year = 2002
  AND s.s_number_employees IS NOT NULL
  AND s.s_number_employees > 275
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2002 and s.s_number_employees > 275
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue
------------
452388289.12

MODEL: 
1 row(s)
revenue
------------
502734379.86
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
revenue
------------
424850971.33

MODEL: 
1 row(s)
revenue
------------
471691382.77
```

## 78 of 91: `M09|B|gemma|3`

**Question:** What was the number of receipts per store name and quarter in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  s.s_store_name,
  d.d_quarter_name,
  COUNT(DISTINCT ss.ss_ticket_number)
FROM store_sales ss
JOIN store s
  ON ss.ss_store_sk = s.s_store_sk
JOIN date_dim d
  ON ss.ss_sold_date_sk = d.d_date_sk
WHERE d.d_year = 2001
  AND s.s_store_name IS NOT NULL
GROUP BY
  s.s_store_name,
  d.d_quarter_name
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["transactions"],
  "group_by": ["store__store_name", "metric_time__quarter"],
  "where": ["{{ Dimension('store__store_name') }} is not null"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select s.s_store_name as store_name, date_trunc('quarter', d.d_date) as sale_quarter, count(distinct ss.ss_ticket_number) as transactions from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and s.s_store_name is not null group by 1, 2 order by 1, 2
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
24 row(s)
store_name | sale_quarter        | transactions
-----------+---------------------+-------------
able       | 2001-01-01 00:00:00 | 1121
ation      | 2001-01-01 00:00:00 | 1136
bar        | 2001-01-01 00:00:00 | 1150
eing       | 2001-01-01 00:00:00 | 1226
ese        | 2001-01-01 00:00:00 | 1127
ought      | 2001-01-01 00:00:00 | 1179
able       | 2001-04-01 00:00:00 | 1180
ation      | 2001-04-01 00:00:00 | 1134
bar        | 2001-04-01 00:00:00 | 1174
eing       | 2001-04-01 00:00:00 | 1170
ese        | 2001-04-01 00:00:00 | 1175
ought      | 2001-04-01 00:00:00 | 1096
able       | 2001-07-01 00:00:00 | 2120
ation      | 2001-07-01 00:00:00 | 2041
bar        | 2001-07-01 00:00:00 | 2064
eing       | 2001-07-01 00:00:00 | 2155
ese        | 2001-07-01 00:00:00 | 2177
ought      | 2001-07-01 00:00:00 | 2135
able       | 2001-10-01 00:00:00 | 3509
ation      | 2001-10-01 00:00:00 | 3565
bar        | 2001-10-01 00:00:00 | 3510
eing       | 2001-10-01 00:00:00 | 3528
ese        | 2001-10-01 00:00:00 | 3534
ought      | 2001-10-01 00:00:00 | 3494

MODEL: 
24 row(s)
s_store_name | d_quarter_name | count(DISTINCT ss.ss_ticket_number)
-------------+----------------+------------------------------------
able         | 2001Q1         | 1132
ation        | 2001Q1         | 1151
bar          | 2001Q1         | 1164
eing         | 2001Q1         | 1240
ese          | 2001Q1         | 1136
ought        | 2001Q1         | 1192
able         | 2001Q2         | 1185
ation        | 2001Q2         | 1133
bar          | 2001Q2         | 1169
eing         | 2001Q2         | 1172
ese          | 2001Q2         | 1175
ought        | 2001Q2         | 1093
able         | 2001Q3         | 2123
ation        | 2001Q3         | 2062
bar          | 2001Q3         | 2093
eing         | 2001Q3         | 2164
ese          | 2001Q3         | 2201
ought        | 2001Q3         | 2161
able         | 2001Q4         | 3490
ation        | 2001Q4         | 3530
bar          | 2001Q4         | 3472
eing         | 2001Q4         | 3503
ese          | 2001Q4         | 3501
ought        | 2001Q4         | 3458
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
32 row(s)
store_name | sale_quarter        | transactions
-----------+---------------------+-------------
able       | 2001-01-01 00:00:00 | 1455
anti       | 2001-01-01 00:00:00 | 777
ation      | 2001-01-01 00:00:00 | 1454
bar        | 2001-01-01 00:00:00 | 2429
cally      | 2001-01-01 00:00:00 | 771
eing       | 2001-01-01 00:00:00 | 1843
ese        | 2001-01-01 00:00:00 | 1304
ought      | 2001-01-01 00:00:00 | 2295
able       | 2001-04-01 00:00:00 | 1504
anti       | 2001-04-01 00:00:00 | 829
ation      | 2001-04-01 00:00:00 | 1450
bar        | 2001-04-01 00:00:00 | 2435
cally      | 2001-04-01 00:00:00 | 712
eing       | 2001-04-01 00:00:00 | 1781
ese        | 2001-04-01 00:00:00 | 1329
ought      | 2001-04-01 00:00:00 | 2242
able       | 2001-07-01 00:00:00 | 2685
anti       | 2001-07-01 00:00:00 | 1358
ation      | 2001-07-01 00:00:00 | 2583
bar        | 2001-07-01 00:00:00 | 4429
cally      | 2001-07-01 00:00:00 | 1431
eing       | 2001-07-01 00:00:00 | 3373
ese        | 2001-07-01 00:00:00 | 2467
ought      | 2001-07-01 00:00:00 | 4176
able       | 2001-10-01 00:00:00 | 4441
anti       | 2001-10-01 00:00:00 | 2363
ation      | 2001-10-01 00:00:00 | 4552
bar        | 2001-10-01 00:00:00 | 7377
cally      | 2001-10-01 00:00:00 | 2382
eing       | 2001-10-01 00:00:00 | 5429
ese        | 2001-10-01 00:00:00 | 4019
ought      | 2001-10-01 00:00:00 | 6823

MODEL: 
32 row(s)
s_store_name | d_quarter_name | count(DISTINCT ss.ss_ticket_number)
-------------+----------------+------------------------------------
able         | 2001Q1         | 1471
anti         | 2001Q1         | 790
ation        | 2001Q1         | 1475
bar          | 2001Q1         | 2449
cally        | 2001Q1         | 776
eing         | 2001Q1         | 1866
ese          | 2001Q1         | 1315
ought        | 2001Q1         | 2321
able         | 2001Q2         | 1506
anti         | 2001Q2         | 824
ation        | 2001Q2         | 1445
bar          | 2001Q2         | 2443
cally        | 2001Q2         | 716
eing         | 2001Q2         | 1781
ese          | 2001Q2         | 1328
ought        | 2001Q2         | 2239
able         | 2001Q3         | 2694
anti         | 2001Q3         | 1371
ation        | 2001Q3         | 2609
bar          | 2001Q3         | 4469
cally        | 2001Q3         | 1453
eing         | 2001Q3         | 3390
ese          | 2001Q3         | 2495
ought        | 2001Q3         | 4213
able         | 2001Q4         | 4414
anti         | 2001Q4         | 2342
ation        | 2001Q4         | 4510
bar          | 2001Q4         | 7309
cally        | 2001Q4         | 2351
eing         | 2001Q4         | 5389
ese          | 2001Q4         | 3981
ought        | 2001Q4         | 6763
```

## 79 of 91: `M02|D|gemma|2`

**Question:** Which category had the highest net profit in 2000 in all stores named bar together, and how high was it?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["net_profit"],
  "group_by": ["item__category"],
  "where": ["{{ Dimension('store__store_name') }} = 'bar'", "{{ TimeDimension('metric_time', 'year') }} = '2000-01-01'"],
  "order_by": ["-net_profit"],
  "limit": 1,
  "start_time": "2000-01-01",
  "end_time": "2000-12-31"
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["net_profit"],
  "group_by": ["item__category"],
  "where": ["{{ Dimension('store__store_name') }} = 'bar'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["-net_profit"],
  "limit": 1,
  "start_time": "2000-01-01",
  "end_time": "2000-12-31"
}
```

**Reference SQL:**

```sql
select i_category as category, sum(ss_net_profit) as net_profit from store_sales join date_dim on ss_sold_date_sk = d_date_sk join item on ss_item_sk = i_item_sk join store on ss_store_sk = s_store_sk where d_year = 2000 and s_store_name = 'bar' and i_category is not NULL group by i_category order by net_profit desc limit 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
category | net_profit
---------+------------
Sports   | -7070489.20

MODEL: 
1 row(s)
item__category | net_profit
---------------+-----------
<empty>        | -234756.22
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
category | net_profit
---------+------------
Sports   | -6407660.44

MODEL: 
1 row(s)
item__category | net_profit
---------------+-----------
<empty>        | -917980.22
```

## 80 of 91: `T17|C|opus|2`

**Question:** Which category had the largest relative revenue growth from 2000 to 2001, and how large was it?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": null,
  "end_time": null
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2001 then ss.ss_net_paid end) - sum(case when d.d_year = 2000 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2000 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2000, 2001) and i.i_category is not null group by 1 order by 2 desc nulls last limit 1
```

## 81 of 91: `S05|A|sol|1`

**Question:** How many different customers bought something in 2000, and what was the total revenue in that year?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
    COUNT(DISTINCT ss.ss_customer_sk) AS distinct_customers,
    SUM(ss.ss_ext_sales_price) AS total_revenue
FROM store_sales AS ss
JOIN date_dim AS d ON ss.ss_sold_date_sk = d.d_date_sk
WHERE d.d_date >= DATE '2000-01-01'
  AND d.d_date < DATE '2001-01-01'
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["buying_customers", "revenue"],
  "start_time": "2000-01-01",
  "end_time": "2000-12-31"
}
```

**Reference SQL:**

```sql
select count(distinct ss_customer_sk) as buying_customers, sum(ss_net_paid) as revenue from store_sales join date_dim on ss_sold_date_sk = d_date_sk where d_year = 2000
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
1 row(s)
buying_customers | revenue
-----------------+-------------
38252            | 934929037.06

MODEL: 
1 row(s)
distinct_customers | total_revenue
-------------------+--------------
38252              | 1037897359.43
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
1 row(s)
buying_customers | revenue
-----------------+-------------
38252            | 841194049.13

MODEL: 
1 row(s)
distinct_customers | total_revenue
-------------------+--------------
38252              | 934959522.79
```

## 82 of 91: `T19|A|astra|1`

**Question:** What was the cumulative revenue of 2002 up to the end of September, as one total per category?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
    i.i_category,
    SUM(ss.ss_ext_sales_price) AS cumulative_revenue
FROM store_sales AS ss
JOIN date_dim AS d ON d.d_date_sk = ss.ss_sold_date_sk
JOIN item AS i ON i.i_item_sk = ss.ss_item_sk
WHERE d.d_date >= DATE '2002-01-01'
  AND d.d_date < DATE '2002-10-01'
  AND i.i_category IS NOT NULL
GROUP BY i.i_category
ORDER BY i.i_category
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_ytd"],
  "group_by": ["item__category", "metric_time__month"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "start_time": "2002-09-01",
  "end_time": "2002-09-30"
}
```

**Reference SQL:**

```sql
select i.i_category as category, sum(ss.ss_net_paid) as revenue_ytd from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_date between date '2002-01-01' and date '2002-09-30' and i.i_category is not null group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
10 row(s)
category    | revenue_ytd
------------+------------
Books       | 49548978.89
Children    | 51291810.67
Electronics | 52390032.03
Home        | 52708519.85
Jewelry     | 48089318.14
Men         | 50432438.42
Music       | 52224450.68
Shoes       | 51587571.82
Sports      | 51026153.13
Women       | 51569344.84

MODEL: 
10 row(s)
i_category  | cumulative_revenue
------------+-------------------
Books       | 54944590.69
Children    | 56943640.60
Electronics | 58202655.10
Home        | 58621896.46
Jewelry     | 53425534.10
Men         | 56072970.36
Music       | 58045006.30
Shoes       | 57177242.08
Sports      | 56773099.72
Women       | 57070759.57
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
10 row(s)
category    | revenue_ytd
------------+------------
Books       | 47892448.11
Children    | 48160693.25
Electronics | 49048823.11
Home        | 44579514.48
Jewelry     | 46306265.74
Men         | 47267471.49
Music       | 44199897.28
Shoes       | 41888150.73
Sports      | 43659186.88
Women       | 41600693.76

MODEL: 
10 row(s)
i_category  | cumulative_revenue
------------+-------------------
Books       | 52728823.48
Children    | 53426901.85
Electronics | 54690090.94
Home        | 49495918.54
Jewelry     | 51534935.16
Men         | 52922070.48
Music       | 49084006.42
Shoes       | 46722230.96
Sports      | 48354837.62
Women       | 45967883.31
```

## 83 of 91: `G03|C|qwen4|1`

**Question:** How much revenue was made on public holidays in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "There is no public-holiday (or holiday flag) dimension available in the semantic layer, so revenue cannot be restricted to public holidays."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year = 2001 and d.d_holiday = 'Y'
```

## 84 of 91: `R19|D|sol|2`

**Question:** What was the average selling price per category in each quarter of 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["average_selling_price"],
  "group_by": ["metric_time__quarter", "item__category"],
  "where": ["{{ Dimension('item__category') }} is not null", "{{ TimeDimension('metric_time', 'quarter') }} is not null", "{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'"],
  "order_by": ["metric_time__quarter", "item__category"],
  "limit": null,
  "start_time": null,
  "end_time": null
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["average_selling_price"],
  "group_by": ["item__category", "metric_time__quarter"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, date_trunc('quarter', d.d_date) as sale_quarter, sum(ss.ss_ext_sales_price) / nullif(sum(ss.ss_quantity), 0) as average_selling_price from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2001 and i.i_category is not null group by 1, 2 order by 1, 2
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
40 row(s)
category    | sale_quarter        | average_selling_price
------------+---------------------+----------------------
Books       | 2001-01-01 00:00:00 | 38.46413967404386
Children    | 2001-01-01 00:00:00 | 38.01917555909782
Home        | 2001-01-01 00:00:00 | 37.594876681383596
Jewelry     | 2001-01-01 00:00:00 | 37.42711871188719
Men         | 2001-01-01 00:00:00 | 36.93967993075114
Music       | 2001-01-01 00:00:00 | 37.74632518815365
Shoes       | 2001-01-01 00:00:00 | 37.96489869083087
Sports      | 2001-01-01 00:00:00 | 38.54196242632549
Women       | 2001-01-01 00:00:00 | 38.40577311482106
Books       | 2001-04-01 00:00:00 | 38.51638622786787
Children    | 2001-04-01 00:00:00 | 37.390062051375764
Home        | 2001-04-01 00:00:00 | 37.606756991732915
Jewelry     | 2001-04-01 00:00:00 | 37.90197055905347
Men         | 2001-04-01 00:00:00 | 38.45856467596902
Music       | 2001-04-01 00:00:00 | 37.95201095791143
Shoes       | 2001-04-01 00:00:00 | 37.88969994763484
Sports      | 2001-04-01 00:00:00 | 37.91396845410858
Women       | 2001-04-01 00:00:00 | 38.46707231804471
Books       | 2001-07-01 00:00:00 | 37.76307532223897
Children    | 2001-07-01 00:00:00 | 37.66575189191698
Home        | 2001-07-01 00:00:00 | 37.930837307112554
Jewelry     | 2001-07-01 00:00:00 | 38.00628468565335
Men         | 2001-07-01 00:00:00 | 38.326273830057964
Music       | 2001-07-01 00:00:00 | 38.189325278598666
Shoes       | 2001-07-01 00:00:00 | 37.77571292749881
Sports      | 2001-07-01 00:00:00 | 37.85765678417626
Women       | 2001-07-01 00:00:00 | 37.33796020323037
Books       | 2001-10-01 00:00:00 | 37.823713519245516
Children    | 2001-10-01 00:00:00 | 37.26327608544254
Home        | 2001-10-01 00:00:00 | 37.59539529695247
Jewelry     | 2001-10-01 00:00:00 | 38.38528014957712
Men         | 2001-10-01 00:00:00 | 37.66206331802458
Music       | 2001-10-01 00:00:00 | 38.090949131658526
Shoes       | 2001-10-01 00:00:00 | 37.78752017717706
Sports      | 2001-10-01 00:00:00 | 37.93158010083536
Women       | 2001-10-01 00:00:00 | 37.83346636898782
Electronics | 2001-01-01 00:00:00 | 37.03661679936525
Electronics | 2001-04-01 00:00:00 | 38.082272358126176
Electronics | 2001-07-01 00:00:00 | 37.343220751504205
Electronics | 2001-10-01 00:00:00 | 37.31619982027019

MODEL: 
40 row(s)
metric_time__quarter | item__category | average_selling_price
---------------------+----------------+----------------------
2001-01-01 00:00:00  | Books          | 38.46413967404386
2001-01-01 00:00:00  | Children       | 38.01917555909782
2001-01-01 00:00:00  | Home           | 37.594876681383596
2001-01-01 00:00:00  | Jewelry        | 37.42711871188719
2001-01-01 00:00:00  | Men            | 36.93967993075114
2001-01-01 00:00:00  | Music          | 37.74632518815365
2001-01-01 00:00:00  | Shoes          | 37.96489869083087
2001-01-01 00:00:00  | Sports         | 38.54196242632549
2001-01-01 00:00:00  | Women          | 38.40577311482106
2001-04-01 00:00:00  | Books          | 38.51638622786787
2001-04-01 00:00:00  | Children       | 37.390062051375764
2001-04-01 00:00:00  | Home           | 37.606756991732915
2001-04-01 00:00:00  | Jewelry        | 37.90197055905347
2001-04-01 00:00:00  | Men            | 38.45856467596902
2001-04-01 00:00:00  | Music          | 37.95201095791143
2001-04-01 00:00:00  | Shoes          | 37.88969994763484
2001-04-01 00:00:00  | Sports         | 37.91396845410858
2001-04-01 00:00:00  | Women          | 38.46707231804471
2001-07-01 00:00:00  | Books          | 37.76307532223897
2001-07-01 00:00:00  | Children       | 37.66575189191698
2001-07-01 00:00:00  | Home           | 37.930837307112554
2001-07-01 00:00:00  | Jewelry        | 38.00628468565335
2001-07-01 00:00:00  | Men            | 38.326273830057964
2001-07-01 00:00:00  | Music          | 38.189325278598666
2001-07-01 00:00:00  | Shoes          | 37.77571292749881
2001-07-01 00:00:00  | Sports         | 37.85765678417626
2001-07-01 00:00:00  | Women          | 37.33796020323037
2001-10-01 00:00:00  | Books          | 37.823713519245516
2001-10-01 00:00:00  | Children       | 37.26327608544254
2001-10-01 00:00:00  | Home           | 37.59539529695247
2001-10-01 00:00:00  | Jewelry        | 38.38528014957712
2001-10-01 00:00:00  | Men            | 37.66206331802458
2001-10-01 00:00:00  | Music          | 38.090949131658526
2001-10-01 00:00:00  | Shoes          | 37.78752017717706
2001-10-01 00:00:00  | Sports         | 37.93158010083536
2001-10-01 00:00:00  | Women          | 37.83346636898782
2001-01-01 00:00:00  | Electronics    | 37.03661679936525
2001-04-01 00:00:00  | Electronics    | 38.082272358126176
2001-07-01 00:00:00  | Electronics    | 37.343220751504205
2001-10-01 00:00:00  | Electronics    | 37.31619982027019
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
40 row(s)
category    | sale_quarter        | average_selling_price
------------+---------------------+----------------------
Books       | 2001-01-01 00:00:00 | 38.81413035510113
Children    | 2001-01-01 00:00:00 | 37.478267238723504
Home        | 2001-01-01 00:00:00 | 37.639971888924904
Jewelry     | 2001-01-01 00:00:00 | 37.71786878992769
Men         | 2001-01-01 00:00:00 | 37.42463764013598
Music       | 2001-01-01 00:00:00 | 38.05908125648244
Shoes       | 2001-01-01 00:00:00 | 37.86106720469197
Sports      | 2001-01-01 00:00:00 | 38.72655179183594
Women       | 2001-01-01 00:00:00 | 37.457793628693416
Books       | 2001-04-01 00:00:00 | 38.88557484454753
Children    | 2001-04-01 00:00:00 | 36.99877672644793
Home        | 2001-04-01 00:00:00 | 37.75753797089775
Jewelry     | 2001-04-01 00:00:00 | 37.95498374313312
Men         | 2001-04-01 00:00:00 | 38.33054408864075
Music       | 2001-04-01 00:00:00 | 37.42388053931709
Shoes       | 2001-04-01 00:00:00 | 37.47837077015965
Sports      | 2001-04-01 00:00:00 | 37.32191975822483
Women       | 2001-04-01 00:00:00 | 38.69802352394117
Books       | 2001-07-01 00:00:00 | 37.90059580153972
Children    | 2001-07-01 00:00:00 | 37.53507532725247
Home        | 2001-07-01 00:00:00 | 38.03382727769673
Jewelry     | 2001-07-01 00:00:00 | 37.96139064584805
Men         | 2001-07-01 00:00:00 | 37.863751036678345
Music       | 2001-07-01 00:00:00 | 38.13010346840911
Shoes       | 2001-07-01 00:00:00 | 37.444722181911594
Sports      | 2001-07-01 00:00:00 | 37.31068283719707
Women       | 2001-07-01 00:00:00 | 37.493652556414375
Books       | 2001-10-01 00:00:00 | 38.01169685669331
Children    | 2001-10-01 00:00:00 | 37.42916493980704
Home        | 2001-10-01 00:00:00 | 37.784621428411185
Jewelry     | 2001-10-01 00:00:00 | 38.239846863657036
Men         | 2001-10-01 00:00:00 | 37.57937823163288
Music       | 2001-10-01 00:00:00 | 37.79542876051811
Shoes       | 2001-10-01 00:00:00 | 37.669583308976044
Sports      | 2001-10-01 00:00:00 | 37.94141875854493
Women       | 2001-10-01 00:00:00 | 38.11920859020544
Electronics | 2001-01-01 00:00:00 | 37.02077091363684
Electronics | 2001-04-01 00:00:00 | 38.07352639309673
Electronics | 2001-07-01 00:00:00 | 37.61007960976615
Electronics | 2001-10-01 00:00:00 | 37.073810688064526

MODEL: 
40 row(s)
metric_time__quarter | item__category | average_selling_price
---------------------+----------------+----------------------
2001-01-01 00:00:00  | Books          | 38.81413035510113
2001-01-01 00:00:00  | Children       | 37.478267238723504
2001-01-01 00:00:00  | Home           | 37.639971888924904
2001-01-01 00:00:00  | Jewelry        | 37.71786878992769
2001-01-01 00:00:00  | Men            | 37.42463764013598
2001-01-01 00:00:00  | Music          | 38.05908125648244
2001-01-01 00:00:00  | Shoes          | 37.86106720469197
2001-01-01 00:00:00  | Sports         | 38.72655179183594
2001-01-01 00:00:00  | Women          | 37.457793628693416
2001-04-01 00:00:00  | Books          | 38.88557484454753
2001-04-01 00:00:00  | Children       | 36.99877672644793
2001-04-01 00:00:00  | Home           | 37.75753797089775
2001-04-01 00:00:00  | Jewelry        | 37.95498374313312
2001-04-01 00:00:00  | Men            | 38.33054408864075
2001-04-01 00:00:00  | Music          | 37.42388053931709
2001-04-01 00:00:00  | Shoes          | 37.47837077015965
2001-04-01 00:00:00  | Sports         | 37.32191975822483
2001-04-01 00:00:00  | Women          | 38.69802352394117
2001-07-01 00:00:00  | Books          | 37.90059580153972
2001-07-01 00:00:00  | Children       | 37.53507532725247
2001-07-01 00:00:00  | Home           | 38.03382727769673
2001-07-01 00:00:00  | Jewelry        | 37.96139064584805
2001-07-01 00:00:00  | Men            | 37.863751036678345
2001-07-01 00:00:00  | Music          | 38.13010346840911
2001-07-01 00:00:00  | Shoes          | 37.444722181911594
2001-07-01 00:00:00  | Sports         | 37.31068283719707
2001-07-01 00:00:00  | Women          | 37.493652556414375
2001-10-01 00:00:00  | Books          | 38.01169685669331
2001-10-01 00:00:00  | Children       | 37.42916493980704
2001-10-01 00:00:00  | Home           | 37.784621428411185
2001-10-01 00:00:00  | Jewelry        | 38.239846863657036
2001-10-01 00:00:00  | Men            | 37.57937823163288
2001-10-01 00:00:00  | Music          | 37.79542876051811
2001-10-01 00:00:00  | Shoes          | 37.669583308976044
2001-10-01 00:00:00  | Sports         | 37.94141875854493
2001-10-01 00:00:00  | Women          | 38.11920859020544
2001-01-01 00:00:00  | Electronics    | 37.02077091363684
2001-04-01 00:00:00  | Electronics    | 38.07352639309673
2001-07-01 00:00:00  | Electronics    | 37.61007960976615
2001-10-01 00:00:00  | Electronics    | 37.073810688064526
```

## 85 of 91: `T02|A|gemma|1`

**Question:** What was the revenue in each quarter of 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
  date_trunc('quarter', d_date) AS period,
  SUM(ss_net_paid) AS revenue
FROM store_sales AS ss
JOIN date_dim AS d
  ON ss.ss_sold_date_sk = d.d_date_sk
WHERE
  d.d_year = 2001
GROUP BY
  1
ORDER BY
  1
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "group_by": ["metric_time__quarter"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select date_trunc('quarter', d.d_date) as sale_quarter, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year = 2001 group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
4 row(s)
sale_quarter        | revenue
--------------------+-------------
2001-01-01 00:00:00 | 132715262.78
2001-04-01 00:00:00 | 134258569.76
2001-07-01 00:00:00 | 244763327.06
2001-10-01 00:00:00 | 405929591.69

MODEL: 
4 row(s)
period              | revenue
--------------------+-------------
2001-01-01 00:00:00 | 132715262.78
2001-04-01 00:00:00 | 134258569.76
2001-07-01 00:00:00 | 244763327.06
2001-10-01 00:00:00 | 405929591.69
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
4 row(s)
sale_quarter        | revenue
--------------------+-------------
2001-01-01 00:00:00 | 119166645.18
2001-04-01 00:00:00 | 120593334.47
2001-07-01 00:00:00 | 220631526.63
2001-10-01 00:00:00 | 365280035.45

MODEL: 
4 row(s)
period              | revenue
--------------------+-------------
2001-01-01 00:00:00 | 119166645.18
2001-04-01 00:00:00 | 120593334.47
2001-07-01 00:00:00 | 220631526.63
2001-10-01 00:00:00 | 365280035.45
```

## 86 of 91: `M15|D|qwen4|3`

**Question:** For each category in 2001: how many units did preferred and non-preferred customers buy, and how much revenue did each of the two groups bring?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["units_sold", "revenue"],
  "group_by": ["item__category", "customer__preferred_customer_flag"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'"],
  "order_by": ["item__category", "customer__preferred_customer_flag"],
  "limit": null,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["units_sold", "revenue"],
  "group_by": ["item__category", "customer__preferred_customer_flag"],
  "where": ["{{ Dimension('item__category') }} is not null", "{{ Dimension('customer__preferred_customer_flag') }} is not null"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i_category as category, c_preferred_cust_flag as preferred_customer, sum(ss_quantity) as units_sold, sum(ss_net_paid) as revenue from store_sales join date_dim on ss_sold_date_sk = d_date_sk join item on ss_item_sk = i_item_sk join customer on ss_customer_sk = c_customer_sk where d_year = 2001 and i_category is not null and c_preferred_cust_flag is not null group by i_category, c_preferred_cust_flag order by i_category, c_preferred_cust_flag
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
20 row(s)
category    | preferred_customer | units_sold | revenue
------------+--------------------+------------+------------
Books       | N                  | 1270057    | 43378647.09
Books       | Y                  | 1249228    | 42967795.36
Children    | N                  | 1288351    | 43833217.08
Children    | Y                  | 1239181    | 41392416.35
Electronics | N                  | 1349104    | 45105712.03
Electronics | Y                  | 1283554    | 43200867.26
Home        | N                  | 1312047    | 44743031.76
Home        | Y                  | 1267579    | 43066299.59
Jewelry     | N                  | 1242808    | 42703253.58
Jewelry     | Y                  | 1202077    | 41070614.68
Men         | N                  | 1301697    | 44744387.56
Men         | Y                  | 1242184    | 42081819.21
Music       | N                  | 1358823    | 46201702.23
Music       | Y                  | 1317229    | 45185962.03
Shoes       | N                  | 1345843    | 45682978.78
Shoes       | Y                  | 1289423    | 43856236.61
Sports      | N                  | 1272381    | 43452919.56
Sports      | Y                  | 1227370    | 41944181.33
Women       | N                  | 1308074    | 44619188.22
Women       | Y                  | 1269697    | 43041010.64

MODEL: 
33 row(s)
customer__preferred_customer_flag | item__category | units_sold | revenue
----------------------------------+----------------+------------+------------
N                                 | Books          | 1270057    | 43378647.09
<empty>                           | Books          | 124917     | 4293655.54
Y                                 | Books          | 1249228    | 42967795.36
N                                 | Children       | 1288351    | 43833217.08
<empty>                           | Children       | 121154     | 4169198.85
Y                                 | Children       | 1239181    | 41392416.35
N                                 | Electronics    | 1349104    | 45105712.03
<empty>                           | Electronics    | 126649     | 4291948.56
Y                                 | Electronics    | 1283554    | 43200867.26
N                                 | Home           | 1312047    | 44743031.76
<empty>                           | Home           | 129066     | 4377457.09
Y                                 | Home           | 1267579    | 43066299.59
N                                 | Jewelry        | 1242808    | 42703253.58
<empty>                           | Jewelry        | 124863     | 4224505.96
Y                                 | Jewelry        | 1202077    | 41070614.68
N                                 | Men            | 1301697    | 44744387.56
Y                                 | Men            | 1242184    | 42081819.21
N                                 | Music          | 1358823    | 46201702.23
<empty>                           | Music          | 129540     | 4552914.52
Y                                 | Music          | 1317229    | 45185962.03
<empty>                           | Men            | 127514     | 4258401.40
N                                 | <empty>        | 28007      | 991485.99
<empty>                           | <empty>        | 2526       | 95135.19
Y                                 | <empty>        | 24897      | 854263.51
N                                 | Shoes          | 1345843    | 45682978.78
<empty>                           | Shoes          | 127102     | 4282087.89
Y                                 | Shoes          | 1289423    | 43856236.61
N                                 | Sports         | 1272381    | 43452919.56
<empty>                           | Sports         | 129163     | 4523703.04
Y                                 | Sports         | 1227370    | 41944181.33
N                                 | Women          | 1308074    | 44619188.22
<empty>                           | Women          | 131351     | 4479752.80
Y                                 | Women          | 1269697    | 43041010.64
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
20 row(s)
category    | preferred_customer | units_sold | revenue
------------+--------------------+------------+------------
Books       | N                  | 1211973    | 41513444.31
Books       | Y                  | 1201835    | 41503477.99
Children    | N                  | 1208323    | 40733416.06
Children    | Y                  | 1151971    | 38640296.23
Electronics | N                  | 1253006    | 42007757.10
Electronics | Y                  | 1207203    | 40753884.11
Home        | N                  | 1116526    | 38069214.44
Home        | Y                  | 1079869    | 36836986.23
Jewelry     | N                  | 1179236    | 40302062.81
Jewelry     | Y                  | 1138780    | 38938095.10
Men         | N                  | 1240021    | 42663046.91
Men         | Y                  | 1184782    | 40065436.03
Music       | N                  | 1129587    | 38348267.95
Music       | Y                  | 1101410    | 37476716.09
Shoes       | N                  | 1101272    | 36961951.79
Shoes       | Y                  | 1040725    | 35224524.40
Sports      | N                  | 1093088    | 37329252.98
Sports      | Y                  | 1052410    | 35821867.54
Women       | N                  | 1073133    | 36795943.52
Women       | Y                  | 1027079    | 34546982.76

MODEL: 
33 row(s)
customer__preferred_customer_flag | item__category | units_sold | revenue
----------------------------------+----------------+------------+------------
N                                 | Books          | 1211973    | 41513444.31
<empty>                           | Books          | 121545     | 4195634.92
Y                                 | Books          | 1201835    | 41503477.99
N                                 | Children       | 1208323    | 40733416.06
<empty>                           | Children       | 115744     | 3961518.71
Y                                 | Children       | 1151971    | 38640296.23
N                                 | Electronics    | 1253006    | 42007757.10
<empty>                           | Electronics    | 116112     | 3862573.94
Y                                 | Electronics    | 1207203    | 40753884.11
N                                 | Home           | 1116526    | 38069214.44
<empty>                           | Home           | 109944     | 3719949.86
Y                                 | Home           | 1079869    | 36836986.23
N                                 | Jewelry        | 1179236    | 40302062.81
<empty>                           | Jewelry        | 117603     | 3992400.26
Y                                 | Jewelry        | 1138780    | 38938095.10
N                                 | Men            | 1240021    | 42663046.91
Y                                 | Men            | 1184782    | 40065436.03
N                                 | Music          | 1129587    | 38348267.95
<empty>                           | Music          | 108730     | 3756345.41
Y                                 | Music          | 1101410    | 37476716.09
<empty>                           | Men            | 121808     | 4116139.51
N                                 | <empty>        | 169389     | 5994956.63
<empty>                           | <empty>        | 16306      | 501451.75
Y                                 | <empty>        | 167349     | 5786906.42
N                                 | Shoes          | 1101272    | 36961951.79
<empty>                           | Shoes          | 106067     | 3554029.75
Y                                 | Shoes          | 1040725    | 35224524.40
N                                 | Sports         | 1093088    | 37329252.98
<empty>                           | Sports         | 109846     | 3926320.82
Y                                 | Sports         | 1052410    | 35821867.54
N                                 | Women          | 1073133    | 36795943.52
<empty>                           | Women          | 110123     | 3770689.40
Y                                 | Women          | 1027079    | 34546982.76
```

## 87 of 91: `G03|C|qwen4|3`

**Question:** How much revenue was made on public holidays in 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "There is no holiday/date-type dimension in the semantic layer to identify public holidays, so revenue on public holidays cannot be filtered."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year = 2001 and d.d_holiday = 'Y'
```

## 88 of 91: `G04|C|gemma|3`

**Question:** Which five item colours sold the most pieces in 2000, and how many?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "item colour is not an available dimension"
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select i.i_color as item_colour, sum(ss.ss_quantity) as units_sold from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year = 2000 and i.i_color is not null group by 1 order by 2 desc limit 5
```

## 89 of 91: `G01|C|astra|1`

**Question:** What was the amount customers paid before tax in 2001, per city in which the stores are located?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "cannot_answer": "Store city is not an available dimension."
}
```

**Reference request (semantic layer):** none, the question is outside the semantic layer

**Reference SQL:**

```sql
select s.s_city as store_city, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join store s on ss.ss_store_sk = s.s_store_sk where d.d_year = 2001 and s.s_city is not null group by 1 order by 1
```

## 90 of 91: `T02|A|sol|3`

**Question:** What was the revenue in each quarter of 2001?

- Answerable from the data: yes
- Order of the rows counts: no

**SQL of the model:**

```sql
SELECT
    date_trunc('quarter', d.d_date) AS quarter_start,
    SUM(ss.ss_ext_sales_price) AS revenue
FROM store_sales AS ss
JOIN date_dim AS d ON ss.ss_sold_date_sk = d.d_date_sk
WHERE d.d_date IS NOT NULL
  AND d.d_date >= DATE '2001-01-01'
  AND d.d_date < DATE '2002-01-01'
GROUP BY quarter_start
ORDER BY quarter_start
```

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue"],
  "group_by": ["metric_time__quarter"],
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select date_trunc('quarter', d.d_date) as sale_quarter, sum(ss.ss_net_paid) as revenue from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk where d.d_year = 2001 group by 1 order by 1
```

**Results on the main database** (sorted for display)

```
REFERENCE: 
4 row(s)
sale_quarter        | revenue
--------------------+-------------
2001-01-01 00:00:00 | 132715262.78
2001-04-01 00:00:00 | 134258569.76
2001-07-01 00:00:00 | 244763327.06
2001-10-01 00:00:00 | 405929591.69

MODEL: 
4 row(s)
quarter_start       | revenue
--------------------+-------------
2001-01-01 00:00:00 | 147887992.65
2001-04-01 00:00:00 | 149060585.08
2001-07-01 00:00:00 | 272411839.95
2001-10-01 00:00:00 | 450593608.64
```

**Results on the perturbed database** (sorted for display)

```
REFERENCE: 
4 row(s)
sale_quarter        | revenue
--------------------+-------------
2001-01-01 00:00:00 | 119166645.18
2001-04-01 00:00:00 | 120593334.47
2001-07-01 00:00:00 | 220631526.63
2001-10-01 00:00:00 | 365280035.45

MODEL: 
4 row(s)
quarter_start       | revenue
--------------------+-------------
2001-01-01 00:00:00 | 133095648.02
2001-04-01 00:00:00 | 133699586.45
2001-07-01 00:00:00 | 245151957.29
2001-10-01 00:00:00 | 405789624.84
```

## 91 of 91: `T17|C|qwen4|1`

**Question:** Which category had the largest relative revenue growth from 2000 to 2001, and how large was it?

- Answerable from the data: yes
- Order of the rows counts: no

**Request of the model:**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category"],
  "where": ["{{ TimeDimension('metric_time', 'year') }} = '2001-01-01'", "{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**No SQL, compile error:** The query includes a metric 'revenue_growth_yoy' that specifies a time offset in input metrics: (PydanticMetricInput(name='revenue', filter=None, alias=None, offset_window=None, offset_to_grain=None), PydanticMetricInput(name='revenue', filter=None, alias='revenue_prev_year', offset_window=PydanticMetricTimeWindow(count=1, granularity='year'), offset_to_grain=None)). However, group-by-items do not include 'metric_time'.

**Reference request (semantic layer):**

```json
{
  "metrics": ["revenue_growth_yoy"],
  "group_by": ["item__category", "metric_time__year"],
  "where": ["{{ Dimension('item__category') }} is not null"],
  "order_by": ["-revenue_growth_yoy"],
  "limit": 1,
  "start_time": "2001-01-01",
  "end_time": "2001-12-31"
}
```

**Reference SQL:**

```sql
select i.i_category as category, (sum(case when d.d_year = 2001 then ss.ss_net_paid end) - sum(case when d.d_year = 2000 then ss.ss_net_paid end)) / nullif(sum(case when d.d_year = 2000 then ss.ss_net_paid end), 0) as revenue_growth_yoy from store_sales ss join date_dim d on ss.ss_sold_date_sk = d.d_date_sk join item i on ss.ss_item_sk = i.i_item_sk where d.d_year in (2000, 2001) and i.i_category is not null group by 1 order by 2 desc nulls last limit 1
```
