-- Fails if a request has a community area code outside 1-77.
select sr_number, community_area
from fct_requests
where community_area not between 1 and 77;
