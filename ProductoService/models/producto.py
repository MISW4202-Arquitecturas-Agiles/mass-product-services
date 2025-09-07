from datetime import datetime
from config.database import db

class Producto(db.Model):
    __tablename__ = "productos"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    sku = db.Column(db.String(50), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(255))
    proveedor_id = db.Column(db.String(50), nullable=False)
    fabricante = db.Column(db.String(100))
    valor_unitario = db.Column(db.Float, nullable=False)
    unidad_medida = db.Column(db.String(50))
    categoria = db.Column(db.String(50))
    requiere_cadena_frio = db.Column(db.Boolean, default=False)
    vida_util_meses = db.Column(db.Integer)
    tiempo_entrega_dias = db.Column(db.Integer)
    estado = db.Column(db.String(20), default="activo")
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": getattr(self, "id", None),
            "sku": self.sku,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "proveedor_id": self.proveedor_id,
            "fabricante": self.fabricante,
            "valor_unitario": self.valor_unitario,
            "unidad_medida": self.unidad_medida,
            "categoria": self.categoria,
            "requiere_cadena_frio": self.requiere_cadena_frio,
            "vida_util_meses": self.vida_util_meses,
            "tiempo_entrega_dias": self.tiempo_entrega_dias,
            "estado": self.estado,
            "fecha_creacion": (
                self.fecha_creacion.isoformat() if self.fecha_creacion else None
            ),
        }
