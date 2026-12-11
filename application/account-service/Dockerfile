# 1. Use an official lightweight Python base image
FROM python:3.12-slim

# 2. Prevent Python from generating .pyc files
ENV PYTHONDONTWRITEBYTECODE=1

# 3. Send Python logs directly to the container output
ENV PYTHONUNBUFFERED=1

# 4. Set the working directory inside the container
WORKDIR /app

# 5. Copy dependency definitions first
COPY requirements.txt .

# 6. Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 7. Create a non-root application user
RUN useradd --create-home --uid 10001 appuser

# 8. Copy application source code
COPY --chown=appuser:appuser app.py db.py ./

# 9. Switch to the non-root user
USER appuser

# 10. Document the application port
EXPOSE 5001

# 11. Start the Flask application
CMD ["python", "app.py"]
