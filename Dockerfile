# Use official Python runtime as a parent image
FROM python:3.13-slim

# Set environment variables
# Prevent Python from writing pyc files to disc
ENV PYTHONDONTWRITEBYTECODE=1
# Prevent Python from buffering stdout and stderr
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system dependencies (if any are needed)
# libssl-dev might be useful for SSL troubleshooting, but slim usually has enough
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Expose the port defined in gunicorn.conf.py
EXPOSE 10000

# Run gunicorn
CMD ["gunicorn", "-c", "gunicorn.conf.py", "run:app"]
