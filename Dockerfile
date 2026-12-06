FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=10000

WORKDIR /app
COPY atelier-ecommerce/backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY atelier-ecommerce /app/atelier-ecommerce
WORKDIR /app/atelier-ecommerce/backend

EXPOSE 10000
CMD ["sh", "-c", "python seed.py && exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-10000}"]
