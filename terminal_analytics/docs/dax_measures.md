# DAX Measures — Terminal Analytics

All measures assume the 4 mart tables are imported into Power BI as-is.
Date intelligence measures require a `dim_date` date dimension table (see Power Query snippet at the end of this file).

---

## Page 1 — Executive Overview

```dax
Total Volume m3 =
SUM(mart_throughput[total_volume_m3])
```

```dax
Inbound Volume m3 =
CALCULATE(
    [Total Volume m3],
    mart_throughput[direction] = "inbound"
)
```

```dax
Outbound Volume m3 =
CALCULATE(
    [Total Volume m3],
    mart_throughput[direction] = "outbound"
)
```

```dax
YTD Throughput m3 =
CALCULATE(
    [Total Volume m3],
    DATESYTD(dim_date[Date])
)
```

```dax
Active Customer Count =
DISTINCTCOUNT(mart_delivery_performance[customer_id])
```

```dax
Total Implied Revenue USD =
SUM(mart_product_mix[implied_revenue_usd])
```

```dax
YTD Implied Revenue USD =
CALCULATE(
    [Total Implied Revenue USD],
    DATESYTD(dim_date[Date])
)
```

---

## Page 2 — Tank Utilisation

```dax
Avg Utilisation % =
AVERAGE(mart_tank_utilisation[utilisation_pct])
```

```dax
Max Utilisation % =
MAX(mart_tank_utilisation[utilisation_pct])
```

```dax
Min Utilisation % =
MIN(mart_tank_utilisation[utilisation_pct])
```

```dax
Near-Full Days =
CALCULATE(
    COUNTROWS(mart_tank_utilisation),
    mart_tank_utilisation[utilisation_band] = "Near Full"
)
```

```dax
Critical Low Days =
CALCULATE(
    COUNTROWS(mart_tank_utilisation),
    mart_tank_utilisation[utilisation_band] = "Critical Low"
)
```

```dax
Fleet Avg Utilisation % =
AVERAGEX(
    VALUES(mart_tank_utilisation[tank_id]),
    CALCULATE(AVERAGE(mart_tank_utilisation[utilisation_pct]))
)
```

---

## Page 3 — Throughput & Logistics

```dax
MoM Volume Change % =
VAR CurrentMonth = [Total Volume m3]
VAR PrevMonth =
    CALCULATE(
        [Total Volume m3],
        DATEADD(dim_date[Date], -1, MONTH)
    )
RETURN
    DIVIDE(CurrentMonth - PrevMonth, PrevMonth)
```

```dax
Rolling 3M Avg Volume m3 =
CALCULATE(
    [Total Volume m3],
    DATESINPERIOD(dim_date[Date], LASTDATE(dim_date[Date]), -3, MONTH)
) / 3
```

```dax
Vessel Volume m3 =
CALCULATE(
    [Total Volume m3],
    mart_throughput[mode] = "vessel"
)
```

```dax
Truck Volume m3 =
CALCULATE(
    [Total Volume m3],
    mart_throughput[mode] = "truck"
)
```

```dax
Vessel Share % =
DIVIDE([Vessel Volume m3], [Total Volume m3])
```

```dax
Delivery Count =
COUNTROWS(mart_delivery_performance)
```

```dax
Avg Volume per Delivery m3 =
DIVIDE([Total Volume m3], [Delivery Count])
```

---

## Page 4 — Product Mix & Revenue

```dax
Chemicals Volume m3 =
CALCULATE(
    [Total Volume m3],
    mart_throughput[product_category] = "chemicals"
)
```

```dax
Biofuels Volume m3 =
CALCULATE(
    [Total Volume m3],
    mart_throughput[product_category] = "biofuels"
)
```

```dax
Base Oils Volume m3 =
CALCULATE(
    [Total Volume m3],
    mart_throughput[product_category] = "base oils"
)
```

```dax
Revenue by Category =
CALCULATE(
    [Total Implied Revenue USD],
    ALLEXCEPT(mart_product_mix, mart_product_mix[product_category])
)
```

```dax
Rolling 3M Revenue USD =
CALCULATE(
    [Total Implied Revenue USD],
    DATESINPERIOD(dim_date[Date], LASTDATE(dim_date[Date]), -3, MONTH)
)
```

```dax
MoM Revenue Change % =
VAR Current = [Total Implied Revenue USD]
VAR Previous =
    CALCULATE(
        [Total Implied Revenue USD],
        DATEADD(dim_date[Date], -1, MONTH)
    )
RETURN
    DIVIDE(Current - Previous, Previous)
```

---

## Page 5 — Delivery Drill-Through

```dax
Avg Days Between Deliveries =
AVERAGEX(
    FILTER(
        mart_delivery_performance,
        mart_delivery_performance[days_since_last_delivery] <> BLANK()
    ),
    mart_delivery_performance[days_since_last_delivery]
)
```

```dax
Busiest Month Deliveries =
MAXX(
    SUMMARIZE(
        mart_delivery_performance,
        mart_delivery_performance[delivery_month],
        "MonthCount", COUNTROWS(mart_delivery_performance)
    ),
    [MonthCount]
)
```

---

## Power Query: dim_date Date Dimension

Paste this into Power Query (Home → New Source → Blank Query → Advanced Editor):

```powerquery
let
    StartDate  = #date(2023, 1, 1),
    EndDate    = #date(2024, 12, 31),
    DayCount   = Duration.Days(EndDate - StartDate) + 1,
    DateList   = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),
    TableFromList = Table.FromList(DateList, Splitter.SplitByNothing()),
    #"Renamed Columns" = Table.RenameColumns(TableFromList, {{"Column1", "Date"}}),
    #"Changed Type" = Table.TransformColumnTypes(#"Renamed Columns", {{"Date", type date}}),
    #"Added Year" = Table.AddColumn(#"Changed Type", "Year", each Date.Year([Date]), Int64.Type),
    #"Added Month" = Table.AddColumn(#"Added Year", "MonthNum", each Date.Month([Date]), Int64.Type),
    #"Added MonthName" = Table.AddColumn(#"Added Month", "MonthName", each Date.ToText([Date], "MMM"), type text),
    #"Added Quarter" = Table.AddColumn(#"Added MonthName", "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date])), type text),
    #"Added MonthStart" = Table.AddColumn(#"Added Quarter", "MonthStart", each Date.StartOfMonth([Date]), type date),
    #"Added IsWeekend" = Table.AddColumn(#"Added MonthStart", "IsWeekend", each Date.DayOfWeek([Date]) >= 5, type logical)
in
    #"Added IsWeekend"
```

Mark the `Date` column as a Date Table in Power BI (Table Tools → Mark as Date Table) and connect it to the date fields in all 4 mart tables.
