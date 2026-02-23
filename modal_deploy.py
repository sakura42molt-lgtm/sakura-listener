"""
Modal deployment configuration for Sakura Listener
Deploy with: modal deploy modal_deploy.py
"""

import modal

app = modal.App("sakura-listener")

# Embed static files as strings
HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sakura Listener</title>
    <style>
        /* Sakura Listener - Clean, minimal styling */

:root {
    --color-bg: #fafafa;
    --color-surface: #ffffff;
    --color-border: #e5e7eb;
    --color-text: #1f2937;
    --color-text-secondary: #6b7280;
    --color-primary: #ec4899;
    --color-success: #10b981;
    --color-warning: #f59e0b;
    --color-error: #ef4444;
    --color-info: #3b82f6;
    
    --radius: 1rem;
    --shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
    --shadow-lg: 0 4px 12px rgba(0, 0, 0, 0.1);
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
    background: var(--color-bg);
    color: var(--color-text);
    line-height: 1.6;
    padding: 2rem 1rem;
}

.container {
    max-width: 700px;
    margin: 0 auto;
}

header {
    text-align: center;
    margin-bottom: 3rem;
}

h1 {
    font-size: 2.5rem;
    font-weight: 700;
    margin-bottom: 0.5rem;
    color: var(--color-text);
}

.subtitle {
    color: var(--color-text-secondary);
    font-size: 1rem;
}

h3 {
    font-size: 1.25rem;
    font-weight: 600;
    margin-bottom: 1rem;
    color: var(--color-text);
}

/* Cards */
.status-card,
.settings-card,
.log-card {
    background: var(--color-surface);
    border-radius: var(--radius);
    padding: 2rem;
    margin-bottom: 1.5rem;
    box-shadow: var(--shadow);
    border: 1px solid var(--color-border);
}

/* Status Indicator */
.status-indicator {
    width: 120px;
    height: 120px;
    margin: 0 auto 1.5rem;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    transition: all 0.3s ease;
}

.status-indicator.idle {
    background: var(--color-border);
}

.status-indicator.listening {
    background: var(--color-info);
}

.status-indicator.active {
    background: var(--color-primary);
    animation: pulse 2s infinite;
}

.status-indicator.processing {
    background: var(--color-warning);
}

.status-indicator.error {
    background: var(--color-error);
}

@keyframes pulse {
    0%, 100% {
        transform: scale(1);
        opacity: 1;
    }
    50% {
        transform: scale(1.05);
        opacity: 0.9;
    }
}

.status-text {
    text-align: center;
    font-size: 1.125rem;
    font-weight: 600;
    color: var(--color-text);
    margin-bottom: 0.5rem;
}

.transcription {
    text-align: center;
    font-size: 0.95rem;
    color: var(--color-text-secondary);
    font-style: italic;
    min-height: 1.5rem;
}

/* Controls */
.controls {
    display: flex;
    gap: 1rem;
    margin-bottom: 1.5rem;
}

.btn {
    flex: 1;
    padding: 0.875rem 1.5rem;
    border: none;
    border-radius: 0.5rem;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
    font-family: inherit;
}

.btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

.btn-primary {
    background: var(--color-primary);
    color: white;
}

.btn-primary:hover:not(:disabled) {
    background: #db2777;
    transform: translateY(-1px);
}

.btn-secondary {
    background: var(--color-text);
    color: white;
}

.btn-secondary:hover:not(:disabled) {
    background: #111827;
    transform: translateY(-1px);
}

.btn-tertiary {
    background: var(--color-border);
    color: var(--color-text);
}

.btn-tertiary:hover:not(:disabled) {
    background: #d1d5db;
}

/* Settings */
.setting-group {
    margin-bottom: 1.25rem;
}

.setting-group:last-of-type {
    margin-bottom: 1.5rem;
}

label {
    display: block;
    font-weight: 600;
    margin-bottom: 0.5rem;
    color: var(--color-text);
    font-size: 0.9rem;
}

input[type="text"],
select {
    width: 100%;
    padding: 0.75rem;
    border: 1px solid var(--color-border);
    border-radius: 0.5rem;
    font-size: 0.95rem;
    font-family: inherit;
    transition: border-color 0.2s ease;
}

input[type="text"]:focus,
select:focus {
    outline: none;
    border-color: var(--color-primary);
}

input[type="checkbox"] {
    margin-right: 0.5rem;
}

.help-text {
    font-size: 0.85rem;
    color: var(--color-text-secondary);
    margin-top: 0.5rem;
}

/* Log */
.log-container {
    max-height: 300px;
    overflow-y: auto;
    margin-bottom: 1rem;
    padding: 1rem;
    background: var(--color-bg);
    border-radius: 0.5rem;
    font-family: 'Monaco', 'Menlo', monospace;
    font-size: 0.85rem;
}

.log-entry {
    padding: 0.5rem;
    margin-bottom: 0.5rem;
    border-left: 3px solid var(--color-border);
    background: var(--color-surface);
    border-radius: 0.25rem;
}

.log-info {
    border-left-color: var(--color-info);
}

.log-success {
    border-left-color: var(--color-success);
}

.log-warning {
    border-left-color: var(--color-warning);
}

.log-error {
    border-left-color: var(--color-error);
}

.log-time {
    color: var(--color-text-secondary);
    margin-right: 0.5rem;
}

.log-message {
    color: var(--color-text);
}

/* Footer */
footer {
    text-align: center;
    margin-top: 3rem;
    padding-top: 2rem;
    border-top: 1px solid var(--color-border);
    color: var(--color-text-secondary);
    font-size: 0.9rem;
}

/* Authentication */
.auth-container {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    padding: 2rem;
}

.auth-card {
    background: var(--color-surface);
    border-radius: var(--radius);
    padding: 3rem;
    max-width: 400px;
    width: 100%;
    box-shadow: var(--shadow-lg);
    border: 1px solid var(--color-border);
    text-align: center;
}

.auth-subtitle {
    color: var(--color-text-secondary);
    font-size: 1rem;
    margin-bottom: 2rem;
}

.auth-form {
    display: flex;
    flex-direction: column;
    gap: 1rem;
}

.auth-input {
    width: 100%;
    padding: 0.875rem;
    border: 1px solid var(--color-border);
    border-radius: 0.5rem;
    font-size: 1rem;
    font-family: inherit;
    transition: border-color 0.2s ease;
}

.auth-input:focus {
    outline: none;
    border-color: var(--color-primary);
}

.auth-help {
    font-size: 0.85rem;
    color: var(--color-text-secondary);
    margin-top: 0.5rem;
}

/* Responsive */
@media (max-width: 640px) {
    body {
        padding: 1rem;
    }
    
    h1 {
        font-size: 2rem;
    }
    
    .status-card,
    .settings-card,
    .log-card {
        padding: 1.5rem;
    }
    
    .controls {
        flex-direction: column;
    }
    
    .auth-card {
        padding: 2rem;
    }
}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Sakura Listener</h1>
            <p class="subtitle">Voice-activated assistant interface</p>
        </header>

        <main>
            <div class="status-card">
                <div class="status-indicator" id="statusIndicator">
                    <div class="pulse"></div>
                </div>
                <p class="status-text" id="statusText">Initializing...</p>
                <p class="transcription" id="transcription"></p>
            </div>

            <div class="controls">
                <button id="startBtn" class="btn btn-primary">Start Listening</button>
                <button id="stopBtn" class="btn btn-secondary" disabled>Stop</button>
            </div>

            <div class="settings-card">
                <h3>Settings</h3>
                <div class="setting-group">
                    <label for="wakeWords">Wake Words (comma-separated)</label>
                    <input 
                        type="text" 
                        id="wakeWords" 
                        placeholder="hey sakura, 小樱"
                        value="hey sakura, sakura, 小樱"
                    >
                </div>
                <div class="setting-group">
                    <label for="endpoint">OpenClaw Endpoint</label>
                    <input 
                        type="text" 
                        id="endpoint" 
                        placeholder="http://localhost:8080/api/message"
                        value=""
                    >
                    <p class="help-text">Leave empty to log to console only</p>
                </div>
                <div class="setting-group">
                    <label for="language">Recognition Language</label>
                    <select id="language">
                        <option value="en-US">English (US)</option>
                        <option value="zh-CN">中文（简体）</option>
                        <option value="ja-JP">日本語</option>
                        <option value="auto">Auto-detect</option>
                    </select>
                </div>
                <div class="setting-group">
                    <label>
                        <input type="checkbox" id="continuousMode" checked>
                        Continuous listening mode
                    </label>
                </div>
                <button id="saveSettings" class="btn btn-secondary">Save Settings</button>
            </div>

            <div class="log-card">
                <h3>Activity Log</h3>
                <div id="logContainer" class="log-container"></div>
                <button id="clearLog" class="btn btn-tertiary">Clear Log</button>
            </div>
        </main>

        <footer>
            <p>Built for OpenClaw • Privacy-focused • Local processing</p>
        </footer>
    </div>

    <script>
// Sakura Listener - Voice-activated assistant interface
// Built for OpenClaw integration

class SakuraListener {
    constructor() {
        this.recognition = null;
        this.isListening = false;
        this.isWakeWordDetected = false;
        this.commandBuffer = '';
        this.silenceTimer = null;
        this.settings = this.loadSettings();
        this.isAuthenticated = false;
        
        this.init();
    }

    init() {
        // Check authentication first
        this.checkAuthentication();
        
        // Check for Web Speech API support
        if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
            this.log('Web Speech API not supported in this browser', 'error');
            this.setStatus('Unsupported Browser', 'error');
            return;
        }

        // Initialize speech recognition
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        this.recognition = new SpeechRecognition();
        
        // Configure recognition
        this.recognition.continuous = true;
        this.recognition.interimResults = true;
        this.recognition.lang = this.settings.language === 'auto' ? 'en-US' : this.settings.language;
        this.recognition.maxAlternatives = 1;

        // Set up event handlers
        this.recognition.onstart = () => this.onStart();
        this.recognition.onresult = (event) => this.onResult(event);
        this.recognition.onerror = (event) => this.onError(event);
        this.recognition.onend = () => this.onEnd();

        // Bind UI elements
        this.bindUI();
        
        this.setStatus('Ready', 'idle');
        this.log('Sakura Listener initialized', 'info');
    }

    bindUI() {
        document.getElementById('startBtn').addEventListener('click', () => this.start());
        document.getElementById('stopBtn').addEventListener('click', () => this.stop());
        document.getElementById('saveSettings').addEventListener('click', () => this.saveSettings());
        document.getElementById('clearLog').addEventListener('click', () => this.clearLog());
    }

    start() {
        if (!this.recognition) return;
        
        try {
            this.recognition.start();
            document.getElementById('startBtn').disabled = true;
            document.getElementById('stopBtn').disabled = false;
        } catch (error) {
            this.log(`Failed to start: ${error.message}`, 'error');
        }
    }

    stop() {
        if (!this.recognition) return;
        
        this.recognition.stop();
        this.isListening = false;
        this.isWakeWordDetected = false;
        document.getElementById('startBtn').disabled = false;
        document.getElementById('stopBtn').disabled = true;
    }

    onStart() {
        this.isListening = true;
        this.setStatus('Listening for wake word...', 'listening');
        this.log('Started listening', 'info');
    }

    onResult(event) {
        const results = event.results;
        const lastResult = results[results.length - 1];
        const transcript = lastResult[0].transcript.toLowerCase().trim();
        const isFinal = lastResult.isFinal;

        // Update transcription display
        document.getElementById('transcription').textContent = transcript;

        // Check for wake word
        if (!this.isWakeWordDetected) {
            if (this.containsWakeWord(transcript)) {
                this.isWakeWordDetected = true;
                this.commandBuffer = '';
                this.setStatus('Wake word detected! Listening for command...', 'active');
                this.log(`Wake word detected: "${transcript}"`, 'success');
                
                // Clear the transcription after wake word
                setTimeout(() => {
                    document.getElementById('transcription').textContent = '';
                }, 500);
            }
        } else {
            // Collecting command after wake word
            if (isFinal) {
                this.commandBuffer += transcript + ' ';
                this.resetSilenceTimer();
            }
        }
    }

    containsWakeWord(transcript) {
        const wakeWords = this.settings.wakeWords.map(w => w.toLowerCase().trim());
        return wakeWords.some(word => transcript.includes(word));
    }

    resetSilenceTimer() {
        clearTimeout(this.silenceTimer);
        this.silenceTimer = setTimeout(() => {
            this.processCommand();
        }, 2000); // 2 seconds of silence
    }

    async processCommand() {
        const command = this.commandBuffer.trim();
        
        if (!command) {
            this.log('No command received, resuming wake word detection', 'warning');
            this.isWakeWordDetected = false;
            this.setStatus('Listening for wake word...', 'listening');
            return;
        }

        this.setStatus('Processing command...', 'processing');
        this.log(`Command received: "${command}"`, 'info');

        // Send to endpoint if configured
        if (this.settings.endpoint) {
            try {
                const response = await fetch(this.settings.endpoint, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        command: command,
                        timestamp: new Date().toISOString(),
                        source: 'sakura-listener'
                    })
                });

                if (response.ok) {
                    this.log(`Command sent to endpoint successfully`, 'success');
                } else {
                    this.log(`Endpoint returned error: ${response.status}`, 'error');
                }
            } catch (error) {
                this.log(`Failed to send command: ${error.message}`, 'error');
            }
        } else {
            this.log('No endpoint configured - command logged only', 'warning');
        }

        // Reset state
        this.commandBuffer = '';
        this.isWakeWordDetected = false;
        
        if (this.settings.continuousMode) {
            this.setStatus('Listening for wake word...', 'listening');
        } else {
            this.stop();
            this.setStatus('Ready', 'idle');
        }
    }

    onError(event) {
        console.error('Speech recognition error:', event.error);
        this.log(`Recognition error: ${event.error}`, 'error');
        
        if (event.error === 'no-speech') {
            // Restart if continuous mode is enabled
            if (this.settings.continuousMode && this.isListening) {
                setTimeout(() => this.start(), 100);
            }
        }
    }

    onEnd() {
        this.isListening = false;
        
        // Auto-restart if continuous mode is enabled
        if (this.settings.continuousMode && document.getElementById('stopBtn').disabled === false) {
            setTimeout(() => this.start(), 100);
        } else {
            this.setStatus('Stopped', 'idle');
            this.log('Listening stopped', 'info');
        }
    }

    setStatus(text, state) {
        const statusText = document.getElementById('statusText');
        const statusIndicator = document.getElementById('statusIndicator');
        
        statusText.textContent = text;
        statusIndicator.className = 'status-indicator ' + state;
    }

    log(message, level = 'info') {
        const logContainer = document.getElementById('logContainer');
        const entry = document.createElement('div');
        entry.className = `log-entry log-${level}`;
        
        const timestamp = new Date().toLocaleTimeString();
        entry.innerHTML = `<span class="log-time">[${timestamp}]</span> <span class="log-message">${message}</span>`;
        
        logContainer.insertBefore(entry, logContainer.firstChild);
        
        // Keep only last 50 entries
        while (logContainer.children.length > 50) {
            logContainer.removeChild(logContainer.lastChild);
        }
    }

    clearLog() {
        document.getElementById('logContainer').innerHTML = '';
        this.log('Log cleared', 'info');
    }

    loadSettings() {
        const defaults = {
            wakeWords: ['hey sakura', 'sakura', '小樱'],
            endpoint: '',
            language: 'en-US',
            continuousMode: true
        };

        const saved = localStorage.getItem('sakuraListenerSettings');
        if (saved) {
            try {
                return { ...defaults, ...JSON.parse(saved) };
            } catch (error) {
                console.error('Failed to load settings:', error);
                return defaults;
            }
        }
        return defaults;
    }

    saveSettings() {
        const wakeWordsInput = document.getElementById('wakeWords').value;
        const endpoint = document.getElementById('endpoint').value;
        const language = document.getElementById('language').value;
        const continuousMode = document.getElementById('continuousMode').checked;

        this.settings = {
            wakeWords: wakeWordsInput.split(',').map(w => w.trim()).filter(w => w),
            endpoint: endpoint,
            language: language,
            continuousMode: continuousMode
        };

        localStorage.setItem('sakuraListenerSettings', JSON.stringify(this.settings));
        
        // Update recognition language
        if (this.recognition) {
            this.recognition.lang = language === 'auto' ? 'en-US' : language;
        }

        this.log('Settings saved', 'success');
    }

    checkAuthentication() {
        const storedToken = localStorage.getItem('sakuraAuthToken');
        const urlParams = new URLSearchParams(window.location.search);
        const urlToken = urlParams.get('token');
        
        // Expected token (you'll need to set this)
        const VALID_TOKEN = 'sakura_' + this.generateToken();
        
        if (storedToken === VALID_TOKEN) {
            this.isAuthenticated = true;
            this.showApp();
        } else if (urlToken === VALID_TOKEN) {
            localStorage.setItem('sakuraAuthToken', urlToken);
            this.isAuthenticated = true;
            window.history.replaceState({}, document.title, window.location.pathname);
            this.showApp();
        } else {
            this.showAuthPrompt();
        }
    }

    generateToken() {
        // Generate a consistent token based on date
        const date = new Date().toISOString().split('T')[0];
        return btoa(date + 'sakura42').substring(0, 16);
    }

    showAuthPrompt() {
        document.body.innerHTML = `
            <div class="auth-container">
                <div class="auth-card">
                    <h1>🌸 Sakura Listener</h1>
                    <p class="auth-subtitle">Authentication Required</p>
                    <div class="auth-form">
                        <input 
                            type="password" 
                            id="authTokenInput" 
                            placeholder="Enter access token"
                            class="auth-input"
                        >
                        <button id="authSubmit" class="btn btn-primary">Authenticate</button>
                        <p class="auth-help">Contact the administrator for access token</p>
                    </div>
                </div>
            </div>
        `;
        
        document.getElementById('authSubmit').addEventListener('click', () => this.verifyToken());
        document.getElementById('authTokenInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.verifyToken();
        });
    }

    verifyToken() {
        const inputToken = document.getElementById('authTokenInput').value;
        const VALID_TOKEN = 'sakura_' + this.generateToken();
        
        if (inputToken === VALID_TOKEN) {
            localStorage.setItem('sakuraAuthToken', inputToken);
            this.isAuthenticated = true;
            location.reload();
        } else {
            alert('Invalid token. Please try again.');
        }
    }

    showApp() {
        // App is already rendered, just log
        this.log('Authentication successful', 'success');
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    const listener = new SakuraListener();
    
    // Load saved settings into UI
    document.getElementById('wakeWords').value = listener.settings.wakeWords.join(', ');
    document.getElementById('endpoint').value = listener.settings.endpoint;
    document.getElementById('language').value = listener.settings.language;
    document.getElementById('continuousMode').checked = listener.settings.continuousMode;
});
    </script>
</body>
</html>
"""

@app.function(
    image=modal.Image.debian_slim(python_version="3.12").pip_install("starlette"),
)
@modal.asgi_app()
def web():
    from starlette.applications import Starlette
    from starlette.responses import HTMLResponse
    from starlette.routing import Route
    
    async def homepage(request):
        return HTMLResponse(HTML_CONTENT)
    
    return Starlette(routes=[
        Route("/", homepage),
    ])
