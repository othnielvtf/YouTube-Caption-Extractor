# YouTube Caption Extractor

A web application and CLI tool to extract closed captions/subtitles from YouTube videos.

## 🌐 Web Application

**Live Demo:** Deploy to Railway in minutes!

### Features

- ✅ Beautiful, modern web interface
- 🎯 Paste any YouTube URL and download captions instantly
- 🌐 Check and select from available languages
- 📄 Download in TXT, SRT, or JSON format
- 📱 Fully responsive design
- ☕ Support the developer with crypto donations

### Quick Deploy to Railway

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app)

1. Push this repo to GitHub
2. Go to [railway.app](https://railway.app) and sign in
3. Click "New Project" → "Deploy from GitHub repo"
4. Select this repository
5. Railway auto-detects and deploys!

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions.

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the web app
python app.py

# Access at http://localhost:5000
```

## 💻 Command-Line Tool

For advanced users who prefer the terminal.

### Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Extract default captions (usually English):
```bash
python youtube_caption_extractor.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

Or use just the video ID:
```bash
python youtube_caption_extractor.py "VIDEO_ID"
```

### List Available Languages

Check what transcript languages are available:
```bash
python youtube_caption_extractor.py "VIDEO_ID" --list
```

### Extract Specific Language

Extract captions in a specific language:
```bash
python youtube_caption_extractor.py "VIDEO_ID" --lang es
```

Common language codes:
- `en` - English
- `es` - Spanish
- `fr` - French
- `de` - German
- `ja` - Japanese
- `ko` - Korean
- `zh` - Chinese

### Save to File

Save captions as plain text:
```bash
python youtube_caption_extractor.py "VIDEO_ID" --output captions.txt
```

Save as SRT subtitle file:
```bash
python youtube_caption_extractor.py "VIDEO_ID" --format srt --output captions.srt
```

Save as JSON:
```bash
python youtube_caption_extractor.py "VIDEO_ID" --format json --output captions.json
```

### Complete Example

```bash
# Extract Spanish captions and save as SRT file
python youtube_caption_extractor.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --lang es --format srt --output spanish_captions.srt
```

## Command-Line Options

| Option | Description |
|--------|-------------|
| `--list` | List all available transcript languages for the video |
| `--lang CODE` | Specify language code (e.g., en, es, fr) |
| `--format FORMAT` | Output format: `txt`, `json`, or `srt` (default: txt) |
| `--output FILE` | Save to file instead of printing to console |
| `--help` | Show help message |

## Output Formats

### Plain Text (txt)
All captions joined into one continuous paragraph (newlines replaced with spaces).

### JSON
Structured format with timestamps:
```json
[
  {
    "text": "Caption text",
    "start": 0.0,
    "duration": 2.5
  }
]
```

### SRT (SubRip)
Standard subtitle format compatible with video players:
```
1
00:00:00,000 --> 00:00:02,500
Caption text

2
00:00:02,500 --> 00:00:05,000
Next caption
```

## � Project Structure

```
youtube-caption-extractor/
├── app.py                          # Flask web application
├── youtube_caption_extractor.py    # CLI tool
├── templates/
│   └── index.html                 # Web interface
├── requirements.txt               # Python dependencies
├── Procfile                       # Railway/Heroku deployment
├── railway.json                   # Railway configuration
├── runtime.txt                    # Python version
├── DEPLOYMENT.md                  # Deployment guide
├── README.md                      # This file
└── .gitignore                     # Git ignore rules
```

## �📦 Requirements

- Python 3.10+
- Flask 3.0.0
- flask-cors 4.0.0
- gunicorn 21.2.0
- youtube-transcript-api 1.2.3+

## 📝 Notes

- Not all YouTube videos have captions available
- Some videos only have auto-generated captions
- Age-restricted or private videos may not work
- The tool respects YouTube's terms of service by using the official transcript API

## 🐛 Troubleshooting

**"Transcripts are disabled"**: The video owner has disabled captions.

**"No transcript found"**: The requested language is not available. Use `--list` to see available languages.

**"Video unavailable"**: The video ID is incorrect or the video has been removed.

**Port already in use**: Change the port with `PORT=8080 python app.py`

## ☕ Support

If you find this tool useful, consider supporting the developer:

**Ethereum / Arbitrum:**
```
0x96825c1152C919E185F0397CA7703b8A6B58BC9C
```

## 📄 License

This project is provided as-is for educational purposes.

## 👤 Author

Made by **othnielVTF**
