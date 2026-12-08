with snapshot_apr_2026 as (
    select
        h.employee_id,
        h.gender,
        h.site_type,
        g.grade_code,
        g.level_name,
        h.hourly_rate
    from {{ ref('int_headcount_enriched') }} h
    inner join {{ ref('stg_dim_grade') }} g on h.grade_id = g.grade_id
    where h.month_end_date = date '2026-04-30'
      and h.headcount_flag = true
),

with_medians as (
    select
        *,
        percentile_cont(hourly_rate, 0.5) over (partition by grade_code, gender) as median_hourly_rate
    from snapshot_apr_2026
)

select
    grade_code,
    level_name,
    gender,
    count(*) as headcount,
    round(any_value(median_hourly_rate), 2) as median_hourly_rate,
    round(avg(hourly_rate), 2) as mean_hourly_rate
from with_medians
group by grade_code, level_name, gender
order by grade_code, gender