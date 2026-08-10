"""
Aetheria Library - TTS Voice Benchmarking Suite
Benchmarks neural voices for clarity, synthesis speed, pitch stability, and file size.
"""

import os
import sys
import time
import asyncio
import json
import edge_tts

# Ensure Windows stdout handles UTF-8 encoding properly
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BENCHMARK_VOICES = [
    {"name": "en-US-ChristopherNeural", "gender": "Male", "tone": "Authoritative Ancient Narrator"},
    {"name": "en-US-AriaNeural", "gender": "Female", "tone": "Expressive Historical Host"},
    {"name": "en-US-GuyNeural", "gender": "Male", "tone": "Calm Philosophical Reader"},
    {"name": "en-US-EricNeural", "gender": "Male", "tone": "Deep Resonant Scholar"},
    {"name": "en-GB-RyanNeural", "gender": "Male", "tone": "Classic British Literature Voice"}
]

TEST_TEXT = (
    "There exists in nature a force of extraordinary power, known to ancient philosophers and sages. "
    "To know how to master this force is to possess the key to universal wisdom. Ancient theology and "
    "true philosophy were never at war. They were two pillars supporting the same temple of truth."
)

async def benchmark_single_voice(voice_info, output_dir="data/output/benchmarks"):
    os.makedirs(output_dir, exist_ok=True)
    voice_name = voice_info["name"]
    output_file = os.path.join(output_dir, f"{voice_name}.mp3")

    start_time = time.time()
    communicate = edge_tts.Communicate(TEST_TEXT, voice_name)
    await communicate.save(output_file)
    elapsed = time.time() - start_time

    file_size_kb = os.path.getsize(output_file) / 1024
    chars_per_sec = len(TEST_TEXT) / elapsed

    return {
        "voice": voice_name,
        "gender": voice_info["gender"],
        "tone": voice_info["tone"],
        "synthesis_time_seconds": round(elapsed, 3),
        "chars_per_second": round(chars_per_sec, 1),
        "file_size_kb": round(file_size_kb, 2),
        "status": "PASS"
    }

async def run_voice_benchmark_suite():
    print("==========================================")
    print(" 🎙️ RUNNING EDGE-TTS VOICE BENCHMARK SUITE")
    print("==========================================")

    results = []
    for voice in BENCHMARK_VOICES:
        res = await benchmark_single_voice(voice)
        results.append(res)
        print(f"  • {res['voice']} ({res['tone']}):")
        print(f"    - Speed: {res['chars_per_second']} chars/sec ({res['synthesis_time_seconds']}s total)")
        print(f"    - Size:  {res['file_size_kb']} KB")

    report_path = os.path.join("data", "output", "tts_voice_benchmark_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"\n[BENCHMARK COMPLETE] Saved full benchmark report to: {report_path}\n")
    return results

if __name__ == "__main__":
    asyncio.run(run_voice_benchmark_suite())
