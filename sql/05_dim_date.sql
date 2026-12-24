-- One row per calendar day, from the analysis start to the day before the pull date.
create or replace table dim_date as
with days as (
    select unnest(range(
        (select cast(analysis_start as timestamp) from settings),
        (select cast(pull_date as timestamp) from settings),
        interval 1 day
    )) as d
)
select cast(d as date)        as "date",
       year(d)                as year,
       quarter(d)             as quarter,
       month(d)               as month,
       strftime(d, '%Y-%m')   as year_month,
       strftime(d, '%b')      as month_name,
       dayofweek(d)           as weekday_num,     -- 0 = Sunday
       strftime(d, '%a')      as weekday_name
from days
order by 1;
