with base as (
    select *
    from {{ ref('int_headcount_enriched') }}
    where reset_period in ('Pre-Reset', 'Post-Reset')
)

select
    site_type,
    reset_period,
    count(distinct month_end_date) as months_in_period,
    countif(headcount_flag) as colleague_month_rows,
    round(safe_divide(countif(headcount_flag), count(distinct month_end_date)), 1) as avg_monthly_headcount,
    countif(is_voluntary_leaver) as voluntary_leavers,
    round(
        safe_divide(countif(is_voluntary_leaver), countif(headcount_flag)) * 12 * 100,
        2
    ) as annualised_vol_turnover_pct
from base
group by site_type, reset_period
order by site_type, reset_period desc