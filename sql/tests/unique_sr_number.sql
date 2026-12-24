-- Fails if any request appears more than once.
select sr_number, count(*) as copies
from fct_requests
group by 1
having count(*) > 1;
