FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY main.py .

# Pre-download the model during build to speed up cold starts
RUN python -c "from transformers import LightOnOcrForConditionalGeneration, LightOnOcrProcessor; \
    LightOnOcrForConditionalGeneration.from_pretrained('lightonai/LightOnOCR-2-1B-bbox'); \
    LightOnOcrProcessor.from_pretrained('lightonai/LightOnOCR-2-1B-bbox')"

EXPOSE 8080

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
