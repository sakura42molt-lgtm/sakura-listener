# Sakura Listener - Access Information 🌸

## Live URL
**https://hao-ai-lab--sakura-listener-web.modal.run**

## Authentication Token (Today: 2026-02-23)
```
sakura_MjAyNi0wMi0yM3Nh
```

## Quick Access
Two ways to authenticate:

### Option 1: URL Parameter (Recommended)
Visit with token in URL:
```
https://hao-ai-lab--sakura-listener-web.modal.run?token=sakura_MjAyNi0wMi0yM3Nh
```

### Option 2: Manual Entry
1. Visit: https://hao-ai-lab--sakura-listener-web.modal.run
2. Enter token when prompted: `sakura_MjAyNi0wMi0yM3Nh`

---

## Token Notes

- **Daily Rotation**: Token changes daily based on date
- **Formula**: `sakura_` + base64(YYYY-MM-DD + "sakura42").substring(0, 16)
- **Storage**: Stored in browser localStorage after first auth
- **Security**: Only you and authorized users have the token

### Generate Tomorrow's Token
```javascript
const date = new Date(Date.now() + 86400000).toISOString().split('T')[0];
const token = 'sakura_' + btoa(date + 'sakura42').substring(0, 16);
console.log(token);
```

---

## Testing Checklist

- [ ] Visit URL with token parameter
- [ ] Grant microphone permissions
- [ ] Click "Start Listening"
- [ ] Say "hey sakura" or "小樱"
- [ ] Speak a test command
- [ ] Check activity log for captured text

---

## Configuration

Once authenticated, configure in Settings panel:

- **Wake Words**: Customize trigger phrases (default: hey sakura, sakura, 小樱)
- **OpenClaw Endpoint**: Set to your OpenClaw API URL for command forwarding
- **Language**: Choose recognition language (en-US, zh-CN, ja-JP, auto)
- **Continuous Mode**: Enable/disable automatic restart after commands

---

## Deployment Info

- **Platform**: Modal
- **Account**: hao-ai-lab
- **App Name**: sakura-listener
- **Deployment Date**: 2026-02-23
- **View Dashboard**: https://modal.com/apps/hao-ai-lab/main/deployed/sakura-listener

---

## Re-deploy Updates

To deploy changes:
```bash
cd ~/github-projects/sakura-listener
source venv/bin/activate
modal deploy modal_deploy.py
```

URL stays the same, no need to update token.

---

**Enjoy! ✿**
