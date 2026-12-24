-- Fails unless there are exactly 77 community areas.
select count(*) as areas
from dim_community_area
having count(*) <> 77;
