select
    employee_id,
    gender,
    age_band_at_hire,
    contract_type,
    employment_type,
    work_pattern,
    shift,
    hire_date,
    termination_date,
    leaver_type,
    leaver_reason,
    recruitment_source,
    manager_employee_id,
    location_id as latest_location_id,
    job_id as latest_job_id
from {{ source('wealdmere_silver', 'dim_employee') }}