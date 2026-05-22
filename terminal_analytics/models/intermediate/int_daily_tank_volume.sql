-- Collapse hourly readings to one end-of-day snapshot per tank per day.
-- The last reading of each calendar day is used as the closing inventory figure,
-- matching standard tank inventory reporting convention.

with readings as (
    select * from {{ ref('stg_tank_readings') }}
),

ranked as (
    select
        *,
        row_number() over (
            partition by tank_id, reading_date
            order by reading_datetime desc
        ) as rn
    from readings
),

daily as (
    select
        tank_id,
        reading_date,
        volume_m3               as closing_volume_m3,
        temperature_celsius     as closing_temp_c,
        count(*) over (
            partition by tank_id, reading_date
        )                       as hourly_reading_count
    from ranked
    where rn = 1
)

select * from daily
