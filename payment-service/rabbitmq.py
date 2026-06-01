import json

import pika

from config import EXCHANGE, RABBIT_HOST, RABBIT_PASS, RABBIT_PORT, RABBIT_USER


def open_rabbitmq_connection():
    return pika.BlockingConnection(
        pika.ConnectionParameters(
            host=RABBIT_HOST,
            port=RABBIT_PORT,
            credentials=pika.PlainCredentials(RABBIT_USER, RABBIT_PASS),
        )
    )


def publish_event(routing_key: str, payload: dict):
    rabbitmq_connection = open_rabbitmq_connection()
    amqp_channel = rabbitmq_connection.channel()

    amqp_channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic")

    amqp_channel.basic_publish(
        exchange=EXCHANGE,
        routing_key=routing_key,
        body=json.dumps(payload).encode("utf-8"),
    )

    rabbitmq_connection.close()
