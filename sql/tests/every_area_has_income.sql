-- Fails if any community area did not get CMAP income data.
select community_area, community_name
from dim_community_area
where median_income is null or population is null;
