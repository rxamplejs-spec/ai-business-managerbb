#!/usr/bin/env python3
"""Render a 55-second FutureDecoded Cats & Dogs Short and upload it to Drive and email a review link."""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
import requests
import edge_tts

ROOT = Path("/opt/futuredecoded")
OUT = Path(os.getenv("OUTPUT_DIR", str(ROOT / "output")))
OUT.mkdir(parents=True, exist_ok=True)
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()
PEXELS_KEY = os.getenv("PEXELS_API_KEY", "").strip()
DRIVE_CLIENT_ID = os.getenv("DRIVE_CLIENT_ID", "").strip()
DRIVE_CLIENT_SECRET = os.getenv("DRIVE_CLIENT_SECRET", "").strip()
DRIVE_REFRESH_TOKEN = os.getenv("DRIVE_REFRESH_TOKEN", "").strip()
DRIVE_FOLDER_ID = os.getenv("DRIVE_FOLDER_ID", "").strip()
GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "").strip()
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "").strip()
NOTIFY_EMAIL = os.getenv("NOTIFY_EMAIL", "rxamplejs@gmail.com").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
VOICE = os.getenv("TTS_VOICE", "en-US-JennyNeural").strip()
DURATION = 55
S = requests.Session()
S.headers.update({"User-Agent": "FutureDecoded-Pipeline/1.0"})

def need_config():
    required = {
        "GEMINI_API_KEY": GEMINI_KEY, "PEXELS_API_KEY": PEXELS_KEY,
        "DRIVE_CLIENT_ID": DRIVE_CLIENT_ID, "DRIVE_CLIENT_SECRET": DRIVE_CLIENT_SECRET,
        "DRIVE_REFRESH_TOKEN": DRIVE_REFRESH_TOKEN, "GMAIL_ADDRESS": GMAIL_ADDRESS,
        "GMAIL_APP_PASSWORD": GMAIL_APP_PASSWORD, "NOTIFY_EMAIL": NOTIFY_EMAIL
    }
    missing = [k for k, v in required.items() if not v]
    if missing:
        raise RuntimeError("Missing environment variables: " + ", ".join(missing))
def make_package():
    prompt = """Create one original advertiser-friendly English YouTube Short about cats, dogs, or their interaction. Target 55 seconds and 110-130 spoken words. Use Google Search grounding for factual pet behavior/care claims; prefer veterinary schools and animal-welfare organizations. Avoid unsupported claims, medical advice, unsafe challenges, distress, fighting, dangerous handling, and breed stereotypes. If fictional comedy, clearly label it AI-generated fiction in the description. Never claim stock footage shows the exact narrated event.
Return JSON only: idea, title, description, script, hashtags, scenes, fact_check.
scenes: exactly 7 objects with caption (max 8 words), pexels_query (simple search phrase for real pet footage), narration_segment. Make queries visually distinct and suitable for portrait footage. fact_check: array of {claim, source_url, note}; use only URLs returned by Google Search grounding; empty array if no factual claims. Keep script coherent and natural."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.6, "maxOutputTokens": 4500, "responseMimeType": "application/json"},
        "tools": [{"googleSearch": {}}]
    }
    r = S.post(url, headers={"x-goog-api-key": GEMINI_KEY}, json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()
    candidate = data.get("candidates", [{}])[0]
    raw = "".join(p.get("text", "") for p in candidate.get("content", {}).get("parts", [])).strip()
    if not raw:
        raise RuntimeError("Gemini returned no content.")
    obj = json.loads(raw)
    words = len(str(obj.get("script", "")).split())
    scenes = obj.get("scenes")
    if not 105 <= words <= 140:
        raise RuntimeError(f"Script has {words} words; expected 105-140.")
    if not isinstance(scenes, list) or len(scenes) != 7:
        raise RuntimeError("Exactly seven scenes are required.")
    sources = []
    for chunk in candidate.get("groundingMetadata", {}).get("groundingChunks", []):
        web = chunk.get("web", {})
        if web.get("uri"):
            sources.append({"title": web.get("title", ""), "url": web["uri"]})
    valid = {x["url"] for x in sources}
    for item in obj.get("fact_check", []):
        if item.get("source_url") not in valid:
            raise RuntimeError("Evidence check failed: factual claim lacks a Google Search grounding URL.")
    obj["grounding_sources"] = sources
    return obj

def fetch_clip(query, target):
    r = S.get("https://api.pexels.com/videos/search",
              headers={"Authorization": PEXELS_KEY},
              params={"query": query, "per_page": 12, "orientation": "portrait"}, timeout=60)
    r.raise_for_status()
    choices = []
    for video in r.json().get("videos", []):
        for vf in video.get("video_files", []):
            if vf.get("link") and vf.get("width", 0) and vf.get("height", 0):
                score = (100 if vf["height"] >= vf["width"] else 0) + min(vf["height"], 1920) / 100
                choices.append((score, vf["link"], video.get("url", ""), video.get("user", {}).get("name", "Pexels")))
    if not choices:
        # Broaden to landscape footage and crop to 9:16 if portrait search is sparse.
        r = S.get("https://api.pexels.com/videos/search",
                  headers={"Authorization": PEXELS_KEY},
                  params={"query": query, "per_page": 12, "orientation": "landscape"}, timeout=60)
        r.raise_for_status()
        for video in r.json().get("videos", []):
            for vf in video.get("video_files", []):
                if vf.get("link") and vf.get("width", 0) and vf.get("height", 0):
                    score = min(vf["height"], 1920) / 100
                    choices.append((score, vf["link"], video.get("url", ""), video.get("user", {}).get("name", "Pexels")))
    if not choices:
        raise RuntimeError("No usable Pexels footage found for: " + query)
    choices.sort(reverse=True)
    _, link, source, creator = choices[0]
    with S.get(link, stream=True, timeout=120) as response:
        response.raise_for_status()
        with open(target, "wb") as out:
            for chunk in response.iter_content(1024 * 1024):
                if chunk:
                    out.write(chunk)
    return {"query": query, "source_url": source, "creator": creator}

def make_voice(script, target):
    async def run():
        await edge_tts.Communicate(script, VOICE, rate="+5%").save(str(target))
    import asyncio
    asyncio.run(run())

def render(obj, tmp):
    clips, credits = [], []
    for i, scene in enumerate(obj["scenes"], 1):
        raw, normalized = tmp / f"source-{i}.mp4", tmp / f"clip-{i}.mp4"
        credits.append(fetch_clip(scene["pexels_query"], raw))
        subprocess.run([
            "ffmpeg", "-y", "-i", str(raw), "-t", "8",
            "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", str(normalized)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        clips.append(normalized)
    listing = tmp / "concat.txt"
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
    silent = tmp / "silent.mp4"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(silent)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    voice = tmp / "voice.mp3"
    make_voice(obj["script"], voice)
    srt = tmp / "captions.srt"
    def stamp(sec):
        h, rem = divmod(sec, 3600); m, s = divmod(rem, 60)
        return f"{h:02}:{m:02}:{s:02},000"
    captions = []
    for i, scene in enumerate(obj["scenes"]):
        captions.append(f"{i+1}\n{stamp(i*8)} --> {stamp(min((i+1)*8, 55))}\n{scene['caption']}\n")
    srt.write_text("\n".join(captions), encoding="utf-8")
    final = OUT / "FutureDecoded-review.mp4"
    vf = "subtitles=captions.srt:force_style='FontName=Arial,FontSize=18,Bold=1,Outline=2,Shadow=1,Alignment=2,MarginV=120'"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(silent), "-i", str(voice), "-vf", vf,
        "-map", "0:v:0", "-map", "1:a:0", "-t", "55", "-c:v", "libx264",
        "-preset", "veryfast", "-crf", "23", "-c:a", "aac", "-b:a", "160k",
        "-af", "apad=pad_dur=55", "-movflags", "+faststart", "-t", "55", str(final)
    ], cwd=tmp, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return final, credits

def google_access_token():
    response = S.post("https://oauth2.googleapis.com/token", data={
        "client_id": DRIVE_CLIENT_ID, "client_secret": DRIVE_CLIENT_SECRET,
        "refresh_token": DRIVE_REFRESH_TOKEN, "grant_type": "refresh_token"
    }, timeout=60)
    response.raise_for_status()
    token = response.json().get("access_token")
    if not token:
        raise RuntimeError("Google did not return a Drive access token.")
    return token

def upload_to_drive(path, title):
    headers = {"Authorization": f"Bearer {google_access_token()}"}
    folder_id = DRIVE_FOLDER_ID
    if not folder_id:
        query = "name = 'FutureDecoded' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
        found = S.get("https://www.googleapis.com/drive/v3/files",
                      headers=headers, params={"q": query, "fields": "files(id,name)", "pageSize": 10}, timeout=60)
        found.raise_for_status()
        folders = found.json().get("files", [])
        if folders:
            folder_id = folders[0]["id"]
        else:
            created = S.post("https://www.googleapis.com/drive/v3/files", headers={
                **headers, "Content-Type": "application/json"
            }, json={"name": "FutureDecoded", "mimeType": "application/vnd.google-apps.folder"}, timeout=60)
            created.raise_for_status()
            folder_id = created.json()["id"]
    metadata = {"name": path.name, "description": f"FutureDecoded review draft: {title}. Not published."}
    if folder_id:
        metadata["parents"] = [folder_id]
    with open(path, "rb") as media:
        response = S.post("https://www.googleapis.com/upload/drive/v3/files", headers=headers,
            params={"uploadType": "multipart", "fields": "id,name,webViewLink,size"},
            files={"metadata": (None, json.dumps(metadata), "application/json; charset=UTF-8"),
                   "media": (path.name, media, "video/mp4")}, timeout=600)
    response.raise_for_status()
    result = response.json()
    file_id = result.get("id")
    if not file_id:
        raise RuntimeError("Google Drive did not confirm the uploaded file.")
    return {"file_id": file_id, "file_name": result.get("name", path.name),
            "web_view_link": result.get("webViewLink") or f"https://drive.google.com/file/d/{file_id}/view",
            "bytes": path.stat().st_size, "folder_id": folder_id}

def send_email_notification(title, drive_link):
    from email.message import EmailMessage
    import smtplib
    message = EmailMessage()
    message["Subject"] = f"FutureDecoded video is ready: {title}"
    message["From"] = GMAIL_ADDRESS
    message["To"] = NOTIFY_EMAIL
    message.set_content(
        "Your FutureDecoded Shorts video has finished rendering and was uploaded to Google Drive.\n\n"
        f"Title: {title}\nOpen the video: {drive_link}\n\n"
        "This is a review draft. It has NOT been published to YouTube."
    )
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60) as smtp:
        smtp.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
        smtp.send_message(message)
    return {"sent_to": NOTIFY_EMAIL, "subject": message["Subject"]}

def main():
    need_config()
    print("Creating script and storyboard with Gemini...", flush=True)
    obj = make_package()
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    with tempfile.TemporaryDirectory(prefix="futuredecoded-") as folder:
        video, credits = render(obj, Path(folder))
        title = str(obj.get("title", "FutureDecoded Pet Short"))
        drive_delivery = upload_to_drive(video, title)
        email_delivery = send_email_notification(title, drive_delivery["web_view_link"])
        record = {
            "created_utc": stamp, "idea": obj.get("idea", ""), "title": title,
            "google_drive_delivery": drive_delivery, "email_notification": email_delivery,
            "video_sources": credits, "fact_check": obj.get("fact_check", []),
            "grounding_sources": obj.get("grounding_sources", []),
            "approval_required": True, "published": False
        }
        (OUT / f"delivery-{stamp}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print("SUCCESS: MP4 uploaded to Google Drive and email notification sent. Nothing was published.", flush=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("VIDEO PIPELINE FAILED: " + str(exc), file=sys.stderr, flush=True)
        sys.exit(1)
