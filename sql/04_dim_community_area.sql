-- The 77 community areas with CMAP population and median household income,
-- joined on the area number, split into income quintiles (1 = lowest income).
create or replace table dim_community_area as
with areas as (
    select cast(community_area as integer) as community_area,
           community_name                  as city_name
    from read_csv('data/reference/community_areas.csv', header = true)
),
income as (
    select cast(community_area as integer) as community_area,
           community_name,
           cast(population as integer)     as population,
           cast(median_income as double)   as median_income
    from read_csv('data/reference/cca_income.csv', header = true)
)
select a.community_area,
       coalesce(i.community_name, a.city_name)  as community_name,
       i.population,
       i.median_income,
       ntile(5) over (order by i.median_income) as income_quintile
from areas a
left join income i using (community_area)
order by a.community_area;
