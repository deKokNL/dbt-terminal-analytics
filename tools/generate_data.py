"""
Generate realistic fake operational data for a bulk liquid terminal and load it into DuckDB.

Run from the project root:
    python tools/generate_data.py

Output: .tmp/terminal.duckdb (recreated on every run)
"""

import os
import random
import math
from datetime import datetime, timedelta

import duckdb
import pandas as pd

random.seed(42)

# ---------------------------------------------------------------------------
# Date range: 2 full years
# ---------------------------------------------------------------------------
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2024, 12, 31, 23, 0, 0)

# ---------------------------------------------------------------------------
# Static domain data
# ---------------------------------------------------------------------------

PRODUCTS = [
    # (product_id, name, category, density_kg_l)
    ("P001", "Methanol",         "chemicals", 0.791),
    ("P002", "Ethanol",          "chemicals", 0.789),
    ("P003", "Caustic Soda 50%", "chemicals", 1.525),
    ("P004", "Sulfuric Acid 98%","chemicals", 1.840),
    ("P005", "Acetone",          "chemicals", 0.791),
    ("P006", "Xylene",           "chemicals", 0.861),
    ("P007", "Toluene",          "chemicals", 0.867),
    ("P008", "FAME Biodiesel",   "biofuels",  0.882),
    ("P009", "HVO",              "biofuels",  0.780),
    ("P010", "Bioethanol",       "biofuels",  0.789),
    ("P011", "Group I Base Oil", "base oils", 0.890),
    ("P012", "Group II Base Oil","base oils", 0.875),
    ("P013", "Group III Base Oil","base oils",0.855),
    ("P014", "Bright Stock",     "base oils", 0.920),
    ("P015", "White Mineral Oil","base oils", 0.870),
]

# product_id -> category lookup
PRODUCT_CATEGORY = {p[0]: p[2] for p in PRODUCTS}
PRODUCT_DENSITY  = {p[0]: p[3] for p in PRODUCTS}

TANKS = [
    # (tank_id, name, capacity_m3, product_id, location, heated)
    # Chemicals — small tanks
    ("T-101", "North Jetty Tank 1",    1000, "P001", "North Jetty", False),
    ("T-102", "North Jetty Tank 2",    1500, "P002", "North Jetty", False),
    ("T-103", "North Jetty Tank 3",     800, "P003", "North Jetty", False),
    ("T-104", "North Jetty Tank 4",    1200, "P004", "North Jetty", False),
    ("T-105", "East Yard Tank 1",      2000, "P005", "East Yard",   False),
    ("T-106", "East Yard Tank 2",      1800, "P006", "East Yard",   False),
    ("T-107", "East Yard Tank 3",      1600, "P007", "East Yard",   False),
    ("T-108", "West Yard Tank 1",       500, "P001", "West Yard",   False),
    # Biofuels — medium tanks
    ("T-201", "South Jetty Tank 1",    3000, "P008", "South Jetty", False),
    ("T-202", "South Jetty Tank 2",    4000, "P009", "South Jetty", False),
    ("T-203", "South Jetty Tank 3",    2500, "P010", "South Jetty", False),
    ("T-204", "East Yard Tank 4",      5000, "P008", "East Yard",   False),
    ("T-205", "East Yard Tank 5",      3500, "P009", "East Yard",   False),
    ("T-206", "West Yard Tank 2",      4500, "P010", "West Yard",   False),
    # Base oils — large tanks, some heated
    ("T-301", "North Jetty Tank 5",   10000, "P011", "North Jetty", False),
    ("T-302", "North Jetty Tank 6",    8000, "P012", "North Jetty", False),
    ("T-303", "South Jetty Tank 4",   15000, "P013", "South Jetty", False),
    ("T-304", "South Jetty Tank 5",   12000, "P014", "South Jetty", True),
    ("T-305", "West Yard Tank 3",     20000, "P011", "West Yard",   False),
    ("T-306", "West Yard Tank 4",      7000, "P015", "West Yard",   True),
]

TANK_CAPACITY   = {t[0]: t[2] for t in TANKS}
TANK_PRODUCT    = {t[0]: t[3] for t in TANKS}
TANK_HEATED     = {t[0]: t[5] for t in TANKS}

CUSTOMERS = [
    # (customer_id, name, country, sector, compatible_categories)
    ("C001", "AkzoNobel Distribution BV",    "Netherlands", "Chemicals Distributor", ["chemicals"]),
    ("C002", "BASF Antwerp NV",              "Belgium",     "Blending Plant",        ["chemicals"]),
    ("C003", "Dow Chemical Rotterdam",       "Netherlands", "Chemicals Distributor", ["chemicals"]),
    ("C004", "Ineos Solvents Germany GmbH",  "Germany",     "Chemicals Distributor", ["chemicals"]),
    ("C005", "Lanxess Leverkusen",           "Germany",     "Blending Plant",        ["chemicals"]),
    ("C006", "Solvay Specialty Chemicals",   "Belgium",     "Chemicals Distributor", ["chemicals"]),
    ("C007", "Ashland Industries France",    "France",      "Blending Plant",        ["chemicals"]),
    ("C008", "Perstorp UK Ltd",              "UK",          "Chemicals Distributor", ["chemicals"]),
    ("C009", "Nouryon Singapore Pte",        "Singapore",   "Chemicals Distributor", ["chemicals"]),
    ("C010", "Gulf Chemical Trading LLC",    "UAE",         "Chemicals Distributor", ["chemicals"]),
    ("C011", "Argos Biodiesel GmbH",         "Germany",     "Fuel Retailer",         ["biofuels"]),
    ("C012", "Neste Netherlands BV",         "Netherlands", "Blending Plant",        ["biofuels"]),
    ("C013", "Shell Biofuels UK",            "UK",          "Fuel Retailer",         ["biofuels"]),
    ("C014", "TotalEnergies Biofuels FR",    "France",      "Fuel Retailer",         ["biofuels"]),
    ("C015", "Greenergy International",      "UK",          "Fuel Retailer",         ["biofuels"]),
    ("C016", "Stolt-Nielsen Shipping",       "Norway",      "Shipping Company",      ["biofuels", "chemicals"]),
    ("C017", "Odfjell Tankers AS",           "Norway",      "Shipping Company",      ["biofuels", "chemicals"]),
    ("C018", "Navigator Holdings",           "UK",          "Shipping Company",      ["chemicals"]),
    ("C019", "Petróleo Brasileiro SA",       "Brazil",      "Fuel Retailer",         ["biofuels"]),
    ("C020", "Indian Oil Corporation",       "India",       "Refinery",              ["biofuels", "base oils"]),
    ("C021", "Motul Lubricants France",      "France",      "Blending Plant",        ["base oils"]),
    ("C022", "Fuchs Petrolub SE",            "Germany",     "Blending Plant",        ["base oils"]),
    ("C023", "Nynas Naphthenics AB",         "Sweden",      "Refinery",              ["base oils"]),
    ("C024", "Ergon International",          "USA",         "Refinery",              ["base oils"]),
    ("C025", "GS Caltex Corporation",        "South Korea", "Refinery",              ["base oils"]),
    ("C026", "Repsol Lubricantes SA",        "Spain",       "Blending Plant",        ["base oils"]),
    ("C027", "Calumet Specialty Products",   "USA",         "Refinery",              ["base oils"]),
    ("C028", "Sunrise Chemical Poland",      "Poland",      "Chemicals Distributor", ["chemicals"]),
    ("C029", "Baltic Fuel Traders AS",       "Denmark",     "Fuel Retailer",         ["biofuels"]),
    ("C030", "Vopak Singapore Trading",      "Singapore",   "Shipping Company",      ["chemicals", "base oils"]),
]

# Build lookup: category -> list of customer_ids
CATEGORY_CUSTOMERS: dict[str, list[str]] = {}
for cid, _name, _country, _sector, cats in CUSTOMERS:
    for cat in cats:
        CATEGORY_CUSTOMERS.setdefault(cat, []).append(cid)

VESSEL_NAMES = [
    "MT Algeciras", "MT Baltic Pioneer", "MT Nord Atlantic", "MT Stolt Capability",
    "MT Bow Atlantic", "MT Celsius Helsinki", "MT Ardmore Seatanker", "MT SCF Samotlor",
    "MT Navig8 Precision", "MT Nordic Anuket", "MT Eagle Otome", "MT Bow Spring",
    "MT Hafnia Americas", "MT Ridgebury John M", "MT Celsius Stavanger", "MT Gener8 Atlas",
    "MT Overseas Sun", "MT Nordic Grace", "MT Pacific Jewel", "MT Ardmore Cheyenne",
]

# Seasonal multiplier by month index (0=Jan ... 11=Dec)
# Higher in Q4/Q1 (winter demand for chemicals/biofuels)
SEASONAL_MULT = [1.15, 1.10, 0.95, 0.90, 0.85, 0.80,
                 0.80, 0.85, 0.90, 1.00, 1.10, 1.20]


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def all_hours(start: datetime, end: datetime):
    """Yield every hour from start to end inclusive."""
    current = start
    while current <= end:
        yield current
        current += timedelta(hours=1)


def ambient_temperature(dt: datetime, heated: bool) -> float:
    """Return a realistic tank temperature for the given datetime."""
    day_of_year = dt.timetuple().tm_yday
    seasonal = math.sin(2 * math.pi * (day_of_year / 365) - math.pi / 2)  # peaks in summer
    if heated:
        base = 50.0
        amplitude = 5.0
        noise_std = 1.0
    else:
        base = 18.0
        amplitude = 12.0
        noise_std = 1.5
    return base + amplitude * seasonal + random.gauss(0, noise_std)


# ---------------------------------------------------------------------------
# Generate deliveries
# ---------------------------------------------------------------------------

def generate_deliveries(tanks, products_map):
    """
    Simulate deliveries for every tank across the full 2-year period.
    Returns a list of delivery dicts and an event dict keyed by
    (tank_id, hour_dt) -> volume_delta for use in reading generation.
    """
    deliveries = []
    delivery_events: dict[tuple, float] = {}  # (tank_id, hour_dt) -> delta
    delivery_id_counter = 1

    customer_lookup = {}
    for row in CUSTOMERS:
        customer_lookup[row[0]] = row

    for tank in tanks:
        tank_id, _, capacity, product_id, _, _ = tank
        category = PRODUCT_CATEGORY[product_id]
        eligible_customers = CATEGORY_CUSTOMERS.get(category, [])

        # Determine transport mode bias by tank size
        vessel_prob = 0.70 if capacity >= 3000 else 0.30

        current_volume = random.uniform(0.55, 0.80) * capacity
        current_dt = START_DATE

        while current_dt <= END_DATE:
            month_idx = current_dt.month - 1
            mult = SEASONAL_MULT[month_idx]

            # Number of deliveries this month
            base_deliveries = random.randint(4, 8)
            n_deliveries = max(2, round(base_deliveries * mult))

            # Spread deliveries across the month
            month_end = (current_dt.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
            month_end = min(month_end, END_DATE)
            month_days = (month_end - current_dt).days or 1

            delivery_days = sorted(random.sample(
                range(0, month_days + 1),
                min(n_deliveries, month_days + 1)
            ))

            for day_offset in delivery_days:
                dt = current_dt + timedelta(
                    days=day_offset,
                    hours=random.randint(6, 20),
                    minutes=random.choice([0, 15, 30, 45])
                )
                if dt > END_DATE:
                    break

                # Decide direction based on current inventory level
                low_threshold  = 0.20 * capacity
                high_threshold = 0.65 * capacity

                if current_volume < low_threshold:
                    direction = "inbound"
                elif current_volume > high_threshold:
                    direction = random.choice(["inbound", "outbound", "outbound"])
                else:
                    direction = random.choice(["inbound", "outbound"])

                if direction == "inbound":
                    max_fill = capacity * 0.97 - current_volume
                    if max_fill <= 0:
                        continue
                    volume = round(random.uniform(0.3, 0.85) * max_fill, 1)
                    volume = max(10.0, min(volume, max_fill))
                    current_volume += volume
                else:
                    max_draw = current_volume - capacity * 0.03
                    if max_draw <= 0:
                        continue
                    volume = round(random.uniform(0.2, 0.60) * max_draw, 1)
                    volume = max(5.0, min(volume, max_draw))
                    current_volume -= volume

                mode = "vessel" if random.random() < vessel_prob else "truck"
                vessel_name = random.choice(VESSEL_NAMES) if mode == "vessel" else None
                customer_id = random.choice(eligible_customers) if eligible_customers else None

                # Snap to nearest hour for the event dict
                hour_dt = dt.replace(minute=0, second=0, microsecond=0)
                delta = volume if direction == "inbound" else -volume
                # If two deliveries land in the same hour, accumulate
                key = (tank_id, hour_dt)
                delivery_events[key] = delivery_events.get(key, 0.0) + delta

                deliveries.append({
                    "delivery_id": f"D{delivery_id_counter:05d}",
                    "tank_id": tank_id,
                    "product_id": product_id,
                    "customer_id": customer_id,
                    "direction": direction,
                    "volume_m3": volume,
                    "datetime": dt,
                    "mode": mode,
                    "vessel_name": vessel_name,
                })
                delivery_id_counter += 1

            # Advance to next month
            current_dt = (current_dt.replace(day=28) + timedelta(days=4)).replace(day=1)

    return deliveries, delivery_events


# ---------------------------------------------------------------------------
# Generate tank readings
# ---------------------------------------------------------------------------

def generate_readings(tanks, delivery_events):
    """
    Generate hourly tank readings for all tanks across the full date range.
    Delivery events are applied when they occur so readings are consistent.
    """
    readings = []
    reading_id_counter = 1

    for tank in tanks:
        tank_id, _, capacity, product_id, _, heated = tank
        print(f"  Generating readings for {tank_id}...", flush=True)

        current_volume = random.uniform(0.55, 0.80) * capacity

        for hour_dt in all_hours(START_DATE, END_DATE):
            # Apply delivery event if one occurred this hour
            key = (tank_id, hour_dt)
            if key in delivery_events:
                current_volume += delivery_events[key]

            # Slow background drift (evaporation / thermal expansion noise)
            drift = random.gauss(0, capacity * 0.001)
            current_volume += drift

            # Clamp to physical limits
            current_volume = max(capacity * 0.02, min(current_volume, capacity * 0.98))

            temperature = ambient_temperature(hour_dt, heated)

            readings.append({
                "reading_id": f"R{reading_id_counter:08d}",
                "tank_id": tank_id,
                "datetime": hour_dt,
                "volume_m3": round(current_volume, 2),
                "temperature_celsius": round(temperature, 2),
            })
            reading_id_counter += 1

    return readings


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    db_path = os.path.join(os.path.dirname(__file__), "..", ".tmp", "terminal.duckdb")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    print("Connecting to DuckDB...")
    con = duckdb.connect(db_path)

    # --- Products ---
    print("Loading products...")
    products_df = pd.DataFrame(PRODUCTS, columns=["product_id", "name", "category", "density_kg_l"])
    con.execute("DROP TABLE IF EXISTS products")
    con.execute("""
        CREATE TABLE products (
            product_id     VARCHAR PRIMARY KEY,
            name           VARCHAR NOT NULL,
            category       VARCHAR NOT NULL,
            density_kg_l   DOUBLE  NOT NULL
        )
    """)
    con.register("products_df", products_df)
    con.execute("INSERT INTO products SELECT * FROM products_df")
    print(f"  {len(products_df)} products loaded.")

    # --- Tanks ---
    print("Loading tanks...")
    tanks_df = pd.DataFrame(
        [(t[0], t[1], t[2], t[3], t[4]) for t in TANKS],
        columns=["tank_id", "name", "capacity_m3", "product_id", "location"]
    )
    con.execute("DROP TABLE IF EXISTS tanks")
    con.execute("""
        CREATE TABLE tanks (
            tank_id     VARCHAR PRIMARY KEY,
            name        VARCHAR NOT NULL,
            capacity_m3 INTEGER NOT NULL,
            product_id  VARCHAR NOT NULL,
            location    VARCHAR NOT NULL
        )
    """)
    con.register("tanks_df", tanks_df)
    con.execute("INSERT INTO tanks SELECT * FROM tanks_df")
    print(f"  {len(tanks_df)} tanks loaded.")

    # --- Customers ---
    print("Loading customers...")
    customers_df = pd.DataFrame(
        [(c[0], c[1], c[2], c[3]) for c in CUSTOMERS],
        columns=["customer_id", "name", "country", "sector"]
    )
    con.execute("DROP TABLE IF EXISTS customers")
    con.execute("""
        CREATE TABLE customers (
            customer_id VARCHAR PRIMARY KEY,
            name        VARCHAR NOT NULL,
            country     VARCHAR NOT NULL,
            sector      VARCHAR NOT NULL
        )
    """)
    con.register("customers_df", customers_df)
    con.execute("INSERT INTO customers SELECT * FROM customers_df")
    print(f"  {len(customers_df)} customers loaded.")

    # --- Deliveries ---
    print("Generating deliveries (inventory simulation)...")
    products_map = {p[0]: p for p in PRODUCTS}
    deliveries, delivery_events = generate_deliveries(TANKS, products_map)
    deliveries_df = pd.DataFrame(deliveries)
    con.execute("DROP TABLE IF EXISTS deliveries")
    con.execute("""
        CREATE TABLE deliveries (
            delivery_id  VARCHAR PRIMARY KEY,
            tank_id      VARCHAR NOT NULL,
            product_id   VARCHAR NOT NULL,
            customer_id  VARCHAR,
            direction    VARCHAR NOT NULL,
            volume_m3    DOUBLE  NOT NULL,
            datetime     TIMESTAMP NOT NULL,
            mode         VARCHAR NOT NULL,
            vessel_name  VARCHAR
        )
    """)
    con.register("deliveries_df", deliveries_df)
    con.execute("INSERT INTO deliveries SELECT * FROM deliveries_df")
    print(f"  {len(deliveries_df)} deliveries loaded.")

    # --- Tank readings ---
    print("Generating tank readings (hourly, ~350k rows)...")
    readings = generate_readings(TANKS, delivery_events)
    readings_df = pd.DataFrame(readings)
    con.execute("DROP TABLE IF EXISTS tank_readings")
    con.execute("""
        CREATE TABLE tank_readings (
            reading_id          VARCHAR PRIMARY KEY,
            tank_id             VARCHAR NOT NULL,
            datetime            TIMESTAMP NOT NULL,
            volume_m3           DOUBLE NOT NULL,
            temperature_celsius DOUBLE NOT NULL
        )
    """)
    con.register("readings_df", readings_df)
    con.execute("INSERT INTO tank_readings SELECT * FROM readings_df")
    print(f"  {len(readings_df)} readings loaded.")

    # --- Summary ---
    print("\n=== Row counts ===")
    for table in ["products", "tanks", "customers", "deliveries", "tank_readings"]:
        n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:<20} {n:>8,}")

    con.close()
    print(f"\nDone. Database written to: {os.path.abspath(db_path)}")


if __name__ == "__main__":
    main()
