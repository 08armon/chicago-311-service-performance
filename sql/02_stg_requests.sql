-- One row per request, typed and cleaned.
-- If a request number ever appears twice, the most recently modified copy wins.
create or replace table stg_requests as
select
    sr_number,
    trim(sr_type)                                   as sr_type,
    owner_department,
    status,
    origin,
    case
        when origin in ('Phone Call', 'Phone') then 'Phone'
        when origin in ('Internet', 'Web', 'Mobile Device', 'E-Mail', 'Social Media')
          or origin ilike '%open311%' then 'Online or app'
        when origin in ('Alderman''s Office', 'ALDERMAN', 'State Representatives', 'Mayor''s Office')
          then 'Elected official'
        when origin in ('Mass Entry', 'Generated In House', 'City Department') then 'City staff'
        else 'Other'
    end                                             as origin_group,
    cast(created_date as timestamp)                 as created_at,
    cast(closed_date as timestamp)                  as closed_at,
    try_cast(community_area as integer)             as community_area,
    try_cast(ward as integer)                       as ward,
    coalesce(lower(duplicate) = 'true', false)      as is_duplicate,
    coalesce(lower(legacy_record) = 'true', false)  as is_legacy,
    parent_sr_number,
    try_cast(latitude as double)                    as latitude,
    try_cast(longitude as double)                   as longitude
from raw_requests
qualify row_number() over (partition by sr_number order by last_modified_date desc) = 1;
