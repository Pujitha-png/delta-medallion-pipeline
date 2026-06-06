# Multi-stage build for Delta Lakehouse Explorer
# Stage 1: Build React app
FROM node:18-alpine AS react-builder

WORKDIR /app/ui

# Copy package files
COPY explorer/ui/package.json explorer/ui/package-lock.json* ./

# Install dependencies
RUN npm ci

# Copy source code
COPY explorer/ui/public ./public
COPY explorer/ui/src ./src

# Build React app
RUN npm run build

# Stage 2: Final image with Python Flask API and static React build
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy Flask API code
COPY explorer/api ./api
COPY pipeline ./pipeline

# Copy React build from builder stage
COPY --from=react-builder /app/ui/build ./static

# Create data directory for mounting
RUN mkdir -p /app/data/lakehouse

# Expose ports
EXPOSE 5000

# Set environment variables
ENV FLASK_APP=api.app
ENV FLASK_ENV=production
ENV FLASK_HOST=0.0.0.0
ENV FLASK_PORT=5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:5000/api/health || exit 1

# Run Flask application and serve React app
CMD ["python", "-m", "flask", "run"]
