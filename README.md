# Terminal Analytics — dbt + Power BI Portfolio Project

A production-quality analytics portfolio project for a **bulk liquid terminal** — a facility that stores and handles liquid products (chemicals, biofuels, base oils) in large storage tanks for shipping and industrial customers.

Built to demonstrate expertise in **data modelling, dbt, SQL, and BI development** to clients in the logistics and industrial sector.

---

## What This Project Demonstrates

- **dbt project** with a full staging → intermediate → marts layer hierarchy
- **DuckDB** as a lightweight, file-based analytical database — no server required
- **Realistic domain data** generated from first principles: inventory simulation, seasonal demand curves, product-tank coupling, vessel naming conventions
- **Power BI documentation**: DAX measures, data model design, and page-by-page report specification
- **WAT framework** (Workflows, Agents, Tools) for structured, reproducible data pipelines

---

## Tech Stack

| Layer | Technology |
|---|---|
| Database | DuckDB (file-based, no server) |
| Data transformation | dbt-core + dbt-duckdb adapter |
| dbt packages | dbt-labs/dbt_utils |
| Data generation | Python 3.11+ (pandas, duckdb) |
| BI documentation | Power BI (DAX + Power Query) |
| Version control | Git |

---

## Architecture

```mermaid
graph LR
    A[Python\ngenerate_data.py] --> B[(DuckDB\nterminal.duckdb)]

    B --> C[dbt Sources\n5 raw tables]

    C --> D[Staging\nstg_tanks\nstg_products\nstg_deliveries\nstg_tank_readings\nstg_customers]

    D --> E[Intermediate\nint_daily_tank_volume\nint_delivery_enriched]

    E --> F[Marts\nmart_tank_utilisation\nmart_throughput\nmart_delivery_performance\nmart_product_mix]

    F --> G[Power BI\n5-page report]
```

---

## Domain: Bulk Liquid Terminal

A bulk liquid terminal stores large volumes of liquid products in dedicated tanks (each tank holds one product type). Customers — chemical distributors, refineries, blending plants, fuel retailers, and shipping companies — move product in and out via vessel or truck. Key operational metrics are:

- **Tank utilisation** — how full each tank is relative to capacity
- **Throughput** — volume of product moved in/out per month
- **Product mix** — revenue and volume contribution by product category
- **Delivery performance** — frequency, volume, and lead time of individual deliveries

---

## Project Structure

```
terminal_analytics/
├── models/
│   ├── sources/         # Raw DuckDB table definitions
│   ├── staging/         # Cleaned, typed, renamed source tables (views)
│   ├── intermediate/    # Business logic joins and aggregations (views)
│   └── marts/           # Final analytical tables for Power BI (tables)
├── docs/
│   ├── dax_measures.md       # All DAX measures with full syntax
│   ├── data_model.md         # Star schema layout and Power BI connection
│   └── report_structure.md   # Page-by-page Power BI report design
├── dbt_project.yml
├── packages.yml
└── profiles.yml

tools/
└── generate_data.py     # Generates 2 years of fake terminal data into DuckDB

workflows/
└── build_terminal_analytics.md   # Step-by-step run instructions
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate the data (creates .tmp/terminal.duckdb)
python tools/generate_data.py

# 3. Install dbt packages and run models
cd terminal_analytics
dbt deps --profiles-dir .
dbt run --profiles-dir .

# 4. Run tests
dbt test --profiles-dir .

# 5. Browse documentation
dbt docs generate --profiles-dir .
dbt docs serve --profiles-dir .
# → open http://localhost:8080
```

See [workflows/build_terminal_analytics.md](workflows/build_terminal_analytics.md) for detailed instructions and troubleshooting.

---

## Data Model Overview

| Mart | Grain | Key Metric |
|---|---|---|
| `mart_tank_utilisation` | Tank × Day | Utilisation % (closing volume / capacity) |
| `mart_throughput` | Month × Product × Direction | Volume m3 in/out per month |
| `mart_delivery_performance` | Delivery | Days between deliveries, volume per delivery |
| `mart_product_mix` | Month × Category | Volume share %, implied revenue by category |

---

## Generated Data Profile

- **Period:** 2023-01-01 to 2024-12-31 (2 full years)
- **Tanks:** 20 (chemicals, biofuels, base oils across 4 terminal zones)
- **Products:** 15 (7 chemicals, 3 biofuels, 5 base oils)
- **Customers:** 30 (12 countries, 5 industry sectors)
- **Deliveries:** ~3,600 rows (inventory-simulated, seasonally weighted)
- **Tank readings:** ~350,000 rows (hourly, consistent with delivery events)

All data is randomly generated with `seed=42` for reproducibility. No real company names or actual operational data are used.
