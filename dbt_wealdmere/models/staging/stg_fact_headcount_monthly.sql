select
    snapshot_id,
    month_end_date,
    employee_id,
    location_id,
    job_id,
    shift,
    age_band,
    tenure_months,
    contracted_hours_per_week,
    fte,
    base_salary_fte,
    hourly_rate,
    headcount_flag,
    available_working_days,
    performance_rating,
    manager_employee_id
from {{ source('wealdmere_silver', 'fact_headcount_monthly') }}