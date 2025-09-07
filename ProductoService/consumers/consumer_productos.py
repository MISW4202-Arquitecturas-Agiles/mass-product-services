import os
import pika
import json
from services.producto_service import ProductoService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ERROR_QUEUE = "cola_productos_masiva_errores"

def enviar_a_errores(channel, body, error):
    channel.queue_declare(queue=ERROR_QUEUE, durable=True)
    mensaje_error = {
        "error": str(error),
        "data": json.loads(body)
    }
    channel.basic_publish(
        exchange='',
        routing_key=ERROR_QUEUE,
        body=json.dumps(mensaje_error)
    )
    logger.info("Mensaje enviado a cola de errores: %s", mensaje_error)

def start_consumer(app):
    rabbit_host = os.getenv("RABBITMQ_HOST")
    rabbit_port = int(os.getenv("RABBITMQ_PORT"))
    rabbit_user = os.getenv("RABBITMQ_USER")
    rabbit_pass = os.getenv("RABBITMQ_PASS")

    credentials = pika.PlainCredentials(rabbit_user, rabbit_pass)
    params = pika.ConnectionParameters(host=rabbit_host, port=rabbit_port, credentials=credentials)

    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(queue="cola_productos_masiva", durable=True)

    def callback(ch, method, properties, body):
        try:
            data = json.loads(body)
            logger.info("Producto recibido: %s", data)
            # Ejecutar dentro del context de Flask
            with app.app_context():
                ProductoService.crear_producto(data)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            logger.error("Error procesando producto: %s", e)
            # Enviar a la cola de errores y hacer ack del mensaje original
            enviar_a_errores(channel, body, e)
            ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(queue="cola_productos_masiva", on_message_callback=callback, auto_ack=False)
    print(" [*] Esperando mensajes de productos masivos...")
    channel.start_consuming()
