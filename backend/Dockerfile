FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1

# Set work directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY alembic.ini .
COPY alembic ./alembic
COPY main.py .
COPY app ./app

# Make sure alembic/versions directory exists
RUN mkdir -p /app/alembic/versions

# Create the start script for plant app
RUN echo '#!/bin/bash' > /app/start.sh && \
    echo 'set -e' >> /app/start.sh && \
    echo '' >> /app/start.sh && \
    echo '# Wait for database to be ready' >> /app/start.sh && \
    echo 'echo "Waiting for database..."' >> /app/start.sh && \
    echo 'sleep 10' >> /app/start.sh && \
    echo '' >> /app/start.sh && \
    echo '# Run database migrations' >> /app/start.sh && \
    echo 'echo "Running database migrations..."' >> /app/start.sh && \
    echo 'alembic upgrade head' >> /app/start.sh && \
    echo '' >> /app/start.sh && \
    echo '# Start the PlantPulse API server' >> /app/start.sh && \
    echo 'echo "Starting PlantPulse API server..."' >> /app/start.sh && \
    echo 'uvicorn main:app --host 0.0.0.0 --port 8000' >> /app/start.sh && \
    chmod +x /app/start.sh

# Install postgres client for database operations
RUN apt-get update && apt-get install -y postgresql-client && apt-get clean

CMD ["./start.sh"]