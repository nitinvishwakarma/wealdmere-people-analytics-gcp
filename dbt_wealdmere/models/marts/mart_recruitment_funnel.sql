with reqs as (
    select
        r.requisition_id,
        r.recruitment_source,
        j.job_family,
        r.status,
        r.days_to_fill,
        r.applications,
        r.screened,
        r.interviewed,
        r.offers,
        r.offers_accepted
    from {{ ref('stg_fact_recruitment') }} r
    inner join {{ ref('stg_dim_job') }} j on r.job_id = j.job_id
    where r.recruitment_source != 'Internal'
),

medians as (
    select distinct
        recruitment_source,
        job_family,
        percentile_cont(days_to_fill, 0.5) over (
            partition by recruitment_source, job_family
        ) as median_days_to_fill
    from reqs
    where status in ('Filled', 'Offer Accepted')
)

select
    r.recruitment_source,
    r.job_family,
    count(*) as total_requisitions,
    countif(r.status in ('Filled', 'Offer Accepted')) as filled_or_accepted,
    sum(r.applications) as total_applications,
    sum(r.offers) as total_offers,
    sum(r.offers_accepted) as total_offers_accepted,
    round(safe_divide(sum(r.offers_accepted), sum(r.offers)) * 100, 2) as offer_acceptance_rate_pct,
    round(any_value(m.median_days_to_fill), 1) as median_days_to_fill
from reqs r
left join medians m
    on r.recruitment_source = m.recruitment_source
    and r.job_family = m.job_family
group by r.recruitment_source, r.job_family
order by r.recruitment_source, r.job_family