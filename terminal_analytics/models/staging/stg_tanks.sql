with source as (
    select * from {{ source('raw', 'tanks') }}
),

renamed as (
    select
        tank_id,
        name            as tank_name,
        capacity_m3     as capacity_m3,
        product_id,
        location        as tank_location
    from source
)

select * from renamed
