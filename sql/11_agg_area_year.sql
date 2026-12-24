-- Community area x year x request type.
create or replace table agg_area_year as
select
    community_area,
    a.community_name,
    a.income_quintile,
    year(f.created_at)                                                            as year,
    f.sr_type,
    f.short_label,
    count(*)                                                                      as requests,
    round(1000.0 * count(*) / any_value(a.population), 1)                         as requests_per_1000,
    median(f.days_to_close) filter (where f.is_completed and not f.is_quick_close) as median_days,
    avg(cast(f.is_on_time as integer))                                            as on_time_share
from fct_requests f
join dim_community_area a using (community_area)
group by all
order by 4, 1, 5;
