import json
import os
import time
from config import EXCHANGE, MAX_PAYMENT_TOTAL, QUEUE_INVENTORY_OK
from rabbitmq import open_rabbitmq_connection, publish_event


def handle_inventory_ok(ch, method, properties, body):
    try:
        data = json.loads(body)
        order_id = data.get("order_id")
        total = float(data.get("total") or 0)
        container = os.getenv("HOSTNAME", "payment-service")

        if total > MAX_PAYMENT_TOTAL:
            print(f"[payment:{container}] declined order={order_id} total={total}")
            publish_event(
                "order.final.failed",
                {
                    "order_id": order_id,
                    "reason": f"payment_declined:total_exceeds_limit({MAX_PAYMENT_TOTAL})",
                },
            )
        else:
            print(f"[payment:{container}] confirmed order={order_id} total={total}")
            publish_event(
                "order.final.confirmed",
                {"order_id": order_id, "total": total},
            )
    except Exception as e:
        print("payment handler error:", e)

    ch.basic_ack(delivery_tag=method.delivery_tag)


def listen_for_inventory_ok():
    while True:
        try:
            rabbitmq_connection = open_rabbitmq_connection()
            amqp_channel = rabbitmq_connection.channel()

            amqp_channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic")

            amqp_channel.queue_declare(queue=QUEUE_INVENTORY_OK)

            amqp_channel.queue_bind(
                exchange=EXCHANGE,
                queue=QUEUE_INVENTORY_OK,
                routing_key="order.inventory_ok",
            )

            amqp_channel.basic_consume(
                queue=QUEUE_INVENTORY_OK,
                on_message_callback=handle_inventory_ok,
            )

            amqp_channel.start_consuming()

        except Exception as e:
            print("RabbitMQ reconnect:", e)
            time.sleep(3)
