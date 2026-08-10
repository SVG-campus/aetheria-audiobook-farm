"""
Aetheria Library - Master Pipeline Scheduler & Batch Processor
Orchestrates text parsing, neural audio synthesis, video compilation, and upload scheduling.
"""

import os
import sys
import glob
import json
import asyncio

# Ensure Windows stdout handles UTF-8 encoding properly
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from ingest import parse_text_file, generate_youtube_metadata
from tts_synthesizer import synthesize_speech
from video_compiler import compile_audiobook_video
from youtube_uploader import get_authenticated_service, upload_video

def run_pipeline_for_file(text_filepath, default_thumbnail="assets/isis_unveiled_thumbnail.png", auto_upload=False):
    """
    Runs the complete production pipeline for a single raw text document.
    """
    print(f"\n==========================================")
    print(f" [PROCESSING] {text_filepath}")
    print(f"==========================================")

    # 1. Ingest & SEO Metadata Generation
    parsed = parse_text_file(text_filepath)
    metadata = generate_youtube_metadata(parsed)
    print(f"[1/4] Parsed Text & Generated SEO Metadata")
    print(f"      Title: {metadata['title']}")

    # 2. Edge-TTS Audio Synthesis
    output_dir = os.path.join("data", "output")
    os.makedirs(output_dir, exist_ok=True)
    
    file_slug = os.path.splitext(os.path.basename(text_filepath))[0]
    audio_path = os.path.join(output_dir, f"{file_slug}.mp3")
    video_path = os.path.join(output_dir, f"{file_slug}.mp4")

    # Combine intro + body text for continuous narration
    full_speech_text = f"{parsed['intro']}\n\n{parsed['body']}"
    
    print(f"[2/4] Synthesizing Neural Audio using Edge-TTS...")
    asyncio.run(synthesize_speech(full_speech_text, audio_path, voice="en-US-ChristopherNeural"))

    # 3. FFmpeg Video Rendering
    print(f"[3/4] Compiling 1080p Video via FFmpeg...")
    if not os.path.exists(default_thumbnail):
        default_thumbnail = os.path.join("assets", "logo.png")

    render_success = compile_audiobook_video(audio_path, default_thumbnail, video_path, title_text=parsed["title"])

    # 4. YouTube Upload / Queueing
    print(f"[4/4] Queueing YouTube Upload...")
    if auto_upload:
        youtube_service = get_authenticated_service()
        upload_result = upload_video(youtube_service, video_path, metadata, default_thumbnail)
    else:
        print(f"[QUEUE READY] Rendered video prepared for upload at: {video_path}")
        upload_result = {"status": "queued_local", "path": video_path}

    return upload_result

def process_all_raw_texts():
    """
    Scans data/raw_texts/ directory and processes all pending text files.
    """
    raw_files = glob.glob(os.path.join("data", "raw_texts", "*.txt"))
    print(f"[BATCH] Found {len(raw_files)} text files to process.")
    
    results = []
    for raw_file in raw_files:
        res = run_pipeline_for_file(raw_file, auto_upload=False)
        results.append(res)
        
    print(f"\n[BATCH COMPLETE] Processed {len(results)} videos successfully!")

if __name__ == "__main__":
    process_all_raw_texts()
