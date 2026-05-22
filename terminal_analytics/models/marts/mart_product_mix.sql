-- Monthly product mix: volume share and implied storage revenue by product category and direction.
-- Notional tariff rates (USD/m3) are illustrative only and do not represent actual market rates.
-- They are included to demonstrate revenue attribution modelling for a portfolio context.

with enriched as (
    select * from {{ ref('int_delivery_enriched') }}
),

monthly_product as (
    select
        delivery_month,
        year_num,
        month_num,
        quarter_num,
        product_category,
        direction,

        sum(volume_m3)      as total_volume_m3,
        sum(weight_kg)      as total_weight_kg,
        count(delivery_id)  as delivery_count
    from enriched
    group by
        delivery_month,
        year_num,
        month_num,
        quarter_num,
        product_category,
        direction
),

with_share_and_revenue as (
    select
        delivery_month,
        year_num,
        month_num,
        quarter_num,
        product_category,
        direction,
        total_volume_m3,
        total_weight_kg,
        delivery_count,

        -- Volume share within the same month and direction
        round(
            total_volume_m3 / nullif(
                sum(total_volume_m3) over (partition by delivery_month, direction),
                0
            ),
            4
        )                                                               as volume_share_pct,

        -- Implied storage/handling revenue at notional tariffs (USD per m3)
        total_volume_m3 * case product_category
            when 'chemicals'  then 8.50
            when 'biofuels'   then 6.00
            when 'base oils'  then 7.25
            else 5.00
        end                                                             as implied_revenue_usd
    from monthly_product
)

select * from with_share_and_revenue
