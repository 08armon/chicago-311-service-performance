-- Every downloaded row, as text. Types are set in the staging step.
create or replace table raw_requests as
select *
from read_csv('data/raw/311_*.csv', header = true, all_varchar = true, union_by_name = true);
