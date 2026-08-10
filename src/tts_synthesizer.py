"""
Aetheria Library - Edge-TTS Synthesis Engine
Synthesizes speech using free Microsoft Edge Neural TTS API (100% free, high quality).
"""

import asyncio
import os
import edge_tts

async def synthesize_speech(text, output_file, voice="en-US-ChristopherNeural", rate="+0%", pitch="+0Hz"):
    """
    Synthesizes audio using edge-tts async API.
    """
    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    await communicate.save(output_file)
    print(f"[TTS SUCCESS] Saved audio to {output_file}")

def generate_audiobook_tracks(parsed_data, output_dir="data/output"):
    """
    Synthesizes both intro (Aria voice) and main narration (Christopher voice).
    """
    os.makedirs(output_dir, exist_ok=True)
    
    intro_file = os.path.join(output_dir, "intro.mp3")
    body_file = os.path.join(output_dir, "narration.mp3")
    
    # 1. Synthesize Intro Context (Expressive Female Voice)
    if parsed_data.get("intro"):
        asyncio.run(synthesize_speech(parsed_data["intro"], intro_file, voice="en-US-AriaNeural"))
        
    # 2. Synthesize Main Narration (Deep Authoritative Male Voice)
    if parsed_data.get("body"):
        asyncio.run(synthesize_speech(parsed_data["body"], body_file, voice="en-US-ChristopherNeural"))
        
    return intro_file, body_file

if __name__ == "__main__":
    test_text = "Welcome to Aetheria Library. Unveiling ancient wisdom through timeless audiobooks."
    test_out = os.path.join("data", "output", "test_sample.mp3")
    os.makedirs(os.path.dirname(test_out), exist_ok=True)
    asyncio.run(synthesize_speech(test_text, test_out))
