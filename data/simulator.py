"""
Replays the seeded location_pings as if they were arriving live, by
calling a small internal endpoint on the tracking-service that
broadcasts over WebSocket. This is what makes the dashboard "move" —
even though the underlying data is historical, it's pushed out on a
timer, so anyone watching the live-map sees trucks crawl across it in
real time.

Run this AFTER seeding the database and AFTER the tracking-service is
running:
    python data/simulator.py --interval 2 --speed 1

--interval: seconds to wait between pushing each ping
--speed: how many pings to advance per tick (>1 = faster playback)
"""
import argparse
import os
import time

import requests
from sqlalchemy import create_engine, text

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://rinl_user:rinl_pass@localhost:5432/rinl_db"
)
TRACKING_SERVICE_URL = os.environ.get("TRACKING_SERVICE_URL", "http://localhost:8002")


def run_simulation(interval: float, speed: int):
    engine = create_engine(DATABASE_URL)

    with engine.connect() as conn:
        shipments = conn.execute(text("SELECT id, vehicle_id, status FROM shipments")).fetchall()
        pings_by_shipment = {}
        for s in shipments:
            rows = conn.execute(
                text("""
                    SELECT latitude, longitude, recorded_at
                    FROM location_pings
                    WHERE shipment_id = :sid
                    ORDER BY recorded_at ASC
                """),
                {"sid": s.id},
            ).fetchall()
            pings_by_shipment[s.id] = {"vehicle_id": s.vehicle_id, "status": s.status, "pings": rows, "cursor": 0}

    if not pings_by_shipment:
        print("No shipments/pings found. Run data/seed.py first.")
        return

    print(f"Loaded {len(pings_by_shipment)} shipments. Starting live simulation...")
    print(f"Pushing to {TRACKING_SERVICE_URL}/internal/broadcast-location every {interval}s (speed x{speed})")

    active = True
    while active:
        active = False
        for shipment_id, data in pings_by_shipment.items():
            cursor = data["cursor"]
            pings = data["pings"]
            if cursor >= len(pings):
                continue
            active = True

            ping = pings[cursor]
            event = {
                "type": "location_update",
                "shipment_id": shipment_id,
                "vehicle_id": data["vehicle_id"],
                "latitude": ping.latitude,
                "longitude": ping.longitude,
                "recorded_at": str(ping.recorded_at),
                "status": data["status"],
            }
            try:
                requests.post(f"{TRACKING_SERVICE_URL}/internal/broadcast-location", json=event, timeout=3)
            except requests.RequestException as e:
                print(f"Could not reach tracking-service: {e}")

            data["cursor"] = cursor + speed

        time.sleep(interval)

    print("Simulation finished — all vehicles reached the end of their recorded route.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--interval", type=float, default=2.0, help="Seconds between broadcast ticks")
    parser.add_argument("--speed", type=int, default=1, help="Pings advanced per tick")
    args = parser.parse_args()
    run_simulation(args.interval, args.speed)
