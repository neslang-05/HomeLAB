# Home Lab Object Detection Server

A lightweight, efficient person detection server designed for low-spec Linux systems (Intel 1st gen i3, 4GB RAM). Detects persons via webcam, sends email alerts, and streams a live MJPEG feed with BasicAuth protection.

## Features

- **Lightweight Detection**: MobileNet-SSD model optimized for low-end hardware
- **Motion Pre-Check**: Frame-differencing motion detection to skip unnecessary inference
- **Email Alerts**: Debounced SMTP notifications on person detection
- **Live MJPEG Stream**: Protected with HTTP Basic Authentication
- **Status API**: JSON endpoint with real-time detection info
- **Systemd Integration**: Run as a background service
- **Minimal Dependencies**: Flask, OpenCV, numpy, python-dotenv

## System Requirements

- Python 3.7+
- Linux (tested on Ubuntu 20.04)
- Webcam or USB camera
- 4GB RAM minimum
- 2GB free disk space

## Setup

### 1. Clone and Create Virtual Environment

```bash
cd /path/to/detector
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Download Model Files

Download the MobileNet-SSD model files:

```bash
mkdir -p model
cd model

# Download prototxt
wget https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/master/MobileNetSSD_deploy.prototxt

# Download caffemodel (large file ~23MB)
wget https://github.com/chuanqi305/MobileNet-SSD/raw/master/MobileNetSSD_deploy.caffemodel

cd ..
```

**Note**: The model files are placeholders in this repository. You must download them from the links above.

### 4. Configure Environment

```bash
cp .env.example .env
nano .env  # Edit with your settings
```

**Key Configuration Variables:**

- `HOST`: Web server bind address (0.0.0.0 for all interfaces)
- `PORT`: Web server port (default 5000)
- `AUTH_USER` / `AUTH_PASS`: BasicAuth credentials
- `WEBCAM_INDEX`: Camera device index (usually 0)
- `WIDTH` / `HEIGHT`: Frame resolution (320x240 recommended)
- `INFER_EVERY`: Run inference every N frames if no motion
- `MOTION_THRESHOLD`: Pixel area threshold for motion detection (10000)
- `SMTP_*`: Email configuration (Gmail requires app-specific password)
- `DEBOUNCE_SECONDS`: Minimum time between alert emails (300 = 5 min)

### 5. Test Locally

```bash
source venv/bin/activate
python app.py
```

Visit `http://localhost:5000` in your browser (credentials from .env).

## Running as Systemd Service

### 1. Copy Service File

```bash
sudo cp systemd/detector.service /etc/systemd/system/
sudo nano /etc/systemd/system/detector.service
```

### 2. Update Paths and Username

Replace:
- `YOUR_USERNAME`: Your Linux user account
- `/path/to/detector`: Absolute path to the project directory

Example:
```
User=pi
WorkingDirectory=/home/pi/detector
Environment="PATH=/home/pi/detector/venv/bin"
ExecStart=/home/pi/detector/venv/bin/python app.py
```

### 3. Enable and Start Service

```bash
sudo systemctl daemon-reload
sudo systemctl enable detector.service
sudo systemctl start detector.service
```

### 4. View Logs

```bash
sudo journalctl -u detector.service -f
```

## Email Configuration (Gmail Example)

1. Enable 2-factor authentication on your Google account
2. Generate an app-specific password: https://myaccount.google.com/apppasswords
3. Set in `.env`:
   ```
   SMTP_USER=your_email@gmail.com
   SMTP_PASS=your_app_password
   EMAIL_FROM=your_email@gmail.com
   EMAIL_TO=recipient@example.com
   ```

## Web Interface

### Endpoints

| Endpoint | Auth | Description |
|----------|------|-------------|
| `/` | Yes | HTML dashboard with live stream |
| `/video_feed` | Yes | MJPEG stream (multipart/x-mixed-replace) |
| `/status` | Yes | JSON detection status |
| `/snapshot` | Yes | Latest JPEG frame |

### Status JSON

```json
{
  "detected": true,
  "class": "person",
  "confidence": 0.95,
  "count": 1,
  "timestamp": "2024-12-12 14:30:45"
}
```

## Secure Remote Access with Cloudflare Tunnel

For secure external access without port forwarding:

### 1. Install Cloudflared

```bash
curl -L --output cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared.deb
```

### 2. Authenticate

```bash
cloudflared tunnel login
```

### 3. Create Tunnel

```bash
cloudflared tunnel create detector
cloudflared tunnel route dns detector example.com
```

### 4. Configure Tunnel (`~/.cloudflared/config.yml`)

```yaml
tunnel: detector
credentials-file: /home/YOUR_USER/.cloudflared/detector-credentials.json

ingress:
  - hostname: detector.example.com
    service: http://localhost:5000
  - service: http_status:404
```

### 5. Run as Service

```bash
sudo cloudflared service install
sudo systemctl start cloudflared
sudo systemctl enable cloudflared
```

Access via `https://detector.example.com` with your BasicAuth credentials.

## Performance Tuning

- **Reduce inference**: Increase `INFER_EVERY` (default 3)
- **Lower motion threshold**: Decrease `MOTION_THRESHOLD` for more sensitive pre-check
- **Smaller frames**: Reduce `WIDTH` and `HEIGHT` (minimum 160x120)
- **Disable stream**: Comment out MJPEG generation if not needed

## Troubleshooting

### Camera Not Found
```bash
ls -la /dev/video*
# Set WEBCAM_INDEX to the correct device
```

### Email Not Sending
- Check credentials in `.env`
- Gmail: Verify app-specific password is set correctly
- Check firewall: port 587 must be open

### High CPU Usage
- Increase `INFER_EVERY` value
- Reduce frame resolution
- Disable MJPEG stream if only using status API

### Memory Leaks
- Monitor with: `top -p $(pidof python)`
- Restart service: `sudo systemctl restart detector.service`

## Project Structure

```
detector/
├── app.py                    # Main entry point
├── camera.py                 # Camera thread and frame capture
├── detector.py               # MobileNet-SSD inference
├── notifier.py               # Email notifications
├── web.py                    # Flask web server
├── config.py                 # Configuration loader
├── requirements.txt          # Python dependencies
├── .env.example              # Configuration template
├── README.md                 # This file
├── model/                    # Model directory
│   ├── MobileNetSSD_deploy.prototxt
│   └── MobileNetSSD_deploy.caffemodel
├── static/                   # Static files (empty)
├── templates/
│   └── index.html            # Web dashboard
└── systemd/
    └── detector.service      # Systemd unit file
```

## License

MIT License

## Support

For issues or feature requests, check logs with:
```bash
sudo journalctl -u detector.service -n 50
```

And verify camera and model files are accessible:
```bash
ls -la /dev/video0
ls -la model/MobileNetSSD_deploy.*
```
