"""
Aetheria Library - YouTube API v3 Auto-Uploader Module
Handles OAuth2 authentication, automated video upload, thumbnail attachment, and quota tracking.
"""

import os
import json
import time

try:
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.oauth2.credentials import Credentials
    YOUTUBE_API_AVAILABLE = True
except ImportError:
    YOUTUBE_API_AVAILABLE = False

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def get_authenticated_service(client_secrets_file="client_secrets.json", token_file="token.json"):
    """
    Authenticates against YouTube Data API v3 using OAuth2 credentials.
    """
    if not YOUTUBE_API_AVAILABLE:
        print("[WARNING] google-api-python-client not installed. Please run: pip install -r requirements.txt")
        return None

    creds = None
    if os.path.exists(token_file):
        creds = Credentials.from_authorized_user_file(token_file, SCOPES)
        
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            from google.auth.transport.requests import Request
            creds.refresh(Request())
        else:
            if not os.path.exists(client_secrets_file):
                print(f"[AUTH REQUIRED] Please place your GCP OAuth client secrets JSON file at '{client_secrets_file}'")
                return None
            flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file, SCOPES)
            creds = flow.run_local_server(port=0)
            
        with open(token_file, "w") as token:
            token.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)

def upload_video(youtube, video_file, metadata, thumbnail_file=None):
    """
    Uploads video file to YouTube with title, description, tags, category, and thumbnail.
    """
    if not youtube:
        print("[MOCK UPLOAD] YouTube service not initialized. Dry run mode active.")
        print(f"Would upload: {video_file}")
        print(f"Title: {metadata['title']}")
        return {"id": "MOCK_VIDEO_ID_12345", "status": "simulated"}

    body = {
        "snippet": {
            "title": metadata["title"],
            "description": metadata["description"],
            "tags": metadata["tags"],
            "categoryId": "27"  # Education category
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False
        }
    }

    media = MediaFileUpload(video_file, chunksize=-1, resumable=True)
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"[UPLOAD PROGRESS] {int(status.progress() * 100)}%")

    print(f"[UPLOAD SUCCESS] Video ID: {response['id']}")

    if thumbnail_file and os.path.exists(thumbnail_file):
        youtube.thumbnails().set(
            videoId=response["id"],
            media_body=MediaFileUpload(thumbnail_file)
        ).execute()
        print(f"[THUMBNAIL SUCCESS] Attached thumbnail: {thumbnail_file}")

    return response

if __name__ == "__main__":
    print("[INIT] Starting YouTube OAuth authentication flow...")
    service = get_authenticated_service()
    if service:
        print("[SUCCESS] YouTube Data API v3 authenticated! Permanent 'token.json' created.")
    else:
        print("[FAIL] Could not authenticate. Please check client_secrets.json.")
