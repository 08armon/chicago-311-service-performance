-- One row per studied request, with its benchmark and two flags.
-- Both flags are blank for quick closes and for requests created after the KPI cutoff.
-- A request that is still open counts as late.
create or replace table fct_requests as
select
    i.*,
    b.benchmark_days,
    case when i.in_kpi_window and not i.is_quick_close
         then coalesce(i.is_completed and i.days_to_close <= b.benchmark_days, false) end as is_on_time,
    case when i.in_kpi_window and not i.is_quick_close
         then coalesce(i.days_to_close > 90, true) end                                 as over_90_days
from int_requests i
join type_benchmarks b using (sr_type);
