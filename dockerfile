# Base image
FROM python:3.12-slim

# Set workdir
WORKDIR /app

# Copy files
COPY model.py .
COPY requirements.txt .
COPY .env .

# Install dependencies
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Expose port
EXPOSE 8000

# Run app
CMD ["uvicorn", "model:app", "--host", "0.0.0.0", "--port", "8000"]
