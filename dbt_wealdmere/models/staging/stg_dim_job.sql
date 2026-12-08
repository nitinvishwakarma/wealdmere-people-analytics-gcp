select
    job_id,
    job_title,
    job_family,
    grade_id,
    is_manager
from {{ source('wealdmere_silver', 'dim_job') }}