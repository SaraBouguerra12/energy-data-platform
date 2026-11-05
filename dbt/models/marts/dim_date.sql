with days as (
    select cast(unnest(generate_series(date '2012-12-31', date '2026-12-31', interval 1 day)) as date) as date_day
)
select
    date_day,
    extract(year from date_day) as year,
    extract(month from date_day) as month,
    extract(isodow from date_day) as iso_weekday,
    extract(isodow from date_day) in (6, 7) as is_weekend
from days
