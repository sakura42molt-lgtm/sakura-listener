# Quick Start Guide

## 30-Second Test

1. **Open the app** (already opened in your browser)
2. **Grant microphone access** when prompted
3. **Click "Start Listening"**
4. **Say "hey sakura"** (or "小樱")
5. **Speak your command** (e.g., "what's the weather")
6. **Check activity log** to see what was captured

That's it! The app is working if you see your wake word and command in the log.

---

## Deploy to Modal (2 minutes)

```bash
cd ~/github-projects/sakura-listener

# Install Modal (if not already)
pip install modal

# Authenticate (first time only)
modal token new

# Deploy
modal deploy modal_deploy.py
```

Modal will output your live URL. Share it with me to review!

---

## Create GitHub Repo (1 minute)

```bash
# Authenticate gh CLI (if not already)
gh auth login

# Create and push repo
gh repo create sakura-listener --public --source=. --push
```

Done! Your repo will be at: `github.com/YOUR_USERNAME/sakura-listener`

---

## Troubleshooting

**"Unsupported Browser"**  
→ Use Chrome or Edge

**Mic not working**  
→ Check browser permissions (chrome://settings/content/microphone)

**Wake word not detected**  
→ Speak clearly, try different variations in Settings

**Commands not sent**  
→ Configure endpoint URL in Settings panel

---

That's all you need! The app is ready to use and deploy. 🚀
