# Distributed E-Commerce Order System (Phase 4)

Microservices order pipeline with **Nginx**, **RabbitMQ**, and **Docker Compose**.

## Services

| Service | Role |
|---------|------|
| `nginx` | HTTP entry (port 8000) → `order-service` |
| `order-service` | Accept orders, poll status, consume final events |
| `inventory-service` | Reserve stock (scalable workers) |
| `payment-service` | Payment rules (scalable workers) |
| `rabbitmq` | Topic exchange `orders.topic` (UI: http://localhost:15672, `user` / `password`) |

## Quick start

```bash
# Seed catalog (creates inventory-service/dummy_stock.json)
py scripts/seed_inventory_from_dummyjson.py

# Baseline (1 replica per worker)
docker compose up -d --build

# Scaled workers
docker compose up -d --build --scale inventory-service=3 --scale payment-service=3
docker compose restart nginx

# Health
curl http://127.0.0.1:8000/online
```

## API (via Nginx)

- `GET /online`
- `POST /orders` — body: `{ "customer_id": "...", "items": [{ "sku": "...", "qty": 1, "unit_price": 9.99 }] }`
- `GET /orders/{order_id}`

## Benchmark

```bash
py scripts/benchmark_with_config.py --runs 100 --concurrency 10
py scripts/benchmark_with_config.py --runs 200 --concurrency 5 --out results.txt
```

## Notes

- `order-service` is kept at **1 replica** (in-memory orders).
- Inventory stock is **per replica** (in-memory).
- Payment limit: `MAX_PAYMENT_TOTAL=10000` (see `docker-compose.yml`).
