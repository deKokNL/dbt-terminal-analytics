with source as (
    select * from {{ source('raw', 'deliveries') }}
),

renamed as (
    select
        delivery_id,
        tank_id,
        product_id,
        customer_id,
        direction,
        cast(volume_m3 as double)       as volume_m3,
        cast(datetime  as timestamp)    as delivery_datetime,
        cast(datetime  as date)         as delivery_date,
        mode,
        vessel_name
    from source
)

select * from renamed
