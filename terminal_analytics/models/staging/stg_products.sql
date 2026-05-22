with source as (
    select * from {{ source('raw', 'products') }}
),

renamed as (
    select
        product_id,
        name            as product_name,
        category,
        cast(density_kg_l as double) as density_kg_l
    from source
)

select * from renamed
