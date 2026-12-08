with absence_agg as (
    select
        l.site_type,
        a.shift,
        d.quarter_of_year,
        sum(a.working_days_lost) as working_days_lost,
        count(*) as absence_spells,
        countif(a.is_long_term) as long_term_spells
    from {{ ref('stg_fact_absence') }} a
    inner join {{ ref('stg_dim_location') }} l on a.location_id = l.location_id
    inner join {{ ref('stg_dim_date') }} d on a.start_date = d.calendar_date
    group by l.site_type, a.shift, d.quarter_of_year
),

headcount_agg as (
    select
        site_type,
        shift,
        quarter_of_year,
        sum(available_working_days) as available_working_days
    from {{ ref('int_headcount_enriched') }}
    group by site_type, shift, quarter_of_year
)

select
    h.site_type,
    h.shift,
    h.quarter_of_year,
    round(coalesce(a.working_days_lost, 0), 2) as working_days_lost,
    round(h.available_working_days, 2) as available_working_days,
    coalesce(a.absence_spells, 0) as absence_spells,
    coalesce(a.long_term_spells, 0) as long_term_spells,
    round(safe_divide(coalesce(a.working_days_lost, 0), h.available_working_days) * 100, 2) as absence_rate_pct
from headcount_agg h
left join absence_agg a
    on h.site_type = a.site_type
    and h.shift = a.shift
    and h.quarter_of_year = a.quarter_of_year
order by absence_rate_pct desc