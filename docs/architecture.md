# Architecture Notes

## Why microservices, and why two backend languages?

`auth-service` and `tracking-service` are both FastAPI because they're
tightly related (tracking-service trusts JWTs minted by auth-service) and
benefit from sharing patterns. `inventory-service` is Spring Boot
specifically to demonstrate a polyglot setup — each service owns its own
codebase, dependencies, and deploy lifecycle, and they only agree on two
shared contracts: the Postgres schema and the JWT secret.

## JWT strategy across services

Only `auth-service` issues tokens. Every other service (`tracking-service`,
`inventory-service`) verifies tokens independently using the same
`JWT_SECRET_KEY`, without calling auth-service over the network. This is
the standard "shared-secret, stateless verification" pattern for
microservices — it avoids a network round-trip per request and avoids
auth-service becoming a single point of failure for every other service.

Tradeoff: revoking a token before it expires (e.g. a fired employee) isn't
instant in this design — you'd add a token-blocklist in Redis, checked by
every service, if that mattered for your use case.

## WebSocket auth

Browsers can't set custom headers on the WebSocket handshake the way they
can with `fetch`, so the JWT is passed as a query parameter:
`ws://localhost:8002/ws/live-tracking?token=<jwt>`. `tracking-service`
verifies it before accepting the connection (`ws_auth.py`).

## The "live" feed is historical data replayed on a timer

The Kaggle dataset is hourly historical GPS data, not a real telematics
feed. `data/simulator.py` walks through each vehicle's recorded pings in
order and calls `tracking-service`'s `/internal/broadcast-location`
endpoint every few seconds, which pushes the update to every connected
WebSocket client. This is a common, honest way to demo "real-time"
behavior without needing real hardware — just be upfront about it if
asked in an interview.

## Caching

- `tracking-service` caches the shipments list in Redis with a 15s TTL
  (`app/services/cache.py`), invalidated on any write.
- `inventory-service` uses Spring's `@Cacheable`/`@CacheEvict`, also
  backed by Redis (`CacheConfig.java`), same TTL philosophy.

Both fail open: if Redis is down, reads just go straight to Postgres
instead of crashing the app.

## Indexing

`inventory-service`'s `InventoryItem` entity declares indexes directly on
`warehouse_id`, `sku`, and a composite `(warehouse_id, sku)` index — see
`@Table(indexes = ...)` in `InventoryItem.java`. These are the columns
the dashboard filters/joins on constantly.

## Folder layout

```
rinl-logistics-tracker/
├── services/            # backend microservices, one folder each
│   ├── auth-service/    # FastAPI: users, JWT issuance
│   ├── tracking-service/# FastAPI: shipments REST + WebSocket live feed
│   └── inventory-service/ # Spring Boot: warehouse inventory
├── frontend/
│   ├── dashboard-angular/ # main dashboard (login, live map, shipments, analytics embed)
│   └── widgets-react/     # standalone embeddable fleet summary widget
├── analytics/
│   └── plotly-dash/       # manager charts, reads Postgres directly
├── data/
│   ├── seed.py           # loads logistics CSV -> shipments + location_pings
│   ├── seed_inventory.py # sample warehouse inventory
│   └── simulator.py      # replays GPS history as live WebSocket events
└── docs/
```

Each service folder is independently runnable and independently
deployable — that's the actual definition of "microservices" being
exercised here, not just a buzzword.
