# Power BI Report Structure — Terminal Analytics

Five-page report for a bulk liquid terminal. Each page targets a different audience: operations, commercial, logistics, finance, and drill-through detail.

---

## Page 1 — Executive Overview

**Audience:** Senior management, clients  
**Source tables:** `mart_throughput`, `mart_product_mix`, `mart_delivery_performance`

| Visual | Type | Fields | Notes |
|---|---|---|---|
| Total Throughput YTD | KPI Card | `YTD Throughput m3` | vs. prior year if available |
| Avg Fleet Utilisation % | KPI Card | `Fleet Avg Utilisation %` | From `mart_tank_utilisation` |
| Implied Revenue YTD | KPI Card | `YTD Implied Revenue USD` | Note: illustrative |
| Active Customers | KPI Card | `Active Customer Count` | |
| Monthly Volume (Inbound vs Outbound) | Line Chart | Month on X, `Inbound Volume m3` & `Outbound Volume m3` on Y | 24-month trend |
| Volume by Product Category | Clustered Bar | `product_category` on X, `Total Volume m3` on Y | |
| Year Slicer | Slicer | `dim_date[Year]` | |

---

## Page 2 — Tank Utilisation

**Audience:** Operations team, terminal managers  
**Source tables:** `mart_tank_utilisation`

| Visual | Type | Fields | Notes |
|---|---|---|---|
| Utilisation Heatmap | Matrix | Rows: `tank_name`, Cols: `MonthName`, Values: `Avg Utilisation %` | Conditional formatting: red = Near Full/Critical Low, green = Normal |
| Utilisation Over Time | Line Chart | Month on X, `Avg Utilisation %` on Y | Filter to selected tank via slicer |
| Avg Utilisation by Location | Horizontal Bar | `tank_location` on Y, `Avg Utilisation %` on X | |
| Near-Full Days | KPI Card | `Near-Full Days` | |
| Critical Low Days | KPI Card | `Critical Low Days` | |
| Tank Slicer | Slicer | `tank_name` | Multi-select |
| Product Category Slicer | Slicer | `product_category` | |
| Month Slicer | Slicer | `dim_date[MonthName]` | |

**Design note:** The heatmap is the hero visual on this page. Use a diverging colour scale with white at 50%, dark blue at 0%, dark red at 100%. This immediately communicates which tanks are near capacity and which are idle.

---

## Page 3 — Throughput & Logistics

**Audience:** Operations, logistics coordinators  
**Source tables:** `mart_throughput`, `mart_delivery_performance`

| Visual | Type | Fields | Notes |
|---|---|---|---|
| Inbound vs Outbound by Category | Stacked Bar | Month on X, volume bars stacked by `direction`, grouped by `product_category` | |
| Transport Mode Split | Donut Chart | `mode` as legend, `Total Volume m3` as values | |
| Volume + MoM Change | Line & Clustered Column | Month on X, volume bars, MoM % line on secondary axis | |
| Deliveries by Customer Country | Filled Map | `customer_country` as location, `Total Volume m3` as bubble size | Inbound only |
| Delivery Count | KPI Card | `Delivery Count` | |
| Avg Volume per Delivery | KPI Card | `Avg Volume per Delivery m3` | |
| Direction Slicer | Slicer | `direction` | |
| Mode Slicer | Slicer | `mode` | |
| Product Category Slicer | Slicer | `product_category` | |

---

## Page 4 — Product Mix & Revenue

**Audience:** Commercial team, finance  
**Source tables:** `mart_product_mix`

| Visual | Type | Fields | Notes |
|---|---|---|---|
| Volume Share by Category | 100% Stacked Bar | Month on X, `volume_share_pct` stacked by `product_category` | |
| Implied Revenue by Category | Area Chart | Month on X, `implied_revenue_usd` by `product_category` | Stacked areas |
| Revenue by Customer Sector | Treemap | `customer_sector` as group (from `mart_delivery_performance`), `implied_revenue_usd` as values | |
| Rolling 3M Revenue | KPI Card | `Rolling 3M Revenue USD` | |
| MoM Revenue Change | KPI Card | `MoM Revenue Change %` | Conditional icon: arrow up/down |
| Year Slicer | Slicer | `dim_date[Year]` | |
| Product Category Slicer | Slicer | `product_category` | |

**Design note:** Add a text box on this page: *"Revenue figures are based on illustrative notional tariff rates for demonstration purposes only."*

---

## Page 5 — Delivery Drill-Through

**Type:** Drill-Through page (right-click on any tank, product, or customer to navigate here)  
**Drill-through fields:** `tank_id`, `product_category`, `customer_id`  
**Source table:** `mart_delivery_performance`

| Visual | Type | Fields | Notes |
|---|---|---|---|
| Delivery Detail Table | Table | `delivery_datetime`, `direction`, `mode`, `vessel_name`, `volume_m3`, `weight_kg`, `customer_name`, `customer_country`, `days_since_last_delivery` | Sortable, full width |
| Volume Distribution | Histogram (column chart with bins) | `volume_m3` binned into 10 buckets | Shows delivery size profile |
| Deliveries by Day of Week | Bar Chart | Day of week on X, `Delivery Count` on Y | Use `WEEKDAY(delivery_date)` DAX |
| Deliveries by Month | Line Chart | `delivery_month` on X, `Delivery Count` on Y | |
| Avg Volume per Delivery | KPI Card | `Avg Volume per Delivery m3` | |
| Avg Days Between Deliveries | KPI Card | `Avg Days Between Deliveries` | |
| Back Button | Button | Navigate back to source page | Standard Power BI drill-through back button |

---

## Colour Palette

For a professional logistics/industrial look, use:

| Colour | Hex | Use |
|---|---|---|
| Dark blue | `#1B3A6B` | Primary bars, headers |
| Mid blue | `#3A7DBD` | Secondary elements |
| Orange | `#E87722` | Accent, highlights |
| Green | `#2E8B57` | Positive KPIs |
| Red | `#C0392B` | Negative KPIs, alerts |
| Light grey | `#F5F5F5` | Background panels |

This palette is common in industrial/energy sector BI reports and signals sector familiarity to terminal clients.
