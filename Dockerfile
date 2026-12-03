FROM python:3.11-slim

# Install Node.js 22, ffmpeg, and git
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl git ffmpeg ca-certificates \
    && curl -fsSL https://nodesource.com | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Build the bgutil PO Token provider server (match version to requirements.txt)
ARG BGUTIL_VERSION=2.0.2
RUN git clone --single-branch --branch ${BGUTIL_VERSION} https://github.com /opt/bgutil \
    && cd /opt/bgutil/server \
    && npm ci \
    && npx tsc

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy your Flask app files
COPY . .

# Start the token provider in the background, then start Gunicorn on Render's $PORT
CMD ["sh", "-c", "node /opt/bgutil/server/build/main.js & exec gunicorn --bind 0.0.0.0:${PORT:-10000} app:app"]
