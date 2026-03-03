# Housing Staff Matching - Modern Docker Image with Gurobi
# Updated: March 2026
FROM ubuntu:24.04

ARG GRB_VERSION=11.0.1
ARG PYTHON_VERSION=3.12
LABEL vendor="MIT McCormick"
LABEL version="2.0"
LABEL description="Housing staff matching with Gurobi"

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PIP_BREAK_SYSTEM_PACKAGES=1

# Install Python and system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3=${PYTHON_VERSION}* \
    python3-pip \
    ca-certificates \
    wget \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies with specific versions
RUN pip3 install --no-cache-dir \
    numpy>=2.0.0 \
    pandas>=2.2.0 \
    Flask>=3.0.0 \
    flask-cors>=4.0.0 \
    flask-httpauth>=4.8.0 \
    gunicorn>=22.0.0 \
    psutil>=5.9.0 \
    gurobipy==${GRB_VERSION}

# Create working directory
WORKDIR /app

# Copy application files from app/ subdirectory
COPY app/app.py .
COPY app/wsgi.py .
COPY app/gunicorn_config.py .
COPY app/gurobi.lic .
COPY app/src/ src/
COPY app/static/ static/
COPY app/templates/ templates/

# Copy data directory
COPY data/ /data/

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python3 -c "import requests; requests.get('http://localhost:8000/', timeout=5)" || exit 1

# Run the application
CMD ["gunicorn", "--config", "gunicorn_config.py", "wsgi:app"]
