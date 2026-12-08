with survey as (
    select
        s.survey_wave,
        s.wave_close_date,
        l.location_id,
        l.site_name,
        l.site_type,
        s.enps_score,
        s.q_rota_hours,
        s.q_fair_pay,
        s.q_career,
        s.q_manager,
        s.q_wellbeing
    from {{ ref('stg_fact_engagement_survey') }} s
    inner join {{ ref('stg_dim_location') }} l on s.location_id = l.location_id
)

select
    survey_wave,
    wave_close_date,
    location_id,
    site_name,
    site_type,
    count(*) as response_count,
    count(*) >= 10 as is_reportable_site,
    case
        when count(*) >= 10 then round(
            (safe_divide(countif(enps_score >= 9), count(*))
             - safe_divide(countif(enps_score <= 6), count(*))) * 100,
            1
        )
    end as enps,
    case when count(*) >= 10 then round(avg(q_rota_hours), 2) end as avg_q_rota_hours,
    case when count(*) >= 10 then round(avg(q_fair_pay), 2) end as avg_q_fair_pay,
    case when count(*) >= 10 then round(avg(q_wellbeing), 2) end as avg_q_wellbeing
from survey
group by survey_wave, wave_close_date, location_id, site_name, site_type
order by wave_close_date, site_type, site_name