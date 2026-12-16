{{ config(materialized='table') }}
-- Daily time spine required by MetricFlow; covers the TPC-DS date range.
select cast(range as timestamp) as date_day
from range(date '1998-01-01', date '2004-01-01', interval 1 day)
