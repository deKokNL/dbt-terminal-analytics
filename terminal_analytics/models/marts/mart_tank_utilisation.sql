-- Daily tank utilisation: closing volume as a percentage of capacity, per tank per day.
-- Bands (Near Full / Normal / Low / Critical Low) enable conditional formatting in Power BI
-- without needing DAX SWITCH logic on every visual.

with daily_volumes as (
    select * from {{ ref('int_daily_tank_volume') }}
),

tanks as (
    select * from {{ ref('stg_tanks') }}
),

products as (
    select * from {{ ref('stg_products') }}
),

utilisation as (
    select
        dv.reading_date,
        dv.tank_id,
        t.tank_name,
        t.tank_location,
        t.capacity_m3,
        p.product_id,
        p.product_name,
        p.category                                                      as product_category,
        dv.closing_volume_m3,
        dv.closing_temp_c,
        dv.hourly_reading_count,

        round(dv.closing_volume_m3 / t.capacity_m3, 4)                 as utilisation_pct,

        case
            when dv.closing_volume_m3 / t.capacity_m3 >= 0.90 then 'Near Full'
            when dv.closing_volume_m3 / t.capacity_m3 >= 0.50 then 'Normal'
            when dv.closing_volume_m3 / t.capacity_m3 >= 0.20 then 'Low'
            else 'Critical Low'
        end                                                             as utilisation_band,

        date_trunc('month', dv.reading_date)                           as reading_month,
        extract(year  from dv.reading_date)                            as year_num,
        extract(month from dv.reading_date)                            as month_num,
        extract(quarter from dv.reading_date)                          as quarter_num
    from daily_volumes dv
    left join tanks    t on dv.tank_id   = t.tank_id
    left join products p on t.product_id = p.product_id
)

select * from utilisation
