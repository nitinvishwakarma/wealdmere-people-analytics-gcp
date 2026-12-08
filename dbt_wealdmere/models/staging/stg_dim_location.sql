select
    location_id,
    site_code,
    site_name,
    site_type,
    region,
    store_format,
    planned_headcount,
    opened_date
from {{ source('wealdmere_silver', 'dim_location') }}