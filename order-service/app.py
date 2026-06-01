import threading
import uuid
import os

import uvicorn
from fastapi import FastAPI, HTTPException

import consumer
from models import PlaceOrderRequest
from rabbitmq import publish_event
from store import orders

app = FastAPI()


@app.get("/online")
def online():
    return {"online": True}


@app.post("/orders")
def place_order(req: PlaceOrderRequest):
    order_id = str(uuid.uuid4())
    container = os.getenv("HOSTNAME", "order-service")

    total = sum(item.qty * item.unit_price for item in req.items)

    payload = {
        "order_id": order_id,
        "customer_id": req.customer_id,
        "items": [item.model_dump() for item in req.items],
        "total": round(total, 2),
    }

    orders[order_id] = {
        "status": "PENDING",
        "payload": payload,
    }

    publish_event("order.place", payload)
    print(f"[order:{container}] accepted order={order_id} total={payload['total']}")

    return {
        "order_id": order_id,
        "status": "PENDING",
    }


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    order = orders.get(order_id)

    if not order:
        raise HTTPException(404, "Order not found")

    return order


@app.on_event("startup")
def startup():
    threading.Thread(
        target=consumer.listen_for_results,
        daemon=True,
    ).start()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
