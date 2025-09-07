# Imagen base
FROM python:3.13-slim

# Crear directorio de trabajo
WORKDIR /app

# Copiar dependencias
COPY requirements.txt .

# Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código del servicio
COPY . .

# Exponer el puerto de Flask
EXPOSE 5002

# Comando de arranque
CMD ["python", "app.py"]
