# Stage 1: build dependencies
FROM python:3.11-slim
WORKDIR /app
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# # Create non-root user (security best practice)
RUN addgroup --system appgroup && adduser --system --group appuser
COPY app/ .

USER appuser
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "main:app"]
