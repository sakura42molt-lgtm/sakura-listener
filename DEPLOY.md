# Deployment Guide

## Option 1: Modal (Recommended for Quick Demo)

### Prerequisites
- Modal account: https://modal.com
- Modal CLI: `pip install modal`

### Steps

1. **Authenticate Modal CLI**
   ```bash
   modal token new
   ```

2. **Deploy**
   ```bash
   cd ~/github-projects/sakura-listener
   modal deploy modal_deploy.py
   ```

3. **Get URL**
   Modal will provide a URL like: `https://your-username--sakura-listener-web.modal.run`

### Update Deployment
After making changes:
```bash
modal deploy modal_deploy.py
```

---

## Option 2: GitHub Pages (Free Static Hosting)

### Prerequisites
- GitHub account
- gh CLI (optional) or GitHub web interface

### Steps

1. **Create GitHub Repository**
   ```bash
   cd ~/github-projects/sakura-listener
   gh auth login  # If not already authenticated
   gh repo create sakura-listener --public --source=. --push
   ```
   
   Or manually via GitHub web interface:
   - Go to github.com/new
   - Create new repository named `sakura-listener`
   - Push local repo:
     ```bash
     git remote add origin https://github.com/YOUR_USERNAME/sakura-listener.git
     git branch -M main
     git push -u origin main
     ```

2. **Enable GitHub Pages**
   - Go to repository Settings → Pages
   - Source: Deploy from branch `main` → `/` (root)
   - Click Save
   - Wait 1-2 minutes for deployment

3. **Access**
   Your site will be live at:
   ```
   https://YOUR_USERNAME.github.io/sakura-listener/
   ```

---

## Option 3: Netlify (Drag & Drop)

1. Go to https://app.netlify.com/drop
2. Drag the entire `sakura-listener` folder
3. Get instant live URL

---

## Option 4: Vercel

1. Install Vercel CLI: `npm install -g vercel`
2. Deploy:
   ```bash
   cd ~/github-projects/sakura-listener
   vercel
   ```
3. Follow prompts

---

## Testing Locally

Simply open `index.html` in a browser:
```bash
open index.html  # macOS
```

Or use a local server:
```bash
python3 -m http.server 8000
# Visit http://localhost:8000
```

---

## Post-Deployment

After deployment, test:
1. Visit the URL
2. Grant microphone permissions
3. Click "Start Listening"
4. Say wake word ("hey sakura")
5. Speak a command
6. Check activity log

Configure OpenClaw endpoint in Settings to enable command forwarding.
