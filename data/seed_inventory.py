"""
Seeds the inventory_items table (owned by the Java inventory-service)
with sample warehouse stock so the Plotly Dash low-stock chart and the
inventory REST API have data to show immediately.

Run AFTER inventory-service has started at least once (so Hibernate's
ddl-auto: update has created the table):
    python data/seed_inventory.py
"""
import os
import random

from sqlalchemy import create_engine, text

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://rinl_user:rinl_pass@localhost:5432/rinl_db"
)

WAREHOUSES = ["WH-LA-01", "WH-SD-02", "WH-SF-03"]
SKUS = [
    ("STEEL-COIL-A", "Hot-rolled steel coil, grade A"),
    ("STEEL-PLATE-B", "Steel plate, 10mm, grade B"),
    ("REBAR-12MM", "Reinforcement bar, 12mm"),
    ("WIRE-ROD-5MM", "Wire rod, 5mm gauge"),
    ("PIG-IRON-01", "Pig iron ingots"),
    ("ALLOY-MIX-7", "Alloy additive mix #7"),
]


def seed():
    engine = create_engine(DATABASE_URL)
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM inventory_items"))
        for warehouse in WAREHOUSES:
            for sku, description in SKUS:
                quantity = random.randint(0, 100)
                threshold = 20
                conn.execute(
                    text("""
                        INSERT INTO inventory_items
                            (warehouse_id, sku, description, quantity, reorder_threshold, updated_at)
                        VALUES (:wh, :sku, :desc, :qty, :threshold, now())
                    """),
                    {"wh": warehouse, "sku": sku, "desc": description, "qty": quantity, "threshold": threshold},
                )
    print(f"Seeded inventory for {len(WAREHOUSES)} warehouses x {len(SKUS)} SKUs.")


if __name__ == "__main__":
    seed()
