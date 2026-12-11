# Use lightweight Python base image
FROM python:3.12-slim

# Prevent Python bytecode generation
ENV PYTHONDONTWRITEBYTECODE=1

# Ensure logs appear immediately
ENV PYTHONUNBUFFERED=1

# Set application working directory
WORKDIR /app

# Copy dependency definitions first
COPY requirements.txt .

# Install application dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create a dedicated non-root user
RUN useradd --create-home --uid 10001 appuser

# Copy application source code
COPY --chown=appuser:appuser app.py .

# Run application as non-root user
USER appuser

# Document application port
EXPOSE 5003

# Start Notification Service
CMD ["python", "app.py"]
