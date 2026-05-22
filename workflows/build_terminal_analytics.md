# Workflow: Build Terminal Analytics

**Objective:** Generate the DuckDB database, run all dbt models, validate with tests, and serve the dbt documentation site.

**Prerequisites:**
- Python 3.11+
- pip packages installed: `pip install -r requirements.txt`
- Recommended: use a virtual environment (`python -m venv .venv && .venv\Scripts\activate`)

---

## Step 1 — Generate the data

Run from the project root (not from inside `terminal_analytics/`):

```bash
python tools/generate_data.py
```

**Expected output:**
```
Connecting to DuckDB...
Loading products...
  15 products loaded.
Loading tanks...
  20 tanks loaded.
Loading customers...
  30 customers loaded.
Generating deliveries (inventory simulation)...
  ~3600 deliveries loaded.
Generating tank readings (hourly, ~350k rows)...
  Generating readings for T-101...
  ...
  ~350400 readings loaded.

=== Row counts ===
  products                   15
  tanks                      20
  customers                  30
  deliveries              ~3,600
  tank_readings          ~350,400

Done. Database written to: .tmp/terminal.duckdb
```

**Runtime:** ~30–60 seconds depending on machine.

---

## Step 2 — Install dbt packages

```bash
cd terminal_analytics
dbt deps --profiles-dir .
```

This installs `dbt-labs/dbt_utils` into `dbt_packages/`.

---

## Step 3 — Run all dbt models

```bash
dbt run --profiles-dir .
```

**Expected output:** 11 models created (5 views in staging, 2 views in intermediate, 4 tables in marts).

```
...
11 of 11 OK  (all models pass)
```

---

## Step 4 — Run dbt tests

```bash
dbt test --profiles-dir .
```

All tests should pass. Tests cover: not_null, unique, accepted_values, and relationship integrity across all layers.

---

## Step 5 — Generate and serve dbt docs

```bash
dbt docs generate --profiles-dir .
dbt docs serve --profiles-dir .
```

Open http://localhost:8080 in your browser. Navigate to the lineage graph to see the full model dependency DAG.

---

## Troubleshooting

**DuckDB file locked / "database is locked" error**
DuckDB allows only one writer at a time. Make sure no other process (e.g. DBeaver, Power BI) has the `.tmp/terminal.duckdb` file open before running `generate_data.py` or `dbt run`.

**`profiles.yml` not found**
Always run dbt from inside the `terminal_analytics/` directory and pass `--profiles-dir .` to use the local `profiles.yml`. Alternatively, copy `profiles.yml` to `~/.dbt/profiles.yml` and run without the flag.

**`dbt-duckdb` adapter version issues**
If you see SQL errors in compiled models, verify the adapter version:
```bash
dbt --version
pip show dbt-duckdb
```
This project targets `dbt-duckdb>=1.7.0`. Earlier versions may have different DuckDB SQL dialect support.

**Relationship test failures**
If `relationships` tests fail with locking errors, ensure `threads: 1` is set in `profiles.yml`. DuckDB in single-file mode does not support concurrent write connections.

---

## Connecting Power BI

See `docs/data_model.md` for connection options (ODBC driver or Parquet export). The simplest approach for a demo is to export marts to Parquet files and connect via Get Data → Parquet.
