import os
import sys
import re
import pickle
from datetime import datetime, timedelta
import google.oauth2.credentials
import google_auth_oauthlib.flow
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

# Fix Windows console encoding issues for emojis and non-ASCII characters
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        pass

# The CLIENT_SECRETS_FILE is the name of the JSON file you downloaded
CLIENT_SECRETS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "yt_secrets.json")
TOKEN_PICKLE = os.path.join(os.path.dirname(__file__), "token.pickle")

# Scopes for Upload, Playlist Management, and Analytics
SCOPES = [
    'https://www.googleapis.com/auth/youtube',
    'https://www.googleapis.com/auth/yt-analytics.readonly'
]
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'

def get_authenticated_service():
    credentials = _get_credentials()
    return build(API_SERVICE_NAME, API_VERSION, credentials=credentials)

def get_analytics_service():
    credentials = _get_credentials()
    return build('youtubeAnalytics', 'v2', credentials=credentials)

def _get_credentials():
    credentials = None
    if os.path.exists(TOKEN_PICKLE):
        with open(TOKEN_PICKLE, 'rb') as token:
            credentials = pickle.load(token)

    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            from google.auth.transport.requests import Request
            credentials.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
            credentials = flow.run_local_server(port=0)
        with open(TOKEN_PICKLE, 'wb') as token:
            pickle.dump(credentials, token)

    return credentials

def upload_video(youtube, file_path, title, description, tags, privacy_status='private', publish_at=None):
    body = {
        'snippet': {
            'title': title,
            'description': description,
            'tags': tags,
            'categoryId': '27' # Education
        },
        'status': {
            'privacyStatus': privacy_status,
            'selfDeclaredMadeForKids': False
        }
    }

    # If scheduling, we MUST set publishAt and ensure privacy is private
    if publish_at:
        body['status']['publishAt'] = publish_at
        body['status']['privacyStatus'] = 'private'
        print(f"      [YouTube] Scheduled for: {publish_at}")

    # Call the API's videos.insert method to create and upload the video.
    insert_request = youtube.videos().insert(
        part=','.join(body.keys()),
        body=body,
        media_body=MediaFileUpload(file_path, chunksize=-1, resumable=True)
    )

    print(f"--- 🚀 Starting Upload: {title} ---")
    response = None
    while response is None:
        status, response = insert_request.next_chunk()
        if status:
            print(f"  Uploaded {int(status.progress() * 100)}%")

    print(f"--- ✅ SUCCESS! Video ID: {response['id']} ---")
    print(f"URL: https://www.youtube.com/watch?v={response['id']}")
    return response['id']

def add_video_to_playlist(youtube, video_id, playlist_id):
    """Adds a video to a specific playlist."""
    if not playlist_id:
        return
        
    print(f"--- 📂 Adding Video to Playlist: {playlist_id} ---")
    try:
        request = youtube.playlistItems().insert(
            part="snippet",
            body={
                "snippet": {
                    "playlistId": playlist_id,
                    "resourceId": {
                        "kind": "youtube#video",
                        "videoId": video_id
                    }
                }
            }
        )
        response = request.execute()
        print(f"--- ✅ Added to Playlist! Item ID: {response['id']} ---")
        return response['id']
    except Exception as e:
        print(f"--- ⚠️ Warning: Failed to add to playlist: {e} ---")
        return None

def get_next_schedule_date(history_file_path):
    """
    Parses history to find the next available slot for YouTube scheduling (6:30 PM IST).
    If a hiatus occurred (last scheduled date is deep in the past), it starts from 'today'.
    Ensures a one-day gap between videos (alternate days).
    """
    now = datetime.now()
    
    # YouTube scheduling slot for 'today' (6:30 PM IST)
    # If it's already past 6:30 PM today, the earliest possible slot is tomorrow.
    today_slot = now.replace(hour=18, minute=30, second=0, microsecond=0)
    
    if now > today_slot:
        start_date = now.date() + timedelta(days=1)
    else:
        start_date = now.date()
        
    last_date = None
    if os.path.exists(history_file_path):
        with open(history_file_path, "r", encoding="utf-8") as f:
            content = f.read()
            # Find all dates in format YYYY-MM-DD
            dates = re.findall(r"(\d{4}-\d{2}-\d{2})", content)
            if dates:
                # Convert to date objects and find the latest one (usually the Pub date)
                date_objs = [datetime.strptime(d, "%Y-%m-%d").date() for d in dates]
                last_date = max(date_objs)
                
    if not last_date:
        # If no history, just use the earliest valid date (today or tomorrow)
        return start_date.strftime("%Y-%m-%d")
        
    # Now scheduling every day. 
    # If last was Day 1, next is Day 2.
    next_slot = last_date + timedelta(days=1)
    
    # "pick the larger no. with current date"
    # If there was a hiatus (next_slot is in the past), we use start_date (today/tomorrow).
    target_date = max(start_date, next_slot)
    
    return target_date.strftime("%Y-%m-%d")

if __name__ == "__main__":
    # Test block
    # youtube = get_authenticated_service()
    # upload_video(youtube, "path/to/video.mp4", "Test Title", "Test Desc", ["test"])
    print("YT Publisher ready.")
