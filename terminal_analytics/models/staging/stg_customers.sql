with source as (
    select * from {{ source('raw', 'customers') }}
),

renamed as (
    select
        customer_id,
        name            as customer_name,
        country,
        sector
    from source
)

select * from renamed
