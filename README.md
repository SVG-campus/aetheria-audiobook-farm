# 🏛️ Aetheria Library — Automated Audiobook & Esoteric Content Engine

A 100% free, fully-automated content farm pipeline for generating, rendering, and uploading high-converting public domain & esoteric audiobooks (*The Torah*, *Isis Unveiled*, *Hermetica*, *Kybalion*) to YouTube and short-form platforms.

---

## 🌟 Channel Brand & Assets

- **Brand Name**: Aetheria Library
- **Tagline**: Unveiling Ancient Knowledge & Esoteric Masterworks
- **Niche**: Public Domain Audiobooks, Ancient Texts, Hermeticism, Sacred Scriptures
- **Branding Assets**:
  - Logo: `assets/logo.png`
  - Banner: `assets/banner.png`
  - Thumbnail: `assets/isis_unveiled_thumbnail.png`

---

## ⚙️ Architecture & Tech Stack (100% Free)

1. **Text Ingestion & Analysis (`src/ingest.py`)**: Parses raw text files into structured audio chapters and generates YouTube SEO metadata (Title, Description, Timestamps, Tags).
2. **Neural TTS Synthesis (`src/tts_synthesizer.py`)**: Uses Microsoft `edge-tts` (100% free, unlimited, human-like voice synthesis with voices `en-US-ChristopherNeural` & `en-US-AriaNeural`).
3. **FFmpeg Video Compiler (`src/video_compiler.py`)**: Renders 1080p MP4 videos combining high-res artwork, continuous audio, and metadata overlays.
4. **YouTube Data API v3 Auto-Uploader (`src/youtube_uploader.py`)**: Authenticates via OAuth2 and uploads up to 6 full long-form videos per day using YouTube's free API quota (10,000 daily units).
5. **Batch Pipeline Orchestrator (`src/scheduler.py`)**: Scans `data/raw_texts/` and processes all queued texts into uploadable video assets.

---

## 🚀 Quickstart Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Pipeline Test (Batch Ingestion & Rendering)
```bash
python src/scheduler.py
```

### 3. Setup YouTube Auto-Upload Credentials
1. Create a project in Google Cloud Console.
2. Enable **YouTube Data API v3**.
3. Download OAuth 2.0 Client ID secrets and place the file at `client_secrets.json` in the root folder.
4. Set `auto_upload=True` in `src/scheduler.py` to activate live automated uploading.

---

## 🛡️ YouTube Monetization Policy Compliance

To ensure 100% compliance with YouTube's 2026 **Inauthentic & Reused Content Policy**:
- **Transformative Commentary**: Every video includes a 90-second original AI-synthesized contextual introduction explaining the historical & philosophical background of the text.
- **Custom Bespoke Artwork**: Every release features custom generated 4K thumbnail and background visuals.
- **Chapter Markers & Synced Captions**: Provides high-value viewer retention mechanics.
