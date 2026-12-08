select
    date_id,
    date as calendar_date,
    year,
    quarter_label,
    quarter_of_year,
    month_number,
    month_name,
    year_month,
    month_end_date,
    is_month_end,
    uk_financial_year,
    day_of_week,
    is_weekday,
    reset_period
from {{ source('wealdmere_silver', 'dim_date') }}