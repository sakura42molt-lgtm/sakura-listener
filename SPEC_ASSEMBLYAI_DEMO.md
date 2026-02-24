# AssemblyAI Demo - Technical Specification

**Goal:** Build a working demo of real-time audio transcription using AssemblyAI

**Timeline:** Today (2-3 hours)

**Architecture:**
```
Browser (录音) → WebSocket → Backend (Node.js/Python) → AssemblyAI → Real-time transcript
                                  ↓
                          Display in UI
```

---

## Requirements

### 1. Frontend (Browser)
**File:** `demo/frontend.html`

**Features:**
- [ ] Request microphone permission
- [ ] Record audio at 16kHz (AssemblyAI requirement)
- [ ] Stream audio via WebSocket to backend
- [ ] Display real-time transcription
- [ ] Show connection status
- [ ] Simple, clean UI (single HTML file)

**Technical details:**
```javascript
// Use Web Audio API
const audioContext = new AudioContext({sampleRate: 16000});
const stream = await navigator.mediaDevices.getUserMedia({audio: true});

// WebSocket connection
const ws = new WebSocket('ws://localhost:8080/audio-stream');

// Send audio chunks
processor.onaudioprocess = (e) => {
    const audioData = e.inputBuffer.getChannelData(0);
    // Convert Float32Array to Int16Array
    const pcm16 = convertFloat32ToInt16(audioData);
    ws.send(pcm16.buffer);
};

// Receive transcripts
ws.onmessage = (event) => {
    const {text, is_final} = JSON.parse(event.data);
    updateTranscript(text, is_final);
};
```

---

### 2. Backend (Python + FastAPI)
**File:** `demo/backend.py`

**Features:**
- [ ] WebSocket server (receive audio from browser)
- [ ] Connect to AssemblyAI streaming API
- [ ] Forward audio chunks to AssemblyAI
- [ ] Receive transcripts from AssemblyAI
- [ ] Send transcripts back to frontend
- [ ] Error handling & reconnection logic

**Dependencies:**
```bash
pip install fastapi uvicorn websockets assemblyai
```

**Code structure:**
```python
from fastapi import FastAPI, WebSocket
import assemblyai as aai

app = FastAPI()

# AssemblyAI config (API key placeholder)
aai.settings.api_key = "YOUR_API_KEY_HERE"

@app.websocket("/audio-stream")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    # Create AssemblyAI transcriber
    transcriber = aai.RealtimeTranscriber(
        sample_rate=16000,
        on_data=lambda transcript: handle_transcript(transcript, websocket)
    )
    
    transcriber.connect()
    
    try:
        while True:
            # Receive audio from browser
            audio_data = await websocket.receive_bytes()
            
            # Send to AssemblyAI
            transcriber.stream(audio_data)
    
    except WebSocketDisconnect:
        transcriber.close()

async def handle_transcript(transcript, websocket):
    """Send transcript back to frontend"""
    if transcript.text:
        await websocket.send_json({
            "text": transcript.text,
            "is_final": transcript.message_type == "FinalTranscript"
        })
```

---

### 3. Configuration
**File:** `demo/.env.example`

```bash
ASSEMBLYAI_API_KEY=your_api_key_here
PORT=8080
```

---

### 4. Documentation
**File:** `demo/README.md`

**Content:**
- Quick start guide
- How to get AssemblyAI API key
- How to run locally
- Troubleshooting

---

## Deliverables

1. **`demo/frontend.html`** - Single file HTML app
2. **`demo/backend.py`** - Python WebSocket server
3. **`demo/requirements.txt`** - Python dependencies
4. **`demo/.env.example`** - Config template
5. **`demo/README.md`** - Documentation

---

## Success Criteria

- [ ] Browser can record audio and stream to backend
- [ ] Backend successfully connects to AssemblyAI
- [ ] Real-time transcription displayed in browser
- [ ] Latency < 1 second
- [ ] Works in Chrome/Edge (Web Audio API support)
- [ ] Clean error messages if API key missing

---

## Testing Checklist

- [ ] Test with English speech
- [ ] Test with Chinese speech
- [ ] Test with mixed language
- [ ] Test reconnection after network drop
- [ ] Test with multiple concurrent users

---

## Non-goals (out of scope for this demo)

- ❌ Authentication (we'll add later)
- ❌ Persistent storage (just display, don't save)
- ❌ LLM intent analysis (Phase 2)
- ❌ Sub-agent spawning (Phase 2)
- ❌ Production deployment (local only)

---

## Technical Constraints

- **Sample rate:** 16kHz (AssemblyAI requirement)
- **Audio format:** PCM16 (signed 16-bit integers)
- **WebSocket:** Binary frames for audio, JSON for text
- **Browser support:** Chrome/Edge only (Safari has Web Audio API limitations)

---

## Code Quality Standards

- ✅ Clear comments explaining key sections
- ✅ Error handling for all API calls
- ✅ Graceful degradation (show error messages, don't crash)
- ✅ Clean code (no dead code, no console.logs in production)
- ✅ README with clear setup instructions

---

## Estimated Time Breakdown

- Frontend (HTML/JS): 1 hour
- Backend (Python/FastAPI): 1 hour
- Testing & debugging: 1 hour
- Documentation: 30 minutes

**Total:** ~3.5 hours

---

## Notes for Coding Agent

- AssemblyAI API key will be provided separately (placeholder for now)
- Focus on simplicity - this is a demo, not production
- Use console.log liberally for debugging
- Test locally first before committing
- If stuck, ask for help rather than guessing

---

## Next Steps (After Demo Works)

1. Add LLM intent analysis
2. Integrate with OpenClaw sub-agent spawning
3. Add conversation context window
4. Deploy to Modal
5. Add authentication

---

**Priority:** P0 (Critical path for Sakura Listener v2)  
**Owner:** Coding Agent (monitored by Sakura)  
**Reviewer:** Sakura + Mike
