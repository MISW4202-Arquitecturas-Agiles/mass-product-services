from flask import Blueprint, request, jsonify
from services.producto_service import ProductoService

producto_bp = Blueprint("producto", __name__)

@producto_bp.route("/productos", methods=["GET"])
def listar_productos():
    productos = ProductoService.obtener_todos()
    productos_list = [p.to_dict() for p in productos]
    total = len(productos_list)
    return jsonify({
        "total": total,
        "productos": productos_list
        }), 200

@producto_bp.route("/productos", methods=["POST"])
def crear_producto():
    data = request.get_json()
    producto = ProductoService.crear_producto(data)
    return jsonify(producto.to_dict()), 201
