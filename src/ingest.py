"""
Aetheria Library - Ingest & Parsing Module
Parses raw text files into structured audio & video chapters, generating YouTube metadata.
"""

import os
import re
import json

def parse_text_file(filepath):
    """
    Parses structured text file into intro, main body, title, author, and series.
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    metadata = {
        "title": "Untitled Masterwork",
        "author": "Public Domain",
        "series": "Aetheria Library",
        "intro": "",
        "body": ""
    }

    # Extract metadata tags
    title_match = re.search(r'\[TITLE\]\s*(.*)', content)
    if title_match:
        metadata["title"] = title_match.group(1).strip()

    author_match = re.search(r'\[AUTHOR\]\s*(.*)', content)
    if author_match:
        metadata["author"] = author_match.group(1).strip()

    series_match = re.search(r'\[SERIES\]\s*(.*)', content)
    if series_match:
        metadata["series"] = series_match.group(1).strip()

    intro_match = re.search(r'\[INTRO\]\s*(.*?)(?=\[CHAPTER|\Z)', content, re.DOTALL)
    if intro_match:
        metadata["intro"] = intro_match.group(1).strip()

    body_match = re.search(r'\[CHAPTER_\d+\]\s*(.*)', content, re.DOTALL)
    if body_match:
        metadata["body"] = body_match.group(1).strip()

    return metadata

def generate_youtube_metadata(parsed_data):
    """
    Generates YouTube title, description, and tags optimized for viral search & monetization.
    """
    title = f"{parsed_data['title']} | Full Audiobook & Esoteric Analysis | Aetheria Library"
    
    description = f"""✨ {parsed_data['title']} by {parsed_data['author']}
📖 Series: {parsed_data['series']}
🎙️ Narrated by Aetheria Neural Voice

---

📌 ABOUT THIS RELEASE & HISTORICAL CONTEXT:
{parsed_data['intro']}

---

⏱️ CHAPTER TIMESTAMPS:
00:00 - Unveiling & Historical Context Analysis
01:30 - {parsed_data['title']} (Full Narration)

---

🔔 Subscribe to Aetheria Library for timeless ancient audiobooks, Hermetic scrolls, and sacred texts published in high-definition audio.

#Audiobook #Esoteric #AncientTexts #PublicDomain #AetheriaLibrary #{parsed_data['author'].replace(' ', '')}
"""

    tags = [
        parsed_data['title'],
        parsed_data['author'],
        "audiobook",
        "full audiobook",
        "public domain audiobook",
        "esoteric knowledge",
        "ancient texts",
        "Aetheria Library",
        "mysticism",
        "philosophy audiobook"
    ]

    return {
        "title": title[:100],
        "description": description,
        "tags": tags
    }

if __name__ == "__main__":
    sample_path = os.path.join("data", "raw_texts", "isis_unveiled_ch1.txt")
    if os.path.exists(sample_path):
        parsed = parse_text_file(sample_path)
        meta = generate_youtube_metadata(parsed)
        print("[SUCCESS] Parsed metadata:")
        print("Title:", meta["title"])
        print("Tags:", meta["tags"])
