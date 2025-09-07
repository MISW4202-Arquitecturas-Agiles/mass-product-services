from flask import Blueprint, send_file
from services.reporte_service import consumir_errores_y_generar_pdf

reporte_bp = Blueprint("reporte_bp", __name__)

@reporte_bp.route("/api/generar-reporte-errores", methods=["GET"])
def generar_reporte():
    pdf_output = consumir_errores_y_generar_pdf()
    return send_file(
        pdf_output,
        mimetype="application/pdf",
        download_name="reporte_errores.pdf",
        as_attachment=True
    )
