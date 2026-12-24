-- Month x request type: volume, speed and on-time share.
create or replace table agg_monthly_type as
select
    cast(date_trunc('month', created_at) as date)                                          as month,
    sr_type,
    short_label,
    count(*)                                                                               as requests,
    median(days_to_close) filter (where is_completed and not is_quick_close)               as median_days,
    quantile_cont(days_to_close, 0.9) filter (where is_completed and not is_quick_close)   as p90_days,
    avg(cast(is_on_time as integer))                                                       as on_time_share
from fct_requests
group by all
order by 1, 2;
