"""
Loads the Kaggle "Logistics and Supply Chain Dataset" CSV into PostgreSQL.

Download the CSV first from:
    https://www.kaggle.com/datasets/datasetengineer/logistics-and-supply-chain-dataset
and place it at: data/raw/logistics_dataset.csv

Usage:
    python data/seed.py

What it does:
1. Reads the CSV with pandas.
2. Groups rows by vehicle id to create one Shipment per vehicle.
3. Inserts every row as a LocationPing tied to that shipment, ordered
   by timestamp — this ordered history is what the simulator replays.

If you can't access Kaggle right now, this script also supports
--synthetic mode, which generates a realistic fake dataset with the
same shape so you're never blocked.
"""
import argparse
import os
import random
import sys
from datetime import datetime, timedelta

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://rinl_user:rinl_pass@localhost:5432/rinl_db"
)

CITIES = [
    ("Los Angeles", 34.0522, -118.2437),
    ("San Diego", 32.7157, -117.1611),
    ("San Francisco", 37.7749, -122.4194),
    ("Sacramento", 38.5816, -121.4944),
    ("Long Beach", 33.7701, -118.1937),
    ("Bakersfield", 35.3733, -119.0187),
]


def generate_synthetic_csv(path: str, num_vehicles: int = 12, hours_per_vehicle: int = 48):
    """Creates a CSV with the same columns as the real Kaggle dataset."""
    rows = []
    base_time = datetime(2024, 1, 1)
    for v in range(1, num_vehicles + 1):
        vehicle_id = f"TRK-{v:03d}"
        origin_city, origin_lat, origin_lng = random.choice(CITIES)
        dest_city, dest_lat, dest_lng = random.choice([c for c in CITIES if c[0] != origin_city])

        for h in range(hours_per_vehicle):
            progress = h / hours_per_vehicle
            lat = origin_lat + (dest_lat - origin_lat) * progress + random.uniform(-0.02, 0.02)
            lng = origin_lng + (dest_lng - origin_lng) * progress + random.uniform(-0.02, 0.02)
            rows.append({
                "vehicle_id": vehicle_id,
                "origin": origin_city,
                "destination": dest_city,
                "timestamp": base_time + timedelta(hours=h, minutes=v * 3),
                "vehicle_gps_latitude": round(lat, 6),
                "vehicle_gps_longitude": round(lng, 6),
                "fuel_consumption_rate": round(random.uniform(5, 25), 2),
                "eta_variation_hours": round(random.uniform(-1, 4), 2),
                "traffic_congestion_level": round(random.uniform(0, 10), 1),
            })
    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Synthetic dataset written to {path} ({len(df)} rows, {num_vehicles} vehicles)")


def seed_database(csv_path: str):
    df = pd.read_csv(csv_path)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    required = {"vehicle_id", "vehicle_gps_latitude", "vehicle_gps_longitude", "timestamp"}
    missing = required - set(df.columns)
    if missing:
        print(f"ERROR: CSV is missing expected columns: {missing}")
        print(f"Columns found: {list(df.columns)}")
        sys.exit(1)

    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()

    session.execute(text("TRUNCATE TABLE location_pings, shipments RESTART IDENTITY CASCADE"))
    session.commit()

    shipment_ids = {}
    for vehicle_id, group in df.groupby("vehicle_id"):
        first_row = group.iloc[0]
        last_row = group.iloc[-1]
        result = session.execute(
            text("""
                INSERT INTO shipments
                    (vehicle_id, origin, destination, status, eta_variation_hours,
                     traffic_congestion_level, fuel_consumption_rate, created_at, updated_at)
                VALUES
                    (:vehicle_id, :origin, :destination, 'in_transit', :eta, :traffic, :fuel, now(), now())
                RETURNING id
            """),
            {
                "vehicle_id": str(vehicle_id),
                "origin": str(first_row.get("origin", "Unknown")),
                "destination": str(first_row.get("destination", "Unknown")),
                "eta": float(last_row.get("eta_variation_hours", 0) or 0),
                "traffic": float(last_row.get("traffic_congestion_level", 0) or 0),
                "fuel": float(last_row.get("fuel_consumption_rate", 0) or 0),
            },
        )
        shipment_ids[vehicle_id] = result.scalar()

    session.commit()

    ping_rows = []
    for _, row in df.iterrows():
        ping_rows.append({
            "shipment_id": shipment_ids[row["vehicle_id"]],
            "latitude": float(row["vehicle_gps_latitude"]),
            "longitude": float(row["vehicle_gps_longitude"]),
            "recorded_at": pd.to_datetime(row["timestamp"]),
        })

    session.execute(
        text("""
            INSERT INTO location_pings (shipment_id, latitude, longitude, recorded_at, inserted_at)
            VALUES (:shipment_id, :latitude, :longitude, :recorded_at, now())
        """),
        ping_rows,
    )
    session.commit()
    session.close()

    print(f"Seeded {len(shipment_ids)} shipments and {len(ping_rows)} location pings.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="data/raw/logistics_dataset.csv", help="Path to the CSV file")
    parser.add_argument("--synthetic", action="store_true", help="Generate a fake dataset instead of using Kaggle's")
    args = parser.parse_args()

    if args.synthetic or not os.path.exists(args.csv):
        if not args.synthetic:
            print(f"No CSV found at {args.csv} — generating synthetic data instead.")
        generate_synthetic_csv(args.csv)

    seed_database(args.csv)
