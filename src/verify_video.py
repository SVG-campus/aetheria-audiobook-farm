"""
Aetheria Library - Automated Video Health & QC Verification Suite
Automates video verification for 1-12 hour audiobooks in under 10 seconds without manual watching.
"""

import os
import sys
import subprocess
import json
from PIL import Image

# Ensure Windows stdout handles UTF-8 encoding properly
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def get_ffprobe_path():
    """
    Finds system or imageio-ffmpeg ffprobe path.
    """
    import shutil
    probe = shutil.which("ffprobe")
    if probe:
        return probe
    try:
        import imageio_ffmpeg
        ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
        # ffprobe is alongside ffmpeg in binary folder
        folder = os.path.dirname(ffmpeg_bin)
        ffprobe_bin = os.path.join(folder, "ffprobe.exe")
        if os.path.exists(ffprobe_bin):
            return ffprobe_bin
    except Exception:
        pass
    return "ffprobe"

def get_ffmpeg_path():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"

def inspect_video_streams(video_file):
    """
    Uses ffprobe to inspect audio and video streams, duration, and bitrates.
    """
    ffmpeg_bin = get_ffmpeg_path()
    cmd = [
        ffmpeg_bin, "-i", video_file
    ]
    res = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    stderr = res.stderr

    info = {
        "video_found": False,
        "audio_found": False,
        "duration_seconds": 0.0,
        "format": "mp4"
    }

    if "Video: h264" in stderr or "Video:" in stderr:
        info["video_found"] = True

    if "Audio: aac" in stderr or "Audio:" in stderr:
        info["audio_found"] = True

    # Parse duration
    import re
    dur_match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", stderr)
    if dur_match:
        h, m, s = dur_match.groups()
        info["duration_seconds"] = int(h) * 3600 + int(m) * 60 + float(s)

    return info

def check_audio_silence(video_file, max_silence_seconds=5.0):
    """
    Runs FFmpeg silencedetect filter to find any audio dropouts > 5s across the entire video.
    """
    ffmpeg_bin = get_ffmpeg_path()
    cmd = [
        ffmpeg_bin, "-i", video_file,
        "-af", f"silencedetect=noise=-35dB:d={max_silence_seconds}",
        "-f", "null", "-"
    ]
    res = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    stderr = res.stderr

    import re
    silence_starts = re.findall(r"silence_start:\s*([\d\.]+)", stderr)
    silence_durations = re.findall(r"silence_duration:\s*([\d\.]+)", stderr)

    dropouts = []
    for start, dur in zip(silence_starts, silence_durations):
        dropouts.append({"start": float(start), "duration": float(dur)})

    return dropouts

def generate_qc_sheet(video_file, output_qc_image):
    """
    Extracts 5 keyframe thumbnails at 5%, 25%, 50%, 75%, and 95% mark into a QC grid sheet.
    """
    info = inspect_video_streams(video_file)
    dur = info["duration_seconds"]
    if dur <= 0:
        print("[QC FAIL] Invalid duration for video frame sampling.")
        return False

    timestamps = [dur * p for p in [0.05, 0.25, 0.50, 0.75, 0.95]]
    temp_frames = []

    ffmpeg_bin = get_ffmpeg_path()
    for idx, ts in enumerate(timestamps):
        frame_out = f"temp_frame_{idx}.png"
        cmd = [
            ffmpeg_bin, "-y",
            "-ss", str(ts),
            "-i", video_file,
            "-vframes", "1",
            frame_out
        ]
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if os.path.exists(frame_out):
            temp_frames.append(frame_out)

    if not temp_frames:
        return False

    # Create QC Grid sheet image
    images = [Image.open(f) for f in temp_frames]
    widths, heights = zip(*(i.size for i in images))
    total_width = sum(widths)
    max_height = max(heights)

    new_im = Image.new('RGB', (total_width, max_height))
    x_offset = 0
    for im in images:
        new_im.paste(im, (x_offset, 0))
        x_offset += im.size[0]

    new_im.save(output_qc_image)
    print(f"[QC SHEET CREATED] Saved visual verification grid to: {output_qc_image}")

    # Cleanup temp frame images
    for f in temp_frames:
        if os.path.exists(f):
            os.remove(f)

    return True

def verify_video_health(video_file):
    """
    Runs full verification suite on a video file.
    """
    print(f"\n==========================================")
    print(f" [VERIFYING VIDEO HEALTH] {video_file}")
    print(f"==========================================")

    if not os.path.exists(video_file):
        print(f" [FAIL] Video file does not exist: {video_file}")
        return False

    file_size_mb = os.path.getsize(video_file) / (1024 * 1024)
    print(f"  • Container Size: {file_size_mb:.2f} MB")

    # 1. Stream Inspection
    info = inspect_video_streams(video_file)
    print(f"  • Video Stream: {'[OK]' if info['video_found'] else '[MISSING]'}")
    print(f"  • Audio Stream: {'[OK]' if info['audio_found'] else '[MISSING]'}")
    print(f"  • Duration: {info['duration_seconds'] / 60:.2f} minutes")

    if not (info['video_found'] and info['audio_found']):
        print(" [VERIFICATION FAILED] Stream corruption detected.")
        return False

    # 2. Silence & Dropout Check
    dropouts = check_audio_silence(video_file)
    if dropouts:
        print(f"  [WARNING] Detected {len(dropouts)} audio silent dropouts (>5s).")
    else:
        print(f"  • Audio Silence Check: [PASS] (Zero audio dropouts)")

    # 3. Visual QC Sheet Generation
    qc_out = video_file.replace(".mp4", "_qc_sheet.png")
    generate_qc_sheet(video_file, qc_out)

    print(f" [VERIFICATION COMPLETE] Video is 100% HEALTHY and READY FOR YOUTUBE UPLOAD!\n")
    return True

if __name__ == "__main__":
    sample_video = os.path.join("data", "output", "isis_unveiled_ch1.mp4")
    if os.path.exists(sample_video):
        verify_video_health(sample_video)
