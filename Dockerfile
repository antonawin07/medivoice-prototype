FROM python:3.10-slim

WORKDIR /app

# Install system dependencies for audio processing
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements FIRST for better caching
COPY requirements.txt .

# CRITICAL FIX: 
# 1. Install OLD setuptools (78.x) that STILL has pkg_resources
# 2. Upgrade pip separately 
# 3. Use --no-build-isolation so Whisper sees our pinned setuptools
RUN pip install --no-cache-dir "setuptools<79" && \
    pip install --no-cache-dir --upgrade pip wheel && \
    pip install --no-cache-dir --no-build-isolation -r requirements.txt

# Copy application code
COPY . .

# Create data directory for persistent DB
RUN mkdir -p /app/data

EXPOSE 8501

# Run Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]