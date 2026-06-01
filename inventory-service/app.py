import threading

import uvicorn
from fastapi import FastAPI

import consumer
from stock import STOCK, ensure_seed_loaded, stock_lock

app = FastAPI()


@app.get("/online")
def online():
    return {"online": True}


@app.get("/stock")
def stock_snapshot():
    ensure_seed_loaded()
    with stock_lock:
        return dict(STOCK)


@app.on_event("startup")
def startup():
    threading.Thread(
        target=consumer.listen_for_place_orders,
        daemon=True,
    ).start()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
