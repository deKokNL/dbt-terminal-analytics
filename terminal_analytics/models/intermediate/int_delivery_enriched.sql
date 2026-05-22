-- Wide delivery table: joins deliveries with product, tank, and customer dimension data.
-- Also derives weight, month/year integers, and implied revenue inputs for downstream marts.

with deliveries as (
    select * from {{ ref('stg_deliveries') }}
),

products as (
    select * from {{ ref('stg_products') }}
),

tanks as (
    select * from {{ ref('stg_tanks') }}
),

customers as (
    select * from {{ ref('stg_customers') }}
),

enriched as (
    select
        d.delivery_id,
        d.direction,
        d.volume_m3,
        d.volume_m3 * p.density_kg_l * 1000        as weight_kg,
        d.delivery_datetime,
        d.delivery_date,
        d.mode,
        d.vessel_name,

        p.product_id,
        p.product_name,
        p.category                                  as product_category,
        p.density_kg_l,

        t.tank_id,
        t.tank_name,
        t.tank_location,

        c.customer_id,
        c.customer_name,
        c.country                                   as customer_country,
        c.sector                                    as customer_sector,

        date_trunc('month', d.delivery_date)        as delivery_month,
        date_trunc('year',  d.delivery_date)        as delivery_year,
        extract(year  from d.delivery_date)         as year_num,
        extract(month from d.delivery_date)         as month_num,
        extract(quarter from d.delivery_date)       as quarter_num
    from deliveries d
    left join products  p on d.product_id  = p.product_id
    left join tanks     t on d.tank_id     = t.tank_id
    left join customers c on d.customer_id = c.customer_id
)

select * from enriched
