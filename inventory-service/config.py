import os

RABBIT_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBIT_PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
RABBIT_USER = os.getenv("RABBITMQ_DEFAULT_USER", "user")
RABBIT_PASS = os.getenv("RABBITMQ_DEFAULT_PASS", "password")

EXCHANGE = "orders.topic"
QUEUE_PLACE = "q.inventory.order_place"
