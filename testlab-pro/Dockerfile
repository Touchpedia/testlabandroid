# syntax=docker/dockerfile:1.6

FROM python:3.11-bookworm AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POETRY_VERSION=1.8.3 \
    APP_HOME=/app

WORKDIR ${APP_HOME}

# Install system dependencies (adb for device communication).
RUN apt-get update && \
    apt-get install -y --no-install-recommends adb python3-distutils python3-setuptools && \
    rm -rf /var/lib/apt/lists/*

# Copy dependency manifest and install Python packages.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source.
COPY . .

# Default command launches FastAPI backend (override for CLI runs).
CMD ["uvicorn", "backend.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
