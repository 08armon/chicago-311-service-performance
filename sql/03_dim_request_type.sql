-- The 12 studied request types, with chart labels and program groups.
create or replace table dim_request_type as
select sr_type, short_label, program
from read_csv('data/reference/request_types.csv', header = true);
