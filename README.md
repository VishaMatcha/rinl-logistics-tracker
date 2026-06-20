# RINL Logistics Tracker

A real-time logistics tracking platform built as a polyglot microservices
system: live GPS tracking over WebSocket, JWT-secured REST APIs, a
PostgreSQL + Redis data layer, and dashboards in both Angular and React,
plus manager analytics in Plotly Dash.

This project was built to demonstrate the kind of system used in
manufacturing/logistics operations — knowing where shipments and
inventory are *right now*, not in yesterday's report.

## Architecture

```
                        ┌─────────────────┐
                        │   PostgreSQL    │◄──────────────┐
                        └────────┬────────┘                │
                                 │                          │
              ┌──────────────────┼──────────────────┐      │
              │                  │                  │      │
      ┌───────▼──────┐  ┌────────▼───────┐  ┌───────▼──────────┐
      │ auth-service │  │tracking-service│  │ inventory-service │
      │  (FastAPI)   │  │   (FastAPI)    │  │  (Spring Boot)    │
      │   :8001      │  │WebSocket+REST  │  │      :8003        │
      └──────┬───────┘  │     :8002      │  └─────────┬─────────┘
             │           └───────┬────────┘            │
             │                   │  ▲                  │
             │            Redis ◄┘  │ (REST/WS)        │ Redis (cache)
             │                      │                  │
             │       ┌──────────────┴──────┬───────────┘
             │       │                     │
      ┌──────▼───────▼──┐         ┌────────▼─────────┐
      │ dashboard-angular │       │  widgets-react    │
      │      :4200         │       │      :5173        │
      └─────────────────┘         └──────────────────┘

      analytics/plotly-dash (:8050) reads Postgres directly for
      manager charts, embedded in the Angular dashboard via iframe.
```

## Services

| Service | Tech | Port | Responsibility |
|---|---|---|---|
| `auth-service` | FastAPI + PostgreSQL | 8001 | Register/login, issues & verifies JWTs |
| `tracking-service` | FastAPI + PostgreSQL + Redis + WebSocket | 8002 | Shipment CRUD, live GPS feed |
| `inventory-service` | Spring Boot + PostgreSQL + Redis | 8003 | Warehouse inventory, low-stock alerts |
| `dashboard-angular` | Angular 18 | 4200 | Main manager/operator dashboard |
| `widgets-react` | React 18 + Vite | 5173 | Standalone embeddable fleet widget |
| `analytics-dash` | Plotly Dash | 8050 | Charts: status breakdown, ETA variance, traffic vs fuel, low stock |

## Quickstart (local, no Docker)

Prerequisites: Python 3.12, Node 20+, Java 21, Maven, PostgreSQL 16, Redis.
See `docs/setup.md` for full install instructions per tool.

```bash
# 1. Start Postgres + Redis (via Homebrew on Mac)
brew services start postgresql@16
brew services start redis

createdb rinl_db
psql rinl_db -c "CREATE USER rinl_user WITH PASSWORD 'rinl_pass';"
psql rinl_db -c "GRANT ALL PRIVILEGES ON DATABASE rinl_db TO rinl_user;"

# 2. auth-service
cd services/auth-service
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8001 &

# 3. tracking-service
cd ../tracking-service
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8002 &

# 4. inventory-service
cd ../inventory-service
mvn spring-boot:run &

# 5. seed sample data
cd ../../
pip install -r data/requirements.txt --break-system-packages
python3 data/seed.py --synthetic         # logistics/shipments
python3 data/seed_inventory.py           # warehouse inventory

# 6. start the live-feed simulator (keep running during your demo)
python3 data/simulator.py --interval 2

# 7. Angular dashboard
cd frontend/dashboard-angular
npm install
npm start    # http://localhost:4200

# 8. (optional) React widget
cd ../widgets-react
npm install
npm run dev  # http://localhost:5173

# 9. (optional) Plotly Dash analytics
cd ../../analytics/plotly-dash
pip install -r requirements.txt --break-system-packages
python3 app.py   # http://localhost:8050
```

Register a manager account so you can try shipment status updates:

```bash
curl -X POST http://localhost:8001/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"manager@rinl.com","full_name":"Demo Manager","password":"password123","role":"manager"}'
```

Then log in at http://localhost:4200/login.

## Quickstart (Docker)

```bash
cp .env.example .env   # edit JWT_SECRET_KEY if you want
docker compose up --build
```

Then run the seed scripts against the containerized Postgres (`localhost:5432`
is still exposed) and start the simulator and frontends as in steps 5-9 above.

## Dataset

Shipment/GPS data is sourced from the **Logistics and Supply Chain Dataset**
(Kaggle: `datasetengineer/logistics-and-supply-chain-dataset`), which includes
hourly vehicle GPS, fuel consumption, ETA variation, and traffic congestion
data from a Southern California logistics network. If you don't have Kaggle
access handy, `data/seed.py --synthetic` generates a realistic stand-in
dataset with the same shape, so you're never blocked.

## Repo layout

See `docs/architecture.md` for the full folder breakdown and the reasoning
behind it.
