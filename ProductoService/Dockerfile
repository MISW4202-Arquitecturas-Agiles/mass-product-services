# Imagen base
FROM python:3.10-slim

# Crear directorio de la app
WORKDIR /usr/src/app

# Copiar requirements.txt primero (mejor para cache de Docker)
COPY requirements.txt ./

# Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código
COPY . .

# Exponer el puerto Flask
EXPOSE 5000

# Comando para arrancar Flask
CMD ["sh", "-c", "python consumer.py & flask run --host=0.0.0.0 --port=5000"]