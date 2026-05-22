-- Delivery-level fact table for operational drill-through analysis.
-- Adds days_since_last_delivery per tank using a LAG window function,
-- enabling lead-time and delivery frequency analysis in Power BI.

with enriched as (
    select * from {{ ref('int_delivery_enriched') }}
),

with_lag as (
    select
        *,
        lag(delivery_datetime) over (
            partition by tank_id
            order by delivery_datetime
        )                                                           as prev_delivery_datetime
    from enriched
),

final as (
    select
        delivery_id,
        delivery_datetime,
        delivery_date,
        delivery_month,
        year_num,
        month_num,
        quarter_num,
        direction,
        mode,
        vessel_name,

        tank_id,
        tank_name,
        tank_location,

        product_id,
        product_name,
        product_category,

        volume_m3,
        weight_kg,

        customer_id,
        customer_name,
        customer_country,
        customer_sector,

        prev_delivery_datetime,

        -- Integer day difference; NULL for the first delivery per tank
        -- DuckDB returns an integer when subtracting two DATE values
        case
            when prev_delivery_datetime is not null
            then (delivery_date - cast(prev_delivery_datetime as date))
        end                                                         as days_since_last_delivery,

        case mode
            when 'vessel' then 'Maritime'
            else 'Road'
        end                                                         as transport_mode_group
    from with_lag
)

select * from final
