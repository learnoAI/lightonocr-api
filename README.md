# LightOnOCR-2 BBox API

FastAPI service for LightOnOCR-2-1B-bbox model deployment on DigitalOcean App Platform.

## Local Development

```bash
# Set API key
export API_KEY="your-secret-api-key"

# Install dependencies
pip install -r requirements.txt

# Run server
python main.py
```

## API Usage

### Health Check
```bash
curl http://localhost:8080/health
```

### OCR from Base64 Image
```bash
curl -X POST http://localhost:8080/ocr \
  -H "X-API-Key: your-secret-api-key" \
  -H "Content-Type: application/json" \
  -d '{"image_base64": "<base64-encoded-image>"}'
```

### OCR from File Upload
```bash
curl -X POST http://localhost:8080/ocr/upload \
  -H "X-API-Key: your-secret-api-key" \
  -F "file=@document.png"
```

## Deploy to DigitalOcean App Platform

1. Push this repo to GitHub
2. Go to DigitalOcean App Platform
3. Create new app from your GitHub repo
4. Set environment variable `API_KEY` as a secret
5. Use `professional-l` instance size (8 GB RAM minimum for the model)
6. Deploy

The app spec in `.do/app.yaml` will be auto-detected.

## Response Format

```json
{
  "text": "Extracted text without special tokens",
  "raw_output": "Raw output including bbox tokens like <bbox>x1,y1,x2,y2</bbox>"
}
```

Bounding box coordinates are normalized to [0, 1000].
