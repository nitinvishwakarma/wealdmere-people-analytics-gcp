with cohort as (
    select
        employee_id,
        recruitment_source,
        hire_date,
        termination_date,
        leaver_type,
        date_diff(termination_date, hire_date, day) as tenure_days_at_exit
    from {{ ref('stg_dim_employee') }}
    where hire_date between date '2024-01-01' and date '2025-09-30'
)

select
    recruitment_source,
    count(*) as cohort_hires,
    countif(leaver_type = 'Voluntary' and tenure_days_at_exit <= 365) as first_year_vol_leavers,
    round(
        safe_divide(
            countif(leaver_type = 'Voluntary' and tenure_days_at_exit <= 365),
            count(*)
        ) * 100,
        2
    ) as first_year_resignation_rate_pct
from cohort
group by recruitment_source
order by first_year_resignation_rate_pct desc