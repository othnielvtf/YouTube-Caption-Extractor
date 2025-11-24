#!/usr/bin/env python3
"""
YouTube Caption Extractor Web Application
Flask backend for extracting YouTube captions
"""

import os
import json
import tempfile
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound, VideoUnavailable
import re
import time

app = Flask(__name__)
CORS(app)

# Configure upload folder
TEMP_FOLDER = tempfile.gettempdir()


def extract_video_id(url_or_id):
    """Extract video ID from YouTube URL or return the ID if already provided"""
    patterns = [
        r'(?:https?:\/\/)?(?:www\.)?youtube\.com\/watch\?v=([a-zA-Z0-9_-]{11})',
        r'(?:https?:\/\/)?(?:www\.)?youtu\.be\/([a-zA-Z0-9_-]{11})',
        r'^([a-zA-Z0-9_-]{11})$'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url_or_id)
        if match:
            return match.group(1)
    
    return None


def get_available_languages(video_id):
    """Get list of available transcript languages for a video"""
    try:
        api = YouTubeTranscriptApi()
        transcript_list = api.list(video_id)
        
        languages = []
        for transcript in transcript_list:
            languages.append({
                'code': transcript.language_code,
                'name': transcript.language,
                'is_generated': transcript.is_generated
            })
        
        return languages
    except Exception as e:
        raise Exception(f"Error fetching transcripts: {str(e)}")


def extract_captions(video_id, language_code=None, output_format='txt', max_retries=3):
    """Extract captions from a YouTube video"""
    last_error = None
    
    for attempt in range(max_retries):
        try:
            if attempt > 0:
                time.sleep(attempt * 2)
            
            # Fetch transcript
            api = YouTubeTranscriptApi()
            if language_code:
                transcript = api.fetch(video_id, languages=[language_code])
            else:
                transcript = api.fetch(video_id)
            
            # Format output
            if output_format == 'json':
                return json.dumps([{'text': s.text, 'start': s.start, 'duration': s.duration} for s in transcript.snippets], indent=2)
            elif output_format == 'srt':
                return format_as_srt(transcript.snippets)
            else:  # txt
                return format_as_text(transcript.snippets)
            
        except TranscriptsDisabled:
            raise Exception("Transcripts are disabled for this video")
        except NoTranscriptFound:
            raise Exception(f"No transcript found for language code: {language_code}")
        except VideoUnavailable:
            raise Exception("Video unavailable")
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                continue
            else:
                raise Exception(f"Error extracting captions: {str(e)}")
    
    raise Exception("Failed to extract captions")


def format_as_text(snippets):
    """Format transcript as plain text - all text in one paragraph"""
    texts = []
    for snippet in snippets:
        text = snippet.text.strip()
        if text:
            texts.append(text)
    return ' '.join(texts)


def format_as_srt(snippets):
    """Format transcript as SRT subtitle format"""
    srt_lines = []
    for i, snippet in enumerate(snippets, 1):
        start_time = format_timestamp(snippet.start)
        end_time = format_timestamp(snippet.start + snippet.duration)
        text = snippet.text.strip()
        
        srt_lines.append(f"{i}")
        srt_lines.append(f"{start_time} --> {end_time}")
        srt_lines.append(text)
        srt_lines.append("")
    
    return '\n'.join(srt_lines)


def format_timestamp(seconds):
    """Convert seconds to SRT timestamp format (HH:MM:SS,mmm)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')


@app.route('/api/languages', methods=['POST'])
def get_languages():
    """Get available languages for a video"""
    try:
        data = request.json
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        video_id = extract_video_id(url)
        if not video_id:
            return jsonify({'error': 'Invalid YouTube URL or video ID'}), 400
        
        languages = get_available_languages(video_id)
        return jsonify({
            'video_id': video_id,
            'languages': languages
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/extract', methods=['POST'])
def extract():
    """Extract captions and return as downloadable file"""
    try:
        data = request.json
        url = data.get('url')
        language = data.get('language', 'en')
        format_type = data.get('format', 'txt')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        video_id = extract_video_id(url)
        if not video_id:
            return jsonify({'error': 'Invalid YouTube URL or video ID'}), 400
        
        # Extract captions
        content = extract_captions(video_id, language, format_type)
        
        # Create temporary file
        file_extension = format_type
        filename = f"captions_{video_id}.{file_extension}"
        filepath = os.path.join(TEMP_FOLDER, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='text/plain' if format_type != 'json' else 'application/json'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
