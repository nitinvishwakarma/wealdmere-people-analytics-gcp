select
    response_id,
    survey_wave,
    wave_close_date,
    location_id,
    survey_group,
    tenure_band,
    enps_score,
    q_rota_hours,
    q_fair_pay,
    q_career,
    q_manager,
    q_wellbeing
from {{ source('wealdmere_silver', 'fact_engagement_survey') }}