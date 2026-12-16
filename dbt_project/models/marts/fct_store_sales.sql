-- One row per item on a sales ticket (grain of TPC-DS store_sales).
select
    cast(ss.ss_ticket_number as varchar) || '-' || cast(ss.ss_item_sk as varchar) as sale_id,
    cast(d.d_date as timestamp) as sold_date,
    ss.ss_ticket_number,
    ss.ss_item_sk,
    ss.ss_customer_sk,
    ss.ss_store_sk,
    ss.ss_promo_sk,
    ss.ss_quantity,
    ss.ss_sales_price,
    ss.ss_ext_sales_price,
    ss.ss_net_paid,
    ss.ss_net_profit,
    ss.ss_ext_discount_amt,
    ss.ss_coupon_amt,
from {{ source('tpcds', 'store_sales') }} as ss
left join {{ source('tpcds', 'date_dim') }} as d
    on ss.ss_sold_date_sk = d.d_date_sk
