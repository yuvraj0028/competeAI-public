# Multi-stage build for a smaller final image
FROM python:3.12-slim as builder

# Set build environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    libxml2-dev \
    libxslt-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Final stage
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

WORKDIR /app

# Install runtime system dependencies for Playwright and Postgres
RUN apt-get update && apt-get install -y \
    libpq5 \
    libxml2 \
    libxslt1.1 \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.12/site-packages/ /usr/local/lib/python3.12/site-packages/
COPY --from=builder /usr/local/bin/ /usr/local/bin/

# Install playwright browsers AND their system dependencies.
# Disable recommends/suggests to avoid pulling ~100MB of optional apt packages
# (manpages, perl, gcc, etc.) on a fresh local build.
RUN printf 'APT::Install-Recommends "0";\nAPT::Install-Suggests "0";\n' \
      > /etc/apt/apt.conf.d/99norecommends \
    && playwright install chromium \
    && playwright install-deps chromium

# Copy project files
COPY . .

# Make all start scripts executable
RUN chmod +x /app/bashfiles/start.sh /app/bashfiles/web_start.sh /app/bashfiles/worker_start.sh /app/bashfiles/beat_start.sh

# No EXPOSE or ENV PORT needed, Render provides and handles these

# Run the initialization script
CMD ["/app/bashfiles/start.sh"]
