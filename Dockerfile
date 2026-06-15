FROM python:3.11-slim

WORKDIR /backend

# Install system dependencies needed for compiling certs or libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy and install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend app source code
COPY . .

# Expose FastAPI default port
EXPOSE 8000

# Set environment path to enable proper app package discovery
ENV PYTHONPATH=/backend

# Start uvicorn server in sync thread pool mode
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
