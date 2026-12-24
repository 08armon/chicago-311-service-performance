-- Fails if a type in request_types.csv has no 2023 benchmark (usually a misspelled name).
select t.sr_type
from dim_request_type t
left join type_benchmarks b using (sr_type)
where b.sr_type is null;
