with headcount as (
    select * from {{ ref('stg_fact_headcount_monthly') }}
),

employees as (
    select * from {{ ref('stg_dim_employee') }}
),

locations as (
    select * from {{ ref('stg_dim_location') }}
),

jobs as (
    select * from {{ ref('stg_dim_job') }}
),

dates as (
    select * from {{ ref('stg_dim_date') }}
)

select
    h.snapshot_id,
    h.month_end_date,
    d.year_month,
    d.year,
    d.quarter_label,
    d.quarter_of_year,
    d.uk_financial_year,
    d.reset_period,

    h.employee_id,
    e.gender,
    e.contract_type,
    e.employment_type,
    e.recruitment_source,
    e.hire_date,
    e.termination_date,
    e.leaver_type,
    e.leaver_reason,

    h.location_id,
    l.site_code,
    l.site_name,
    l.site_type,
    l.region,
    l.store_format,

    h.job_id,
    j.job_title,
    j.job_family,
    j.grade_id,
    j.is_manager,

    h.shift,
    h.age_band,
    h.tenure_months,
    h.contracted_hours_per_week,
    h.fte,
    h.base_salary_fte,
    h.hourly_rate,
    h.headcount_flag,
    h.available_working_days,
    h.performance_rating,

    -- Derived leaver flags (solving the missing leaver_flag requirement)
    coalesce(
        e.termination_date is not null
        and h.month_end_date = last_day(e.termination_date, month),
        false
    ) as is_leaver_month,

    coalesce(
        e.termination_date is not null
        and h.month_end_date = last_day(e.termination_date, month)
        and e.leaver_type = 'Voluntary',
        false
    ) as is_voluntary_leaver

from headcount h
inner join employees e on h.employee_id = e.employee_id
inner join locations l on h.location_id = l.location_id
inner join jobs j on h.job_id = j.job_id
inner join dates d on h.month_end_date = d.calendar_date