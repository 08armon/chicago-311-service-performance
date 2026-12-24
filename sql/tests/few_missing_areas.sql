-- Fails if more than 1% of requests have no community area.
select avg(cast(community_area is null as integer)) as share_missing
from fct_requests
having avg(cast(community_area is null as integer)) > 0.01;
