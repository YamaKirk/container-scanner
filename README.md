# Container Security Scanner

A beautiful, user-friendly web application that scans Docker container images for vulnerabilities using Trivy.

## 🌟 Features

- **Simple Interface**: Just enter a Docker Hub image name and scan
- **Real-time Scanning**: Pull and scan images on-demand
- **Beautiful Results**: Color-coded vulnerability display by severity
- **Error Handling**: Helpful error messages and suggestions
- **Downloadable Reports**: Export scan results as JSON
- **Mobile Responsive**: Works on all devices

## 🚀 Quick Start

### For Users

1. Visit the deployed website
2. Enter a Docker image name (e.g., `nginx:latest`, `postgres:15`)
3. Click "Scan Image"
4. View results in seconds!

### Supported Image Formats

```
nginx:latest
postgres:15
redis:alpine
python:3.11-slim
docker.io/library/nginx:latest
```

## 🛠️ Deployment to Render.com

### Prerequisites

- GitHub account
- Render.com account (free tier)
- This repository pushed to GitHub

### Steps

1. **Push to GitHub**
   ```bash
   cd C:\Users\Admin\.gemini\antigravity\scratch\container-scanner-web
   git init
   git add .
   git commit -m "Initial commit: Container scanner web app"
   git remote add origin https://github.com/YOUR_USERNAME/container-scanner.git
   git push -u origin main
   ```

2. **Deploy on Render.com**
   - Go to [Render.com Dashboard](https://dashboard.render.com/)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Render will auto-detect the `render.yaml` configuration
   - Click "Create Web Service"
   - Wait 5-10 minutes for deployment

3. **Access Your App**
   - Render will provide a URL like: `https://container-scanner-xxxx.onrender.com`
   - Visit the URL and start scanning!

## 🏗️ Architecture

```
User Browser
    ↓
Frontend (HTML/CSS/JS)
    ↓
Flask API (/api/scan)
    ↓
Docker Pull → Trivy Scan → Results
```

## 📁 Project Structure

```
container-scanner-web/
├── app.py                 # Flask backend
├── requirements.txt       # Python dependencies
├── Dockerfile            # Container configuration
├── render.yaml           # Render.com deployment config
├── templates/
│   └── index.html        # Main UI
└── static/
    ├── style.css         # Styling
    └── app.js            # Frontend logic
```

## 🔧 Local Development

### Prerequisites

- Python 3.11+
- Docker installed
- Trivy installed

### Install Trivy

**Windows (Chocolatey):**
```powershell
choco install trivy
```

**Or download from:** https://github.com/aquasecurity/trivy/releases

### Run Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py

# Open browser to http://localhost:5000
```

## 🐛 Troubleshooting

### "Docker is not installed"
- Install Docker Desktop for Windows
- Ensure Docker is running
- Add Docker to PATH

### "Trivy is not installed"
- Install Trivy using Chocolatey or download binary
- Add Trivy to PATH

### "Image not found"
- Check image name spelling
- Verify tag exists
- Ensure image is public

### Deployment Issues on Render
- Check build logs in Render dashboard
- Verify Dockerfile builds locally first
- Ensure all files are committed to Git

## 🎨 Customization

### Change Colors

Edit `static/style.css`:
```css
/* Change gradient background */
background: linear-gradient(135deg, #YOUR_COLOR1 0%, #YOUR_COLOR2 100%);
```

### Add More Registries

Edit `app.py`:
```python
ALLOWED_REGISTRIES = ['docker.io', 'ghcr.io', 'quay.io', 'YOUR_REGISTRY']
```

### Adjust Scan Timeout

Edit `app.py`:
```python
MAX_SCAN_TIME = 300  # seconds
```

## 📊 API Documentation

### POST /api/scan

**Request:**
```json
{
  "image": "nginx:latest"
}
```

**Response:**
```json
{
  "image": "docker.io/library/nginx:latest",
  "scan_time": "2026-01-19T15:00:00",
  "summary": {
    "critical": 5,
    "high": 12,
    "medium": 23,
    "low": 45
  },
  "vulnerabilities": [
    {
      "vulnerability_id": "CVE-2024-1234",
      "package_name": "openssl",
      "installed_version": "1.1.1",
      "fixed_version": "1.1.2",
      "severity": "CRITICAL",
      "title": "Buffer overflow in OpenSSL"
    }
  ]
}
```

### GET /api/health

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-19T15:00:00"
}
```

## 🔒 Security Considerations

- Only scans **public** images (no authentication)
- Images are deleted after scanning
- 5-minute timeout per scan
- Rate limiting recommended for production

## 📝 License

MIT License - feel free to use and modify!

## 🤝 Contributing

Contributions welcome! Please open an issue or PR.

## 💡 Future Enhancements

- [ ] Scan history
- [ ] Email reports
- [ ] Scheduled scans
- [ ] Private registry support
- [ ] Comparison tool
- [ ] API authentication

---

Built with ❤️ using Flask, Trivy, and modern web technologies
