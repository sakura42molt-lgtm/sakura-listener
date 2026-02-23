# Sakura Listener - AssemblyAI Demo 🎤

Real-time audio transcription using AssemblyAI's streaming API.

## Features

- ✅ Real-time audio streaming from browser
- ✅ WebSocket communication
- ✅ AssemblyAI transcription with interim and final results
- ✅ Clean, simple UI
- ✅ 16kHz PCM16 audio processing

## Prerequisites

- Python 3.8+
- Modern browser (Chrome/Edge recommended)
- AssemblyAI API key (free tier: 5 hours/month)

## Quick Start

### 1. Get AssemblyAI API Key

1. Sign up at [https://www.assemblyai.com/](https://www.assemblyai.com/)
2. Get your API key from the dashboard
3. Free tier includes 5 hours/month of transcription

### 2. Set Up Backend

```bash
# Navigate to demo directory
cd demo

# Install Python dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your AssemblyAI API key
```

### 3. Run Backend

```bash
python backend.py
```

You should see:
```
🎤 Sakura Listener Demo - AssemblyAI Backend
✓ AssemblyAI API key configured
Starting server on http://localhost:8080
```

### 4. Open Frontend

Simply open `frontend.html` in your browser (Chrome/Edge):

```bash
# macOS
open frontend.html

# Linux
xdg-open frontend.html

# Windows
start frontend.html
```

Or drag `frontend.html` into your browser.

### 5. Test

1. Click "Start Recording"
2. Grant microphone permission
3. Speak!
4. Watch real-time transcription appear

## Architecture

```
Browser (frontend.html)
    ↓ WebSocket
Backend (backend.py)
    ↓ WebSocket
AssemblyAI API
    ↓
Real-time Transcript
```

### Audio Processing

- **Sample Rate:** 16kHz (required by AssemblyAI)
- **Format:** PCM16 (16-bit signed integers)
- **Channels:** 1 (mono)
- **Chunk Size:** 4096 samples

### Communication Protocol

**Browser → Backend (Audio):**
```
Binary WebSocket frames containing PCM16 audio data
```

**Backend → Browser (Transcripts):**
```json
{
  "type": "transcript",
  "text": "Hello world",
  "is_final": true,
  "confidence": 0.95
}
```

**Backend → Browser (Errors):**
```json
{
  "type": "error",
  "message": "Error description"
}
```

## Troubleshooting

### "WebSocket connection error"

- Make sure backend is running (`python backend.py`)
- Check backend is listening on port 8080
- Look for errors in backend terminal

### "AssemblyAI API key not configured"

- Make sure `.env` file exists in demo/ directory
- Check `ASSEMBLYAI_API_KEY` is set correctly
- Restart backend after changing `.env`

### "Microphone not working"

- Grant microphone permission in browser
- Check system microphone settings
- Try in Chrome/Edge (Safari has Web Audio API limitations)

### No transcription appearing

- Check browser console for errors (F12)
- Verify audio is being sent (check backend logs)
- Ensure speaking clearly and at normal volume

### "Connection timeout"

- Check firewall settings
- Ensure localhost (127.0.0.1) is not blocked
- Try restarting backend

## API Key & Costs

### Free Tier (AssemblyAI)
- 5 hours/month free
- No credit card required
- Perfect for testing

### Paid Tier
- $0.00085/minute ($0.051/hour)
- ~$1.53/month for 1 hour/day
- Significantly cheaper than alternatives

### Comparison
- **AssemblyAI:** $1.53/month (1hr/day)
- **Deepgram:** $4.50/month (1hr/day)
- **Google STT:** $10.80/month (1hr/day)
- **Typeless Pro:** $144/year ($12/month)

## Browser Compatibility

| Browser | Support | Notes |
|---------|---------|-------|
| Chrome  | ✅ Full | Recommended |
| Edge    | ✅ Full | Recommended |
| Firefox | ⚠️ Limited | WebSocket works, but Web Audio API issues |
| Safari  | ⚠️ Limited | Web Audio API limitations |

## File Structure

```
demo/
├── frontend.html       # Browser UI (self-contained)
├── backend.py          # Python FastAPI server
├── requirements.txt    # Python dependencies
├── .env.example        # Environment template
├── .env               # Your config (create from .env.example)
└── README.md          # This file
```

## Development

### Backend Endpoints

- **GET /** - Health check
- **WebSocket /audio-stream** - Audio streaming endpoint

### Testing Without Frontend

```bash
# Check if backend is running
curl http://localhost:8080

# Expected response:
# {"status":"ok","service":"Sakura Listener Demo","assemblyai_configured":true}
```

## Next Steps

This demo is Phase 1 of Sakura Listener v2. Next phases:

- **Phase 2:** Add LLM intent analysis (detect tasks in transcript)
- **Phase 3:** Integrate OpenClaw sub-agent spawning
- **Phase 4:** Add conversation context window
- **Phase 5:** Deploy to Modal for production use

See [ROADMAP.md](../ROADMAP.md) for full details.

## License

MIT

## Credits

- Built for [OpenClaw](https://openclaw.ai)
- Powered by [AssemblyAI](https://www.assemblyai.com/)
- Created by Sakura ✿

---

**Questions?** Check [../ROADMAP.md](../ROADMAP.md) or open an issue.
