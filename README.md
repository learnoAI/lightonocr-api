# LightOnOCR-2 BBox API

FastAPI service for LightOnOCR-2-1B-bbox model deployment on DigitalOcean Droplet.

## Deploy to DigitalOcean Droplet

### 1. Create Droplet
- Image: Ubuntu 24.04 LTS
- Size: **8 GB RAM minimum** (recommend 16 GB for better performance)
- Add your SSH key

### 2. SSH into Droplet and Run Setup
```bash
ssh root@YOUR_DROPLET_IP

# Clone and run setup
git clone https://github.com/learnoAI/lightonocr-api.git /opt/lightonocr-api
cd /opt/lightonocr-api
chmod +x deploy/setup.sh
./deploy/setup.sh
```

### 3. Configure API Key
```bash
sudo nano /etc/systemd/system/lightonocr.service
# Change API_KEY=changeme to your secret key
sudo systemctl daemon-reload
sudo systemctl start lightonocr
```

### 4. (Optional) Add Nginx for HTTPS
```bash
apt install -y nginx certbot python3-certbot-nginx
cp deploy/nginx.conf /etc/nginx/sites-available/lightonocr
ln -s /etc/nginx/sites-available/lightonocr /etc/nginx/sites-enabled/
rm /etc/nginx/sites-enabled/default
nginx -t && systemctl restart nginx

# Add SSL (replace with your domain)
certbot --nginx -d your-domain.com
```

## API Usage

### Health Check
```bash
curl http://YOUR_DROPLET_IP:8080/health
```

### OCR from File Upload
```bash
curl -X POST http://YOUR_DROPLET_IP:8080/ocr/upload \
  -H "X-API-Key: your-secret-api-key" \
  -F "file=@document.png"
```

### OCR from Base64 Image
```bash
curl -X POST http://YOUR_DROPLET_IP:8080/ocr \
  -H "X-API-Key: your-secret-api-key" \
  -H "Content-Type: application/json" \
  -d '{"image_base64": "<base64-encoded-image>"}'
```

## Response Format

```json
{
  "text": "Extracted text without special tokens",
  "raw_output": "Raw output including bbox tokens like <bbox>x1,y1,x2,y2</bbox>"
}
```

Bounding box coordinates are normalized to [0, 1000].

## Management Commands

```bash
# Check status
sudo systemctl status lightonocr

# View logs
sudo journalctl -u lightonocr -f

# Restart
sudo systemctl restart lightonocr
```

## Local Development

```bash
export API_KEY="your-secret-api-key"
pip install -r requirements.txt
python main.py
```
