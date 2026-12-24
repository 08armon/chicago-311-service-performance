-- The requests that count: studied types only, no duplicates or legacy records,
-- no January-February 2019 start-up months, no entries made by city staff
-- (crews logging work they found and finished themselves), only Completed or Open
-- requests, and no impossible close times.
-- is_quick_close marks requests closed within an hour of opening; they stay in volume
-- counts but are left out of time-to-close measures.
create or replace table int_requests as
select
    r.sr_number, r.sr_type, t.short_label, t.program,
    r.owner_department, r.status, r.origin, r.origin_group,
    r.created_at, r.closed_at,
    cast(r.created_at as date)                                 as created_date,
    r.community_area, r.ward, r.latitude, r.longitude,
    r.status = 'Completed'                                     as is_completed,
    date_diff('second', r.created_at, r.closed_at) / 86400.0   as days_to_close,
    coalesce(date_diff('second', r.created_at, r.closed_at) < 3600, false) as is_quick_close,
    r.created_at < s.kpi_cutoff                                as in_kpi_window
from stg_requests r
join dim_request_type t using (sr_type)
cross join settings s
where not r.is_duplicate
  and not r.is_legacy
  and r.created_at >= s.analysis_start
  and r.origin_group <> 'City staff'
  and r.status in ('Completed', 'Open')
  and (r.closed_at is null or r.closed_at >= r.created_at);
