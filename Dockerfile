# STAGE 1: BUILDER STAGE
FROM python:3.9-slim AS builder

WORKDIR /app

COPY requirements.txt .

RUN pip install --user --no-cache-dir -r requirements.txt

# STAGE 2: RUNTIME STAGE
FROM python:3.9-slim

WORKDIR /app

RUN addgroup --system app && adduser --system --group app

COPY --from=builder /root/.local/lib/python3.9/site-packages /usr/local/lib/python3.9/site-packages

COPY --from=builder /root/.local/bin /usr/local/bin

COPY --chown=app:app . .

ENV PATH=/usr/local/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

USER app    

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]