from flask import Blueprint, request
from services.order_service import OrderService

order_bp = Blueprint("order", __name__)

@order_bp.route("/carga-masiva", methods=["POST"])
def cargar_productos():
    data = request.get_json()
    OrderService.cargar_productos(data)
    return "Productos creados", 201
