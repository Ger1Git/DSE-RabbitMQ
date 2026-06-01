import os

RABBIT_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBIT_PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
RABBIT_USER = os.getenv("RABBITMQ_DEFAULT_USER", "user")
RABBIT_PASS = os.getenv("RABBITMQ_DEFAULT_PASS", "password")
MAX_PAYMENT_TOTAL = float(os.getenv("MAX_PAYMENT_TOTAL", "10000"))

EXCHANGE = "orders.topic"
QUEUE_INVENTORY_OK = "q.payment.inventory_ok"
