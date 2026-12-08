select
    absence_id,
    employee_id,
    location_id,
    shift,
    start_date,
    end_date,
    duration_working_days,
    working_days_lost,
    absence_reason,
    is_long_term,
    is_open
from {{ source('wealdmere_silver', 'fact_absence') }}