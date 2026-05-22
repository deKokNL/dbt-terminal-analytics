-- Monthly throughput aggregated by product category, direction, customer country, and transport mode.
-- Kept at medium grain (not fully collapsed) so Power BI slicers work across all dimensions
-- without pre-aggregating everything in SQL.

with enriched as (
    select * from {{ ref('int_delivery_enriched') }}
),

monthly as (
    select
        delivery_month,
        year_num,
        month_num,
        quarter_num,
        product_category,
        product_name,
        direction,
        customer_country,
        mode,

        count(delivery_id)              as delivery_count,
        sum(volume_m3)                  as total_volume_m3,
        sum(weight_kg)                  as total_weight_kg,
        count(distinct customer_id)     as unique_customers,
        count(distinct tank_id)         as tanks_used
    from enriched
    group by
        delivery_month,
        year_num,
        month_num,
        quarter_num,
        product_category,
        product_name,
        direction,
        customer_country,
        mode
)

select * from monthly
