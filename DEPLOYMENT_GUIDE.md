# Deploying to Render.com - Step by Step Guide

## Prerequisites ✅

- [x] Render.com account created and linked to GitHub
- [ ] GitHub repository created
- [ ] Code pushed to GitHub

## Step 1: Create GitHub Repository

1. Go to https://github.com/new
2. Fill in:
   - **Repository name**: `container-scanner` (or your preferred name)
   - **Description**: "Web-based container security scanner"
   - **Visibility**: Public (recommended for free tier)
   - **DO NOT** initialize with README (we already have files)
3. Click "Create repository"

## Step 2: Push Code to GitHub

Open PowerShell and run:

```powershell
cd C:\Users\Admin\.gemini\antigravity\scratch\container-scanner-web

# Initialize git
git init

# Configure git (if not already done)
git config user.name "YamaKirk"
git config user.email "kirk.synnestvedt@gmail.com"

# Add all files
git add .

# Commit
git commit -m "Initial commit: Container security scanner web app"

# Add remote (REPLACE WITH YOUR REPO URL)
git remote add origin https://github.com/YamaKirk/container-scanner.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 3: Deploy on Render.com

1. **Go to Render Dashboard**
   - Visit: https://dashboard.render.com/

2. **Create New Web Service**
   - Click "New +" button (top right)
   - Select "Web Service"

3. **Connect Repository**
   - Click "Connect account" if not connected
   - Find your `container-scanner` repository
   - Click "Connect"

4. **Configure Service** (Render auto-detects from render.yaml)
   - **Name**: container-scanner (or your choice)
   - **Environment**: Docker
   - **Plan**: Free
   - **Region**: Oregon (or closest to you)
   
   Render will automatically use the `render.yaml` configuration!

5. **Deploy**
   - Click "Create Web Service"
   - Wait 5-10 minutes for build and deployment
   - Watch the logs for progress

## Step 4: Access Your App

Once deployed, Render provides a URL like:
```
https://container-scanner-xxxx.onrender.com
```

Visit this URL and you're live! 🎉

## Step 5: Test the Scanner

1. Enter an image name: `nginx:latest`
2. Click "Scan Image"
3. Wait 30-60 seconds
4. View the vulnerability results!

## Troubleshooting

### Build Fails

**Check the logs in Render dashboard:**
- Look for error messages
- Common issues:
  - Dockerfile syntax errors
  - Missing dependencies
  - Docker build timeouts

**Solution:**
- Fix the issue locally
- Commit and push changes
- Render auto-deploys on new commits

### App Crashes on Startup

**Check Runtime Logs:**
- Go to Render dashboard → Logs
- Look for Python errors

**Common issues:**
- Port configuration (should be 5000)
- Missing environment variables
- Gunicorn configuration

### Scan Fails

**"Docker is not installed":**
- This is expected on Render free tier
- Render's free tier doesn't support Docker-in-Docker
- **Solution**: Use a different hosting option or upgrade to paid tier

**Alternative Hosting Options:**
1. **Railway.app** - Supports Docker-in-Docker on free tier
2. **Fly.io** - Better Docker support
3. **Self-hosted** - Run on your own machine

## Important Notes for Render Free Tier

⚠️ **Limitation**: Render's free tier may not support Docker-in-Docker, which means the scanner won't be able to pull and scan images.

**Recommended Alternative**: Deploy to **Railway.app** instead, which has better Docker support on free tier.

## Alternative: Deploy to Railway.app

1. Go to https://railway.app/
2. Sign in with GitHub
3. Click "New Project"
4. Select "Deploy from GitHub repo"
5. Choose your `container-scanner` repository
6. Railway auto-detects Dockerfile
7. Click "Deploy"
8. Wait for deployment
9. Get your URL from Railway dashboard

Railway's free tier includes $5/month credit, which should be enough for testing!

## Next Steps

- Test with different images
- Share the URL with others
- Monitor usage in Render/Railway dashboard
- Add custom domain (optional)

---

**Need Help?**
- Check Render docs: https://render.com/docs
- Check Railway docs: https://docs.railway.app/
- Review app logs for errors
