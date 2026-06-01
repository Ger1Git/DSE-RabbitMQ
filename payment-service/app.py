import threading

import uvicorn
from fastapi import FastAPI

import consumer
from config import MAX_PAYMENT_TOTAL

app = FastAPI()


@app.get("/online")
def online():
    return {"online": True}


@app.get("/config")
def config():
    return {"max_payment_total": MAX_PAYMENT_TOTAL}


@app.on_event("startup")
def startup():
    threading.Thread(
        target=consumer.listen_for_inventory_ok,
        daemon=True,
    ).start()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
