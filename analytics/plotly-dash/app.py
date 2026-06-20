"""
Plotly Dash app for manager-facing analytics. Reads directly from
PostgreSQL (read-only queries) rather than going through the
tracking-service API, since this is an internal reporting tool, not a
user-facing feature that needs JWT-gated access per-request — exactly
the kind of pragmatic shortcut a small team takes for an internal
dashboard. Tighten this later by routing through tracking-service if
you want a single source of truth for access control.

Run with:
    python app.py
Then open http://localhost:8050
"""
import os

import dash
import pandas as pd
import plotly.express as px
from dash import Input, Output, dcc, html
from sqlalchemy import create_engine, text

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://rinl_user:rinl_pass@localhost:5432/rinl_db"
)
engine = create_engine(DATABASE_URL)

REFRESH_INTERVAL_MS = 10_000  # poll the DB every 10s so charts stay current


def fetch_shipments_df() -> pd.DataFrame:
    with engine.connect() as conn:
        return pd.read_sql(
            text("""
                SELECT vehicle_id, origin, destination, status,
                       eta_variation_hours, traffic_congestion_level,
                       fuel_consumption_rate, updated_at
                FROM shipments
            """),
            conn,
        )


def fetch_inventory_df() -> pd.DataFrame:
    """Reads the Spring Boot service's table directly (same Postgres instance)."""
    try:
        with engine.connect() as conn:
            return pd.read_sql(
                text("SELECT warehouse_id, sku, quantity, reorder_threshold FROM inventory_items"),
                conn,
            )
    except Exception:
        # Table may not exist yet if inventory-service hasn't started/seeded.
        return pd.DataFrame(columns=["warehouse_id", "sku", "quantity", "reorder_threshold"])


app = dash.Dash(__name__, title="RINL Manager Analytics")

app.layout = html.Div(
    style={"backgroundColor": "#0f1419", "color": "#e8edf2", "fontFamily": "sans-serif", "padding": "20px"},
    children=[
        html.H2("RINL Fleet & Inventory Analytics"),
        dcc.Interval(id="refresh-tick", interval=REFRESH_INTERVAL_MS, n_intervals=0),

        html.Div(
            style={"display": "flex", "gap": "20px", "flexWrap": "wrap"},
            children=[
                dcc.Graph(id="status-breakdown", style={"flex": "1", "minWidth": "320px"}),
                dcc.Graph(id="eta-variation-by-vehicle", style={"flex": "1", "minWidth": "320px"}),
            ],
        ),
        html.Div(
            style={"display": "flex", "gap": "20px", "flexWrap": "wrap", "marginTop": "20px"},
            children=[
                dcc.Graph(id="traffic-vs-fuel", style={"flex": "1", "minWidth": "320px"}),
                dcc.Graph(id="low-stock-inventory", style={"flex": "1", "minWidth": "320px"}),
            ],
        ),
    ],
)


def dark_layout(fig, title: str):
    fig.update_layout(
        title=title,
        paper_bgcolor="#161d27",
        plot_bgcolor="#161d27",
        font_color="#e8edf2",
        margin=dict(l=40, r=20, t=50, b=40),
    )
    return fig


@app.callback(Output("status-breakdown", "figure"), Input("refresh-tick", "n_intervals"))
def update_status_breakdown(_):
    df = fetch_shipments_df()
    if df.empty:
        return dark_layout(px.pie(names=["No data"], values=[1]), "Shipment Status Breakdown")
    counts = df["status"].value_counts().reset_index()
    counts.columns = ["status", "count"]
    fig = px.pie(counts, names="status", values="count", hole=0.4,
                 color="status",
                 color_discrete_map={"in_transit": "#3b9eff", "delayed": "#f5a623", "delivered": "#2ecc71"})
    return dark_layout(fig, "Shipment Status Breakdown")


@app.callback(Output("eta-variation-by-vehicle", "figure"), Input("refresh-tick", "n_intervals"))
def update_eta_variation(_):
    df = fetch_shipments_df()
    if df.empty:
        return dark_layout(px.bar(), "ETA Variation by Vehicle")
    fig = px.bar(df.sort_values("eta_variation_hours", ascending=False), x="vehicle_id", y="eta_variation_hours",
                 color="eta_variation_hours", color_continuous_scale="Oranges")
    fig.update_xaxes(title="Vehicle")
    fig.update_yaxes(title="ETA Variation (hours)")
    return dark_layout(fig, "ETA Variation by Vehicle")


@app.callback(Output("traffic-vs-fuel", "figure"), Input("refresh-tick", "n_intervals"))
def update_traffic_vs_fuel(_):
    df = fetch_shipments_df()
    if df.empty:
        return dark_layout(px.scatter(), "Traffic Congestion vs Fuel Consumption")
    fig = px.scatter(df, x="traffic_congestion_level", y="fuel_consumption_rate",
                      color="status", hover_data=["vehicle_id"],
                      color_discrete_map={"in_transit": "#3b9eff", "delayed": "#f5a623", "delivered": "#2ecc71"})
    fig.update_xaxes(title="Traffic Congestion (0-10)")
    fig.update_yaxes(title="Fuel Consumption Rate (L/hr)")
    return dark_layout(fig, "Traffic Congestion vs Fuel Consumption")


@app.callback(Output("low-stock-inventory", "figure"), Input("refresh-tick", "n_intervals"))
def update_low_stock(_):
    df = fetch_inventory_df()
    if df.empty:
        return dark_layout(px.bar(), "Low Stock Items (Inventory Service)")
    low_stock = df[df["quantity"] <= df["reorder_threshold"]]
    if low_stock.empty:
        fig = px.bar(title="No low-stock items right now")
    else:
        fig = px.bar(low_stock, x="sku", y="quantity", color="warehouse_id")
        fig.update_yaxes(title="Quantity remaining")
    return dark_layout(fig, "Low Stock Items (Inventory Service)")


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)
