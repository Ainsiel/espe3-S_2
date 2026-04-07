FROM python:3.11-slim

WORKDIR /app

# Dependencias para compilar algunos paquetes de IA
RUN apt-get update && apt-get install -y gcc g++ && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Crear carpetas necesarias
RUN mkdir -p documentos chroma_db

# Ejecutar la ingesta y luego el programa (opcional, mejor manual)
CMD ["python", "main.py"]