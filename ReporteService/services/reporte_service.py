import pika
import os
import json
from fpdf import FPDF
import io
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ERROR_QUEUE = "cola_productos_masiva_errores"

class ProfessionalPDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.set_text_color(44, 62, 80)
        self.cell(0, 15, 'REPORTE DE ERRORES - CREACIÓN MASIVA DE PRODUCTOS', 0, 1, 'C')
        
        # Fecha y hora del reporte
        self.set_font('Arial', '', 10)
        self.set_text_color(128, 128, 128)
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self.cell(0, 5, f'Generado el: {fecha_actual}', 0, 1, 'C')
        
        # Línea separadora
        self.set_draw_color(44, 62, 80)
        self.set_line_width(0.5)
        self.line(10, 35, 200, 35)
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

    def multi_cell_table(self, col_widths, row_height, data, header=None):
        """
        Crea una tabla con celdas que pueden contener texto multilínea y maneja salto de página automático.
        """
        if header:
            self._draw_table_header(header, col_widths)

        self.set_font('Arial', '', 9)
        self.set_text_color(0, 0, 0)

        for row in data:
            # Calcular altura necesaria para la fila
            max_lines = 1
            for i, cell_text in enumerate(row):
                lines_needed = len(self.get_string_width_lines(str(cell_text), col_widths[i]))
                max_lines = max(max_lines, lines_needed)
            cell_height = max(row_height, max_lines * 5)

            # Verificar si hay suficiente espacio en la página, si no, agregar nueva página
            if self.get_y() + cell_height > self.page_break_trigger:
                self.add_page()
                if header:
                    self._draw_table_header(header, col_widths)

            # Guardar posición Y
            y_before = self.get_y()

            # Alternar color de fondo
            row_index = data.index(row)
            if row_index % 2 == 0:
                self.set_fill_color(248, 249, 250)
            else:
                self.set_fill_color(255, 255, 255)

            # Dibujar celdas
            for i, cell_text in enumerate(row):
                x_pos = self.get_x()
                self.cell(col_widths[i], cell_height, '', 1, 0, '', True)
                self.set_xy(x_pos + 1, y_before + 1)
                self.multi_cell(col_widths[i] - 2, 4, str(cell_text), 0, 'L')
                self.set_xy(x_pos + col_widths[i], y_before)

            self.set_y(y_before + cell_height)

    def _draw_table_header(self, header, col_widths):
        self.set_font('Arial', 'B', 11)
        self.set_fill_color(52, 73, 94)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(header):
            self.cell(col_widths[i], 12, h, 1, 0, 'C', True)
        self.ln()
        self.set_font('Arial', '', 9)
        self.set_text_color(0, 0, 0)

    def get_string_width_lines(self, text, max_width):
        words = text.split(' ')
        lines = []
        current_line = ""
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            if self.get_string_width(test_line) <= max_width - 4:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
        return lines if lines else [""]

def consumir_errores_y_generar_pdf():
    # Configuración RabbitMQ
    rabbit_host = os.getenv("RABBITMQ_HOST")
    rabbit_port = int(os.getenv("RABBITMQ_PORT", 5672))
    rabbit_user = os.getenv("RABBITMQ_USER")
    rabbit_pass = os.getenv("RABBITMQ_PASS")

    logger.info(f"Conectando a RabbitMQ en {rabbit_host}:{rabbit_port} con usuario {rabbit_user}")

    credentials = pika.PlainCredentials(rabbit_user, rabbit_pass)
    params = pika.ConnectionParameters(host=rabbit_host, port=rabbit_port, credentials=credentials)

    # Conexión y consumo de errores
    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(queue=ERROR_QUEUE, durable=True)

    errores = []
    while True:
        method_frame, header_frame, body = channel.basic_get(ERROR_QUEUE)
        if method_frame is None:
            break
        try:
            data = json.loads(body)
            errores.append(data)
        except json.JSONDecodeError:
            logger.warning("Error al decodificar mensaje de la cola")
        finally:
            channel.basic_ack(delivery_tag=method_frame.delivery_tag)

    connection.close()
    logger.info(f"Se consumieron {len(errores)} errores de la cola.")

    # Generar PDF
    pdf = ProfessionalPDF()
    pdf.add_page()

    # Resumen ejecutivo
    pdf.set_font('Arial', 'B', 12)
    pdf.set_text_color(44, 62, 80)
    pdf.cell(0, 10, 'RESUMEN EJECUTIVO', 0, 1, 'L')

    pdf.set_font('Arial', '', 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 6, f'Total de errores procesados: {len(errores)}', 0, 1, 'L')

    if errores:
        tipos_errores = {}
        for error in errores:
            tipo = str(error.get("error", "Error desconocido"))[:50]
            tipos_errores[tipo] = tipos_errores.get(tipo, 0) + 1

        pdf.cell(0, 6, f'Tipos de errores únicos: {len(tipos_errores)}', 0, 1, 'L')
        pdf.ln(5)

        top_errores = sorted(tipos_errores.items(), key=lambda x: x[1], reverse=True)[:3]
        pdf.set_font('Arial', 'B', 10)
        pdf.cell(0, 6, 'Errores más frecuentes:', 0, 1, 'L')
        pdf.set_font('Arial', '', 9)
        for i, (error, count) in enumerate(top_errores, 1):
            pdf.cell(0, 5, f'{i}. {error} ({count} ocurrencias)', 0, 1, 'L')

    pdf.ln(10)

    # Tabla de errores
    if errores:
        pdf.set_font('Arial', 'B', 12)
        pdf.set_text_color(44, 62, 80)
        pdf.cell(0, 10, 'DETALLE DE ERRORES', 0, 1, 'L')
        pdf.ln(5)

        header = ['Descripción del Error', 'Datos del Objeto (JSON)']
        col_widths = [90, 100]
        table_data = []

        for error in errores:
            error_text = str(error.get("error", "Error no especificado"))
            data_json = json.dumps(error.get("data", {}), indent=2, ensure_ascii=False)
            table_data.append([error_text, data_json])

        pdf.multi_cell_table(col_widths, 8, table_data, header)
    else:
        pdf.set_font('Arial', 'I', 12)
        pdf.set_text_color(39, 174, 96)
        pdf.cell(0, 20, 'No se encontraron errores en la cola. ¡Excelente trabajo!', 0, 1, 'C')

    # Notas al pie
    pdf.ln(10)
    pdf.set_font('Arial', 'I', 8)
    pdf.set_text_color(128, 128, 128)
    pdf.cell(0, 5, 'Nota: Este reporte fue generado automáticamente desde la cola de errores de RabbitMQ.', 0, 1, 'L')
    pdf.cell(0, 5, 'Para más información, contacte al equipo de desarrollo.', 0, 1, 'L')

    # Devuelve PDF en memoria
    pdf_bytes = pdf.output(dest='S').encode('latin1')
    pdf_output = io.BytesIO(pdf_bytes)
    pdf_output.seek(0)
    return pdf_output
