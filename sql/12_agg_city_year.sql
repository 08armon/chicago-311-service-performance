-- Citywide yearly scorecard by request type (2019 covers March to December only).
create or replace table agg_city_year as
select
    year(created_at)                                                                     as year,
    program,
    sr_type,
    short_label,
    count(*)                                                                             as requests,
    avg(cast(is_quick_close as integer))                                                 as quick_close_share,
    median(days_to_close) filter (where is_completed and not is_quick_close)             as median_days,
    quantile_cont(days_to_close, 0.9) filter (where is_completed and not is_quick_close) as p90_days,
    avg(cast(is_on_time as integer))                                                     as on_time_share,
    avg(cast(over_90_days as integer))                                                   as over_90_share
from fct_requests
group by all
order by 1, 3;
