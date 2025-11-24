# Deployment Guide for Railway

## Quick Deploy to Railway

1. **Create a Railway Account**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

2. **Deploy Your App**
   
   ### Option A: Deploy from GitHub (Recommended)
   - Push this project to a GitHub repository
   - In Railway dashboard, click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Railway will automatically detect the configuration and deploy

   ### Option B: Deploy with Railway CLI
   ```bash
   # Install Railway CLI
   npm install -g @railway/cli
   
   # Login
   railway login
   
   # Initialize and deploy
   railway init
   railway up
   ```

3. **Configure Environment (Optional)**
   - Railway automatically sets the `PORT` environment variable
   - No additional configuration needed for basic setup

4. **Access Your App**
   - Railway will provide a public URL (e.g., `your-app.railway.app`)
   - Click on the URL to access your YouTube Caption Extractor

## Project Structure

```
.
├── app.py                 # Flask backend
├── templates/
│   └── index.html        # Frontend UI
├── requirements.txt      # Python dependencies
├── Procfile             # Railway/Heroku process file
├── railway.json         # Railway configuration
├── runtime.txt          # Python version
└── youtube_caption_extractor.py  # CLI version (optional)
```

## Features

- ✅ Extract captions from YouTube videos
- ✅ Support for multiple languages
- ✅ Three output formats: TXT, SRT, JSON
- ✅ Beautiful, responsive UI
- ✅ Direct download functionality
- ✅ Language detection

## API Endpoints

### `GET /`
Serves the main web interface

### `POST /api/languages`
Get available transcript languages for a video
```json
{
  "url": "https://www.youtube.com/watch?v=VIDEO_ID"
}
```

### `POST /api/extract`
Extract and download captions
```json
{
  "url": "https://www.youtube.com/watch?v=VIDEO_ID",
  "language": "en",
  "format": "txt"
}
```

### `GET /health`
Health check endpoint

## Local Development

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the app:**
   ```bash
   python app.py
   ```

3. **Access locally:**
   Open `http://localhost:5000` in your browser

## Troubleshooting

### Port Issues
Railway automatically assigns a port via the `PORT` environment variable. The app is configured to use this.

### Build Failures
- Ensure `requirements.txt` is in the root directory
- Check that Python version in `runtime.txt` is supported
- Verify all dependencies are correctly specified

### Video Access Issues
- Some videos may have disabled captions
- Age-restricted videos may not work
- Private videos cannot be accessed

## Support

For issues or questions:
- Check Railway logs in the dashboard
- Review the error messages in the web interface
- Ensure the YouTube video has available captions

## License

This project is provided as-is for educational purposes.
