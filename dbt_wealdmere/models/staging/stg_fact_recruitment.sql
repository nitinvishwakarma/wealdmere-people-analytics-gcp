select
    requisition_id,
    location_id,
    job_id,
    recruitment_source,
    opened_date,
    filled_date,
    days_to_fill,
    status,
    applications,
    screened,
    interviewed,
    offers,
    offers_accepted,
    hired_employee_id
from {{ source('wealdmere_silver', 'fact_recruitment') }}