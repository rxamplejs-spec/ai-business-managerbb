#!/usr/bin/env python3
"""Render a 55-second FutureDecoded Cats & Dogs Short and deliver a review link."""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
import requests
import edge_tts

ROOT = Path("/opt/futuredecoded")
OUT = Path(os.getenv("OUTPUT_DIR", str(ROOT / "output")))
OUT.mkdir(parents=True, exist_ok=True)
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()
PEXELS_KEY = os.getenv("PEXELS_API_KEY", "").strip()
TG_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TG_CHAT = os.getenv("TELEGRAM_CHAT_ID", "").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
VOICE = os.getenv("TTS_VOICE", "en-US-JennyNeural").strip()
DURATION = 55
S = requests.Session()
S.headers.update({"User-Agent": "FutureDecoded-Pipeline/1.0"})

def need_config():
    required = {
        "GEMINI_API_KEY": GEMINI_KEY, "PEXELS_API_KEY": PEXELS_KEY,
        "TELEGRAM_BOT_TOKEN": TG_TOKEN, "TELEGRAM_CHAT_ID": TG_CHAT,
        "GOOGLE_DRIVE_CLIENT_ID": os.getenv("GOOGLE_DRIVE_CLIENT_ID", "").strip(),
        "GOOGLE_DRIVE_CLIENT_SECRET": os.getenv("GOOGLE_DRIVE_CLIENT_SECRET", "").strip(),
        "GOOGLE_DRIVE_REFRESH_TOKEN": os.getenv("GOOGLE_DRIVE_REFRESH_TOKEN", "").strip()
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

def drive_token():
    r = S.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["GOOGLE_DRIVE_CLIENT_ID"],
        "client_secret": os.environ["GOOGLE_DRIVE_CLIENT_SECRET"],
        "refresh_token": os.environ["GOOGLE_DRIVE_REFRESH_TOKEN"],
        "grant_type": "refresh_token"
    }, timeout=45)
    r.raise_for_status()
    return r.json()["access_token"]

def drive_upload(path, name):
    token = drive_token()
    meta = {"name": name, "mimeType": "video/mp4"}
    folder = os.getenv("GOOGLE_DRIVE_FOLDER_ID", "").strip()
    if folder:
        meta["parents"] = [folder]
    headers = {"Authorization": f"Bearer {token}"}
    with open(path, "rb") as media:
        r = S.post("https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,name,webViewLink",
                   headers=headers, files={
                       "metadata": (None, json.dumps(meta), "application/json; charset=UTF-8"),
                       "file": (path.name, media, "video/mp4")
                   }, timeout=300)
    r.raise_for_status()
    item = r.json()
    p = S.post(f"https://www.googleapis.com/drive/v3/files/{item['id']}/permissions",
               headers={**headers, "Content-Type": "application/json"},
               json={"type": "anyone", "role": "reader"}, params={"fields": "id"}, timeout=45)
    p.raise_for_status()
    return item.get("webViewLink") or f"https://drive.google.com/file/d/{item['id']}/view"

def notify(text):
    r = S.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
               json={"chat_id": TG_CHAT, "text": text, "disable_web_page_preview": False}, timeout=45)
    r.raise_for_status()
    if not r.json().get("ok"):
        raise RuntimeError("Telegram did not confirm the message.")

def main():
    need_config()
    print("Creating script and storyboard with Gemini...", flush=True)
    obj = make_package()
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    with tempfile.TemporaryDirectory(prefix="futuredecoded-") as folder:
        video, credits = render(obj, Path(folder))
        link = drive_upload(video, f"FutureDecoded-{stamp}.mp4")
        record = {
            "created_utc": stamp, "idea": obj.get("idea", ""), "title": obj.get("title", ""),
            "drive_link": link, "video_sources": credits, "fact_check": obj.get("fact_check", []),
            "grounding_sources": obj.get("grounding_sources", []),
            "approval_required": True, "published": False
        }
        (OUT / f"delivery-{stamp}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
        notify("🐾 FutureDecoded: your 55-second Cats & Dogs Short is ready for review!\n\n"
               f"Title: {record['title']}\nDownload / preview: {link}\n\n"
               "Draft only: nothing has been uploaded to YouTube or published.")
    print("SUCCESS: MP4 rendered, uploaded to Drive, and Telegram notification accepted.", flush=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("VIDEO PIPELINE FAILED: " + str(exc), file=sys.stderr, flush=True)
        if TG_TOKEN and TG_CHAT:
            try:
                notify("⚠️ FutureDecoded video pipeline failed. Check the n8n execution log; nothing was published.")
            except Exception:
                pass
        sys.exit(1)
