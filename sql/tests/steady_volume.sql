-- Fails if a type has a year below a quarter of its average, or is missing a year.
-- 2019 covers March to December only.
with yearly as (
    select sr_type, year(created_at) as yr, count(*) as n
    from fct_requests
    where year(created_at) between 2019 and 2025
    group by all
),
stats as (
    select sr_type, avg(n) as avg_n, count(*) as years
    from yearly
    group by 1
)
select y.sr_type, y.yr, y.n
from yearly y
join stats s using (sr_type)
where y.n < 0.25 * s.avg_n
union all
select sr_type, null, years
from stats
where years < 7;
