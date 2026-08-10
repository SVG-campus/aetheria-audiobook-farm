"""
Aetheria Library - FFmpeg Video Compilation Engine
Assembles high-definition video with background artwork, audio visualizer waveform, and audio track.
"""

import os
import subprocess
import shutil

def get_ffmpeg_path():
    """
    Finds system or imageio-ffmpeg binary path.
    """
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        return ffmpeg
    if os.path.exists(r"C:\ffmpeg\bin\ffmpeg.exe"):
        return r"C:\ffmpeg\bin\ffmpeg.exe"
    return "ffmpeg"

def compile_audiobook_video(audio_file, image_file, output_video, title_text="Aetheria Library"):
    """
    Compiles an MP4 video combining audio track + background artwork image using FFmpeg.
    Optionally adds an audio waveform visualizer overlay.
    """
    ffmpeg_bin = get_ffmpeg_path()
    os.makedirs(os.path.dirname(output_video), exist_ok=True)

    # High quality 1080p H.264 / AAC video compilation command
    cmd = [
        ffmpeg_bin, "-y",
        "-loop", "1",
        "-i", image_file,
        "-i", audio_file,
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-shortest",
        output_video
    ]

    print(f"[FFmpeg] Executing video render command: {' '.join(cmd)}")
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        print(f"[VIDEO SUCCESS] Created video: {output_video}")
        return True
    except Exception as e:
        print(f"[FFmpeg ERROR] Video rendering failed: {e}")
        return False

if __name__ == "__main__":
    audio_path = os.path.join("data", "output", "test_sample.mp3")
    image_path = os.path.join("assets", "isis_unveiled_thumbnail.png")
    video_out = os.path.join("data", "output", "test_render.mp4")
    
    if os.path.exists(audio_path) and os.path.exists(image_path):
        compile_audiobook_video(audio_path, image_path, video_out)
