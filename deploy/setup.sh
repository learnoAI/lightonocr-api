#!/bin/bash
set -e

echo "=== LightOnOCR-2 API Setup ==="

# Update system
apt-get update && apt-get upgrade -y

# Install dependencies
apt-get install -y python3.11 python3.11-venv python3-pip git

# Create app user
useradd -m -s /bin/bash ocr || true

# Create app directory
mkdir -p /opt/lightonocr-api
cd /opt/lightonocr-api

# Clone repo
if [ -d ".git" ]; then
    git pull
else
    git clone https://github.com/learnoAI/lightonocr-api.git .
fi

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Download model (this takes a while)
echo "Downloading model... (this may take 10-15 minutes)"
python -c "
from transformers import LightOnOcrForConditionalGeneration, LightOnOcrProcessor
print('Downloading model...')
LightOnOcrForConditionalGeneration.from_pretrained('lightonai/LightOnOCR-2-1B-bbox')
print('Downloading processor...')
LightOnOcrProcessor.from_pretrained('lightonai/LightOnOCR-2-1B-bbox')
print('Done!')
"

# Set ownership
chown -R ocr:ocr /opt/lightonocr-api

# Install systemd service
cp deploy/lightonocr.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable lightonocr

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Set your API key: sudo nano /etc/systemd/system/lightonocr.service"
echo "   Change API_KEY=changeme to your secret key"
echo "2. Reload: sudo systemctl daemon-reload"
echo "3. Start: sudo systemctl start lightonocr"
echo "4. Check status: sudo systemctl status lightonocr"
echo "5. View logs: sudo journalctl -u lightonocr -f"
