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
COPY setup.py .
COPY app ./app

# Make sure alembic/versions directory exists
RUN mkdir -p /app/alembic/versions

# Create the start script to handle migration issues
RUN echo '#!/bin/bash' > /app/start.sh && \
    echo 'set -e' >> /app/start.sh && \
    echo '' >> /app/start.sh && \
    echo '# Force clean alembic state' >> /app/start.sh && \
    echo 'echo "Cleaning alembic state..."' >> /app/start.sh && \
    echo 'rm -rf /app/alembic/versions/*' >> /app/start.sh && \
    echo '' >> /app/start.sh && \
    echo '# Connect to postgres and reset alembic_version table' >> /app/start.sh && \
    echo 'echo "Resetting alembic_version table..."' >> /app/start.sh && \
    echo 'sleep 3' >> /app/start.sh && \
    echo 'PGPASSWORD=testpassword psql -h db -U testuser -d testdb -c "DROP TABLE IF EXISTS alembic_version;"' >> /app/start.sh && \
    echo '' >> /app/start.sh && \
    echo '# Initialize the database from scratch' >> /app/start.sh && \
    echo 'echo "Initializing database from scratch..."' >> /app/start.sh && \
    echo 'alembic revision --autogenerate -m "Initial migration"' >> /app/start.sh && \
    echo 'alembic upgrade head' >> /app/start.sh && \
    echo '' >> /app/start.sh && \
    echo '# Run setup' >> /app/start.sh && \
    echo 'echo "Running setup..."' >> /app/start.sh && \
    echo 'python setup.py' >> /app/start.sh && \
    echo '' >> /app/start.sh && \
    echo 'echo "Starting server..."' >> /app/start.sh && \
    echo 'uvicorn main:app --host 0.0.0.0 --port 8000' >> /app/start.sh && \
    chmod +x /app/start.sh

# Install postgres client for the script
RUN apt-get update && apt-get install -y postgresql-client

CMD ["./start.sh"]