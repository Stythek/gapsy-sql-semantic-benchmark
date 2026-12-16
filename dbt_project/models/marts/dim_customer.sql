select * from {{ source('tpcds', 'customer') }}
