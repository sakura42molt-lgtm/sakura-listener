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
