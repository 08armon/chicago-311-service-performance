-- How many requests of each type were still open at the end of each month.
create or replace table agg_backlog as
with month_ends as (
    select distinct cast(date_trunc('month', "date") + interval 1 month as date) as month_end
    from dim_date
)
select m.month_end, f.sr_type, f.short_label, count(*) as open_requests
from month_ends m
join fct_requests f
  on f.created_at < m.month_end
 and coalesce(f.closed_at, timestamp '9999-12-31') >= m.month_end
where m.month_end <= (select pull_date from settings)
group by all
order by 1, 2;
