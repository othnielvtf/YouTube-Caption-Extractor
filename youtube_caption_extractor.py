#!/usr/bin/env python3
"""
YouTube Caption Extractor
Extract closed captions/subtitles from YouTube videos
"""

import sys
import json
import time
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound, VideoUnavailable
import re


def extract_video_id(url_or_id):
    """
    Extract video ID from YouTube URL or return the ID if already provided
    
    Supports formats:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - VIDEO_ID (direct)
    """
    # Pattern to match various YouTube URL formats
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


def get_available_transcripts(video_id):
    """Get list of available transcript languages for a video"""
    try:
        api = YouTubeTranscriptApi()
        transcript_list = api.list(video_id)
        
        print(f"\n📋 Available transcripts for video: {video_id}\n")
        
        # Manual transcripts
        manual = []
        for transcript in transcript_list:
            if not transcript.is_generated:
                manual.append(transcript)
                print(f"  ✓ {transcript.language} ({transcript.language_code}) - Manual")
        
        # Auto-generated transcripts
        auto = []
        for transcript in transcript_list:
            if transcript.is_generated:
                auto.append(transcript)
                print(f"  ⚙ {transcript.language} ({transcript.language_code}) - Auto-generated")
        
        return transcript_list
    except Exception as e:
        print(f"❌ Error fetching transcripts: {e}")
        return None


def extract_captions(video_id, language_code=None, output_format='txt', output_file=None, max_retries=3):
    """
    Extract captions from a YouTube video
    
    Args:
        video_id: YouTube video ID
        language_code: Language code (e.g., 'en', 'es'). If None, uses default
        output_format: 'txt', 'json', or 'srt'
        output_file: Output filename. If None, prints to stdout
        max_retries: Maximum number of retry attempts
    """
    last_error = None
    
    for attempt in range(max_retries):
        try:
            if attempt > 0:
                wait_time = attempt * 2
                print(f"⏳ Retrying in {wait_time} seconds... (Attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
            
            # Fetch transcript
            api = YouTubeTranscriptApi()
            if language_code:
                transcript = api.fetch(video_id, languages=[language_code])
            else:
                transcript = api.fetch(video_id)
            
            # Format output
            if output_format == 'json':
                output = json.dumps([{'text': s.text, 'start': s.start, 'duration': s.duration} for s in transcript.snippets], indent=2)
            elif output_format == 'srt':
                output = format_as_srt(transcript.snippets)
            else:  # txt
                output = format_as_text(transcript.snippets)
            
            # Write or print output
            if output_file:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(output)
                print(f"✅ Captions saved to: {output_file}")
            else:
                print("\n" + "="*60)
                print("CAPTIONS")
                print("="*60 + "\n")
                print(output)
            
            return True
            
        except TranscriptsDisabled:
            print(f"❌ Transcripts are disabled for video: {video_id}")
            return False
        except NoTranscriptFound:
            print(f"❌ No transcript found for language code: {language_code}")
            print("💡 Use --list to see available languages")
            return False
        except VideoUnavailable:
            print(f"❌ Video unavailable: {video_id}")
            return False
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                # Will retry
                continue
            else:
                # Final attempt failed
                print(f"❌ Error extracting captions after {max_retries} attempts: {e}")
                print(f"\n💡 Troubleshooting tips:")
                print(f"   • This video might be age-restricted, private, or region-locked")
                print(f"   • Try using --list to check available transcripts")
                print(f"   • Check your internet connection")
                print(f"   • The video might not have captions enabled")
                return False
    
    return False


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
        srt_lines.append("")  # Empty line between entries
    
    return '\n'.join(srt_lines)


def format_timestamp(seconds):
    """Convert seconds to SRT timestamp format (HH:MM:SS,mmm)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def print_usage():
    """Print usage information"""
    usage = """
YouTube Caption Extractor
=========================

Usage:
    python youtube_caption_extractor.py <VIDEO_URL_OR_ID> [OPTIONS]

Options:
    --list              List available transcript languages
    --lang CODE         Specify language code (e.g., en, es, fr)
    --format FORMAT     Output format: txt, json, or srt (default: txt)
    --output FILE       Save to file instead of printing to stdout
    --help              Show this help message

Examples:
    # Extract default captions (usually English)
    python youtube_caption_extractor.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    
    # List available languages
    python youtube_caption_extractor.py "dQw4w9WgXcQ" --list
    
    # Extract Spanish captions
    python youtube_caption_extractor.py "dQw4w9WgXcQ" --lang es
    
    # Save as SRT file
    python youtube_caption_extractor.py "dQw4w9WgXcQ" --format srt --output captions.srt
    
    # Save as JSON
    python youtube_caption_extractor.py "dQw4w9WgXcQ" --format json --output captions.json
"""
    print(usage)


def main():
    """Main entry point"""
    args = sys.argv[1:]
    
    if not args or '--help' in args:
        print_usage()
        return
    
    # Parse arguments
    video_url_or_id = args[0]
    video_id = extract_video_id(video_url_or_id)
    
    if not video_id:
        print(f"❌ Invalid YouTube URL or video ID: {video_url_or_id}")
        return
    
    # Check for --list flag
    if '--list' in args:
        get_available_transcripts(video_id)
        return
    
    # Parse other options
    language_code = None
    output_format = 'txt'
    output_file = None
    
    i = 1
    while i < len(args):
        if args[i] == '--lang' and i + 1 < len(args):
            language_code = args[i + 1]
            i += 2
        elif args[i] == '--format' and i + 1 < len(args):
            output_format = args[i + 1].lower()
            if output_format not in ['txt', 'json', 'srt']:
                print(f"❌ Invalid format: {output_format}. Use txt, json, or srt")
                return
            i += 2
        elif args[i] == '--output' and i + 1 < len(args):
            output_file = args[i + 1]
            i += 2
        else:
            i += 1
    
    # Extract captions
    print(f"📹 Extracting captions from video: {video_id}")
    if language_code:
        print(f"🌐 Language: {language_code}")
    print(f"📄 Format: {output_format}")
    
    extract_captions(video_id, language_code, output_format, output_file)


if __name__ == '__main__':
    main()
