"""
Sakura Listener - AssemblyAI Real-time Transcription Backend
"""

import asyncio
import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import assemblyai as aai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure AssemblyAI
aai.settings.api_key = os.getenv("ASSEMBLYAI_API_KEY", "YOUR_API_KEY_HERE")

app = FastAPI(title="Sakura Listener Demo")

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TranscriptionSession:
    """Manages a single transcription session"""
    
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.transcriber = None
        self.is_active = True
    
    async def start(self):
        """Start the AssemblyAI transcriber"""
        try:
            # Create transcriber with callback
            self.transcriber = aai.RealtimeTranscriber(
                sample_rate=16000,
                on_data=self.on_transcript,
                on_error=self.on_error,
                on_open=self.on_open,
                on_close=self.on_close
            )
            
            # Connect to AssemblyAI
            self.transcriber.connect()
            
            print(f"✓ Session started for {self.websocket.client}")
            
        except Exception as e:
            print(f"✗ Failed to start transcriber: {e}")
            await self.send_error(str(e))
    
    async def process_audio(self, audio_data: bytes):
        """Send audio chunk to AssemblyAI"""
        if self.transcriber and self.is_active:
            try:
                self.transcriber.stream(audio_data)
            except Exception as e:
                print(f"✗ Error streaming audio: {e}")
                await self.send_error(f"Stream error: {e}")
    
    def on_open(self, session_opened: aai.RealtimeSessionOpened):
        """Callback when AssemblyAI session opens"""
        print(f"✓ AssemblyAI session opened: {session_opened.session_id}")
    
    def on_transcript(self, transcript: aai.RealtimeTranscript):
        """Callback for transcription results"""
        if not transcript.text:
            return
        
        # Send to frontend
        asyncio.create_task(self.send_transcript(transcript))
    
    def on_error(self, error: aai.RealtimeError):
        """Callback for errors"""
        print(f"✗ AssemblyAI error: {error}")
        asyncio.create_task(self.send_error(str(error)))
    
    def on_close(self):
        """Callback when AssemblyAI session closes"""
        print("✓ AssemblyAI session closed")
    
    async def send_transcript(self, transcript: aai.RealtimeTranscript):
        """Send transcript to frontend"""
        try:
            await self.websocket.send_json({
                "type": "transcript",
                "text": transcript.text,
                "is_final": transcript.message_type == aai.RealtimeTranscriptType.FinalTranscript,
                "confidence": transcript.confidence if hasattr(transcript, 'confidence') else None
            })
        except Exception as e:
            print(f"✗ Error sending transcript: {e}")
    
    async def send_error(self, message: str):
        """Send error message to frontend"""
        try:
            await self.websocket.send_json({
                "type": "error",
                "message": message
            })
        except Exception as e:
            print(f"✗ Error sending error message: {e}")
    
    async def close(self):
        """Clean up session"""
        self.is_active = False
        if self.transcriber:
            try:
                self.transcriber.close()
            except Exception as e:
                print(f"✗ Error closing transcriber: {e}")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "Sakura Listener Demo",
        "assemblyai_configured": bool(aai.settings.api_key and aai.settings.api_key != "YOUR_API_KEY_HERE")
    }


@app.websocket("/audio-stream")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for audio streaming"""
    
    # Accept connection
    await websocket.accept()
    print(f"✓ New client connected: {websocket.client}")
    
    # Check API key
    if not aai.settings.api_key or aai.settings.api_key == "YOUR_API_KEY_HERE":
        await websocket.send_json({
            "type": "error",
            "message": "AssemblyAI API key not configured. Please set ASSEMBLYAI_API_KEY in .env"
        })
        await websocket.close()
        return
    
    # Create session
    session = TranscriptionSession(websocket)
    await session.start()
    
    try:
        # Receive and process audio chunks
        while session.is_active:
            # Receive binary audio data
            audio_data = await websocket.receive_bytes()
            
            # Send to AssemblyAI
            await session.process_audio(audio_data)
    
    except WebSocketDisconnect:
        print(f"✓ Client disconnected: {websocket.client}")
    
    except Exception as e:
        print(f"✗ Error in websocket: {e}")
    
    finally:
        # Clean up
        await session.close()


if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*50)
    print("🎤 Sakura Listener Demo - AssemblyAI Backend")
    print("="*50 + "\n")
    
    # Check API key
    if not aai.settings.api_key or aai.settings.api_key == "YOUR_API_KEY_HERE":
        print("⚠️  WARNING: AssemblyAI API key not configured!")
        print("   Please create a .env file with:")
        print("   ASSEMBLYAI_API_KEY=your_api_key_here\n")
    else:
        print("✓ AssemblyAI API key configured\n")
    
    print("Starting server on http://localhost:8080")
    print("Open frontend.html in your browser to test\n")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8080,
        log_level="info"
    )
