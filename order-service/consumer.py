import json
import time

from config import EXCHANGE, QUEUE_FINAL
from rabbitmq import open_rabbitmq_connection
from store import orders


def handle_final_message(ch, method, properties, body):
    try:
        data = json.loads(body)
        order_id = data.get("order_id")

        if order_id and order_id in orders:
            if method.routing_key.endswith("confirmed"):
                orders[order_id]["status"] = "CONFIRMED"
            elif method.routing_key.endswith("failed"):
                orders[order_id]["status"] = "FAILED"
                orders[order_id]["reason"] = data.get("reason")
    except Exception as e:
        print("order final handler error:", e)

    ch.basic_ack(delivery_tag=method.delivery_tag)


def listen_for_results():
    while True:
        try:
            rabbitmq_connection = open_rabbitmq_connection()
            amqp_channel = rabbitmq_connection.channel()

            amqp_channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic")

            amqp_channel.queue_declare(queue=QUEUE_FINAL)

            amqp_channel.queue_bind(
                exchange=EXCHANGE,
                queue=QUEUE_FINAL,
                routing_key="order.final.#",
            )

            amqp_channel.basic_consume(
                queue=QUEUE_FINAL,
                on_message_callback=handle_final_message,
            )

            amqp_channel.start_consuming()

        except Exception as e:
            print("RabbitMQ reconnect:", e)
            time.sleep(3)
