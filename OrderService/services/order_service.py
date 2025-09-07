import os
import pika
import json

class OrderService:

    @staticmethod
    def cargar_productos(data):
        rabbit_host = os.getenv("RABBITMQ_HOST")
        rabbit_port = int(os.getenv("RABBITMQ_PORT"))
        rabbit_user = os.getenv("RABBITMQ_USER")
        rabbit_pass = os.getenv("RABBITMQ_PASS")

        credentials = pika.PlainCredentials(rabbit_user, rabbit_pass)
        parameters = pika.ConnectionParameters(
            host=rabbit_host,
            port=rabbit_port,
            credentials=credentials
        )
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()

        channel.queue_declare(queue='cola_productos_masiva', durable=True)

        for producto in data:
            mensaje = json.dumps(producto).encode("utf-8")
            channel.basic_publish(
                exchange='',
                routing_key='cola_productos_masiva',
                body=mensaje
            )
            print(f"Producto enviado a la cola: {producto}")

        connection.close()
        return {"status": "ok", "total": len(data)}
