-- Each type's benchmark: the median days to close for completed 2023 requests
-- (quick closes excluded), rounded up to whole days.
create or replace table type_benchmarks as
select sr_type,
       ceil(median(days_to_close)) as benchmark_days
from int_requests
where is_completed and not is_quick_close and year(created_at) = 2023
group by sr_type;
