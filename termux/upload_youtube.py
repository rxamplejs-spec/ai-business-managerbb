#!/usr/bin/env python3
"""Upload an approved FutureDecoded Short through the YouTube Data API.

Secrets live only in ~/.config/futuredecoded/youtube.env (never in Git).
The upload is private by default. Public publishing requires explicit typed confirmation.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

CFG = Path.home() / ".config" / "futuredecoded" / "youtube.env"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
CHANNEL = "https://youtube.com/@futuredecoded-q7u"


def load_env(path):
    values = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def ask_yes_no(prompt):
    while True:
        value = input(prompt + " [y/n]: ").strip().lower()
        if value in ("y", "yes"):
            return True
        if value in ("n", "no"):
            return False
        print("Please answer y or n.")


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python upload_youtube.py production.json video.mp4")
    brief_path, video_path = map(Path, sys.argv[1:])
    if not brief_path.is_file() or not video_path.is_file():
        raise SystemExit("Production JSON or MP4 file not found.")

    cfg = load_env(CFG)
    required = ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN")
    missing = [key for key in required if not cfg.get(key)]
    if missing:
        raise SystemExit(
            "YouTube upload is not configured. Add these keys to " + str(CFG) +
            ": " + ", ".join(missing) +
            ". Never paste these values into chat or commit them to GitHub."
        )

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-show_entries", "format=duration",
         "-of", "json", str(video_path)],
        capture_output=True, text=True
    )
    if probe.returncode:
        raise SystemExit("Could not inspect video with ffprobe.")
    media_info = json.loads(probe.stdout)
    stream = (media_info.get("streams") or [{}])[0]
    width, height = int(stream.get("width", 0)), int(stream.get("height", 0))
    duration = float((media_info.get("format") or {}).get("duration", 0))
    if not width or not height or width > height:
        raise SystemExit("The video must be vertical or square to qualify as a Short.")
    if duration <= 0 or duration > 180:
        raise SystemExit("The video must be no longer than 3 minutes to qualify as a Short.")

    payload = json.loads(brief_path.read_text(encoding="utf-8"))
    production = payload.get("production", payload)
    title = re.sub(r"\s+", " ", str(production.get("title") or production.get("selected_idea") or "FutureDecoded Short")).strip()[:100]
    description = str(production.get("description") or "").strip()[:4900]
    hashtags = production.get("hashtags") or []
    if hashtags:
        tags_line = " ".join("#" + str(tag).lstrip("#").replace(" ", "") for tag in hashtags[:5])
        if tags_line and tags_line not in description:
            description = (description + "\n\n" + tags_line).strip()
    description = (description + "\n\n" + CHANNEL).strip()[:5000]

    print("\nFUTUREDECODED SHORT — FINAL REVIEW")
    print("Channel:", CHANNEL)
    print("Video:", video_path)
    print(f"Format: {width}x{height}, {duration:.1f}s")
    print("Title:", title)
    print("Description:", description)
    made_for_kids = ask_yes_no("Is this video made for kids? This is your declaration to YouTube")
    print("\nType UPLOAD PRIVATE to upload privately, or PUBLISH PUBLIC to publish publicly now.")
    decision = input("> ").strip()
    if decision not in ("UPLOAD PRIVATE", "PUBLISH PUBLIC"):
        raise SystemExit("Cancelled. Nothing was uploaded.")
    privacy = "public" if decision == "PUBLISH PUBLIC" else "private"
    if privacy == "public":
        print("PUBLIC PUBLISHING SELECTED. The video will become visible after YouTube processes it.")
        if input("Type the exact channel name FutureDecoded to confirm public publishing: ").strip() != "FutureDecoded":
            raise SystemExit("Cancelled. Nothing was uploaded.")

    try:
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError:
        raise SystemExit("Missing Google upload libraries. Run: pip install google-api-python-client google-auth google-auth-httplib2")

    credentials = Credentials(
        token=None,
        refresh_token=cfg["YOUTUBE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=cfg["YOUTUBE_CLIENT_ID"],
        client_secret=cfg["YOUTUBE_CLIENT_SECRET"],
        scopes=SCOPES,
    )
    credentials.refresh(Request())
    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": [str(tag).lstrip("#").replace(" ", "") for tag in hashtags[:15]],
            "categoryId": "28",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": made_for_kids,
        },
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    upload_request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        status, response = upload_request.next_chunk()
        if status:
            print(f"Upload progress: {int(status.progress() * 100)}%")
    video_id = response.get("id")
    if not video_id:
        raise SystemExit("YouTube did not return a video ID. Check YouTube Studio before retrying.")
    print("\nUPLOAD CONFIRMED")
    print("Privacy:", privacy)
    print("Video URL: https://www.youtube.com/shorts/" + video_id)
    print("YouTube may need a few minutes to finish processing the video.")


if __name__ == "__main__":
    main()
