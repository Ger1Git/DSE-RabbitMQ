import json
import os
import time
from config import EXCHANGE, QUEUE_PLACE
from rabbitmq import open_rabbitmq_connection, publish_event
from stock import try_reserve


def handle_place_message(ch, method, properties, body):
    try:
        data = json.loads(body)
        order_id = data.get("order_id")
        ok, reason = try_reserve(data)
        container = os.getenv("HOSTNAME", "inventory-service")

        if ok:
            print(f"[inventory:{container}] reserved stock for order={order_id}")
            publish_event(
                "order.inventory_ok",
                {
                    "order_id": order_id,
                    "customer_id": data.get("customer_id"),
                    "items": data.get("items"),
                    "total": data.get("total"),
                },
            )
        else:
            print(f"[inventory:{container}] failed reservation for order={order_id} reason={reason}")
            publish_event(
                "order.final.failed",
                {"order_id": order_id, "reason": reason},
            )
    except Exception as e:
        print("inventory handler error:", e)

    ch.basic_ack(delivery_tag=method.delivery_tag)


def listen_for_place_orders():
    while True:
        try:
            rabbitmq_connection = open_rabbitmq_connection()
            amqp_channel = rabbitmq_connection.channel()

            amqp_channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic")

            amqp_channel.queue_declare(queue=QUEUE_PLACE)

            amqp_channel.queue_bind(
                exchange=EXCHANGE,
                queue=QUEUE_PLACE,
                routing_key="order.place",
            )

            amqp_channel.basic_consume(
                queue=QUEUE_PLACE,
                on_message_callback=handle_place_message,
            )

            amqp_channel.start_consuming()

        except Exception as e:
            print("RabbitMQ reconnect:", e)
            time.sleep(3)
