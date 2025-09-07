from models.producto import Producto
from config.database import db

class ProductoService:

    @staticmethod
    def crear_producto(data):
        producto = Producto(
            sku=data["sku"],
            nombre=data["nombre"],
            descripcion=data.get("descripcion"),
            proveedor_id=data["proveedor_id"],
            fabricante=data.get("fabricante"),
            valor_unitario=data["valor_unitario"],
            unidad_medida=data.get("unidad_medida"),
            categoria=data.get("categoria"),
            requiere_cadena_frio=data.get("requiere_cadena_frio", False),
            vida_util_meses=data.get("vida_util_meses"),
            tiempo_entrega_dias=data.get("tiempo_entrega_dias"),
        )
        db.session.add(producto)
        db.session.commit()
        return producto
    
    @staticmethod
    def obtener_todos():
        return Producto.query.all()
