FROM node:22-slim AS node_base
FROM python:3.11-slim

# Copy Node.js 22 and npm directly from the official Node image
COPY --from=node_base /usr/local/bin /usr/local/bin
COPY --from=node_base /usr/local/lib/node_modules /usr/local/lib/node_modules

# Install git and ffmpeg
RUN apt-get update && apt-get install -y --no-install-recommends \
    git ffmpeg ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Build the bgutil PO Token provider server (match version to requirements.txt)
ARG BGUTIL_VERSION=2.0.2
RUN git clone --single-branch --branch ${BGUTIL_VERSION} \
      https://github.com/Brainicism/bgutil-ytdlp-pot-provider.git /opt/bgutil \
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
