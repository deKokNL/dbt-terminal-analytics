with source as (
    select * from {{ source('raw', 'tank_readings') }}
),

renamed as (
    select
        reading_id,
        tank_id,
        cast(datetime           as timestamp) as reading_datetime,
        cast(datetime           as date)      as reading_date,
        extract(hour from datetime)           as reading_hour,
        cast(volume_m3          as double)    as volume_m3,
        cast(temperature_celsius as double)   as temperature_celsius
    from source
)

select * from renamed
