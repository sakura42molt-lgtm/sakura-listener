# Sakura Listener

Web-based voice-activated assistant interface with continuous listening and wake word detection.

## Features

- **Continuous Voice Listening**: Uses Web Speech API for real-time speech recognition
- **Wake Word Detection**: Responds to customizable wake words (default: "hey sakura", "sakura", "小樱")
- **Command Processing**: Records and processes commands after wake word detection
- **OpenClaw Integration**: Sends commands to configurable endpoint
- **Multi-language Support**: English, Chinese, Japanese, and auto-detect
- **Privacy-Focused**: All processing happens in the browser, no external dependencies
- **Clean UI**: Minimal, distraction-free interface with real-time status indicators

## Quick Start

### Local Development

1. Clone or download this repository
2. Open `index.html` in a modern browser (Chrome, Edge, or Safari recommended)
3. Grant microphone permissions when prompted
4. Configure wake words and endpoint in Settings
5. Click "Start Listening"

### Browser Requirements

- Chrome/Edge: Full support
- Safari: Partial support (Web Speech API limitations)
- Firefox: Limited support (no Web Speech API as of 2024)

**Recommended**: Chrome or Edge for best experience

## Configuration

### Wake Words

Set your preferred wake words in the Settings panel. Multiple wake words can be defined (comma-separated):

```
hey sakura, sakura, 小樱, hey assistant
```

### OpenClaw Endpoint

To integrate with OpenClaw, configure the endpoint URL:

```
http://localhost:8080/api/message
```

If no endpoint is configured, commands will be logged to the activity log only.

### Language

Select the recognition language:
- `en-US` - English (US)
- `zh-CN` - Chinese (Simplified)
- `ja-JP` - Japanese
- `auto` - Auto-detect (experimental)

### Continuous Mode

When enabled, the listener automatically restarts after processing each command. Disable for single-use scenarios.

## How It Works

1. **Idle State**: App waits for user to click "Start Listening"
2. **Listening**: Continuously monitors audio input for wake word
3. **Wake Word Detected**: Visual indicator changes, app starts recording command
4. **Command Recording**: Captures speech until 2 seconds of silence
5. **Processing**: Sends command to configured endpoint (or logs it)
6. **Resume**: Returns to listening state (if continuous mode is enabled)

## API Integration

### Request Format

When a command is detected, Sakura Listener sends a POST request:

```json
{
  "command": "turn on the lights",
  "timestamp": "2026-02-23T21:49:00.000Z",
  "source": "sakura-listener"
}
```

### Response

The endpoint should return:
- `200 OK` for successful processing
- Any other status code will be logged as an error

## Deployment

### Modal (Recommended)

1. Create a Modal account at [modal.com](https://modal.com)
2. Install Modal CLI: `pip install modal`
3. Create `modal_app.py`:

```python
import modal

app = modal.App("sakura-listener")

@app.function(
    image=modal.Image.debian_slim(),
    volumes={"/assets": modal.Volume.from_local_dir(".", remote_path="/assets")}
)
@modal.asgi_app()
def web():
    from starlette.applications import Starlette
    from starlette.routing import Mount
    from starlette.staticfiles import StaticFiles
    
    return Starlette(routes=[
        Mount("/", app=StaticFiles(directory="/assets", html=True))
    ])
```

4. Deploy: `modal deploy modal_app.py`

### GitHub Pages

1. Push this repository to GitHub
2. Go to Settings → Pages
3. Select source: main branch, / (root)
4. Save and visit the provided URL

### Static Hosting (Netlify, Vercel, etc.)

Simply drag and drop the entire folder to any static hosting service.

## Privacy & Security

- **Local Processing**: All speech recognition happens in the browser
- **No External Dependencies**: No third-party analytics or tracking
- **Configurable Endpoint**: You control where commands are sent
- **No Data Storage**: Commands are not stored locally (except in activity log)

## Limitations

- **Browser Support**: Requires Web Speech API (Chrome/Edge recommended)
- **Network Required**: Speech recognition API requires internet connection (browser limitation)
- **Accuracy**: Dependent on browser's speech recognition quality
- **Wake Word Detection**: Simple substring matching (not ML-based)

## Development

### File Structure

```
sakura-listener/
├── index.html      # Main UI
├── app.js          # Core logic
├── style.css       # Styling
└── README.md       # Documentation
```

### Extending

To add custom features:

1. **Custom Processing**: Modify `processCommand()` in `app.js`
2. **Additional Wake Words**: Update settings UI and storage
3. **New Languages**: Add options in language dropdown
4. **Enhanced UI**: Customize `style.css`

## Troubleshooting

### "Unsupported Browser" Error
- Use Chrome, Edge, or Safari
- Update browser to latest version

### Microphone Not Working
- Grant microphone permissions in browser settings
- Check system microphone is working
- Try HTTPS (some browsers require secure context)

### Wake Word Not Detected
- Speak clearly and at normal volume
- Check wake word spelling in settings
- Try adding variations to wake word list

### Commands Not Sent
- Verify endpoint URL is correct
- Check network connectivity
- Review activity log for error messages

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Test thoroughly in multiple browsers
4. Submit pull request with clear description

## License

MIT License - feel free to use and modify for any purpose.

## Acknowledgments

- Built for [OpenClaw](https://openclaw.ai)
- Inspired by voice assistant interfaces
- Uses Web Speech API (browser-provided)

---

**Status**: MVP v1.0  
**Last Updated**: 2026-02-23  
**Author**: Sakura (OpenClaw Assistant)
