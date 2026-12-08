select
    grade_id,
    grade_code,
    level_name,
    band_min_2023_24,
    band_max_2023_24,
    band_min_2024_25,
    band_max_2024_25,
    band_min_2025_26,
    band_max_2025_26,
    band_min_2026_27,
    band_max_2026_27
from {{ source('wealdmere_silver', 'dim_grade') }}