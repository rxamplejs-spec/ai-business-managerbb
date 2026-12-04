import json, os, sys, time, uuid, subprocess
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

OUT = Path("output")
API = "https://app-api.pixverse.ai"
KEY = (os.environ.get("PIXVERSE_API_KEY") or "").strip()
MODEL = (os.environ.get("PIXVERSE_MODEL") or "v6").strip()
QUALITY = (os.environ.get("PIXVERSE_QUALITY") or "720p").strip()
MAX_CREDITS = int(os.environ.get("PIXVERSE_MAX_CREDITS") or "600")
CONFIRM = (os.environ.get("PIXVERSE_CONFIRM_SPEND") or "NO").strip().upper()
CLIP_SECONDS, CLIP_COUNT = 8, 7
ESTIMATED_CREDITS_PER_SECOND = 9 if MODEL == "v6" and QUALITY == "720p" else None

def headers():
    return {"API-KEY": KEY, "Ai-trace-id": str(uuid.uuid4()), "Content-Type": "application/json"}

def api_json(path, payload=None, timeout=60):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = Request(API + path, data=data, headers=headers(), method="GET" if data is None else "POST")
    try:
        with urlopen(req, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1600]
        raise RuntimeError(f"PixVerse HTTP {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError(f"PixVerse network error: {exc.reason}") from exc
    if result.get("ErrCode") != 0:
        raise RuntimeError(f"PixVerse ErrCode={result.get('ErrCode')}: {result.get('ErrMsg', 'Unknown API error')}")
    return result.get("Resp") or {}

def run(command):
    print("+ " + " ".join(str(x) for x in command), flush=True)
    subprocess.run(command, check=True)

def srt_time(seconds):
    ms = int(round(seconds * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def main():
    if not KEY:
        raise RuntimeError("Missing PIXVERSE_API_KEY GitHub Actions secret.")
    if CONFIRM != "YES":
        raise RuntimeError("Paid PixVerse generation requires generate_pixverse_video=true in the manual workflow.")
    if not ESTIMATED_CREDITS_PER_SECOND:
        raise RuntimeError("No safe credit estimate is configured for this model/quality. Use V6 at 720p.")
    estimated = CLIP_COUNT * CLIP_SECONDS * ESTIMATED_CREDITS_PER_SECOND
    if estimated > MAX_CREDITS:
        raise RuntimeError(f"Estimated cost {estimated} credits exceeds cap {MAX_CREDITS}; no video tasks submitted.")

    package_file = OUT / "latest-production.json"
    if not package_file.exists():
        raise RuntimeError("Missing output/latest-production.json; the research pipeline must finish first.")
    package = json.loads(package_file.read_text(encoding="utf-8"))
    production = package.get("production") or {}
    scenes = production.get("storyboard") or []
    script = str(production.get("script") or "").strip()
    if len(scenes) != CLIP_COUNT or not script:
        raise RuntimeError("Production package must contain a script and exactly seven storyboard scenes.")

    balance = api_json("/openapi/v2/account/balance")
    remaining = int(balance.get("credit_monthly") or 0) + int(balance.get("credit_package") or 0)
    print(f"PixVerse API balance={remaining}; estimated job={estimated} credits; cap={MAX_CREDITS}.", flush=True)
    if remaining < estimated:
        raise RuntimeError("PixVerse API balance is below the estimated cost; no video tasks submitted.")

    clips_dir = OUT / "pixverse-clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    clip_paths, tasks = [], []
    accounted_credits = 0
    estimated_per_clip = CLIP_SECONDS * ESTIMATED_CREDITS_PER_SECOND
    for index, scene in enumerate(scenes, 1):
        if accounted_credits + estimated_per_clip > MAX_CREDITS:
            raise RuntimeError(f"Credit budget guard stopped before scene {index}; estimated/accounted usage would exceed {MAX_CREDITS} credits.")
        prompt = str(scene.get("pixverse_prompt") or scene.get("flow_prompt") or scene.get("visual_prompt") or "").strip()
        if not prompt:
            raise RuntimeError(f"Scene {index} has no video prompt.")
        created = api_json("/openapi/v2/video/text/generate", {
            "model": MODEL, "prompt": prompt, "duration": CLIP_SECONDS,
            "quality": QUALITY, "aspect_ratio": "9:16"
        })
        video_id = created.get("video_id")
        if not video_id:
            raise RuntimeError(f"PixVerse returned no video_id for scene {index}.")
        task_credits = int(created.get("credits") or 0)
        accounted_credits += task_credits or estimated_per_clip
        tasks.append({"scene": index, "video_id": video_id, "credits_reported": task_credits})
        (OUT / "pixverse-render-progress.json").write_text(json.dumps({"estimated_total_credits": estimated, "accounted_credits": accounted_credits, "max_credits": MAX_CREDITS, "tasks": tasks, "status": "rendering"}, indent=2), encoding="utf-8")
        print(f"Scene {index}/{CLIP_COUNT}: task accepted; video_id={video_id}.", flush=True)

        deadline, result = time.time() + 1200, None
        while time.time() < deadline:
            time.sleep(5)
            status = api_json(f"/openapi/v2/video/result/{video_id}")
            state = int(status.get("status") or 0)
            if state == 1:
                result = status
                break
            if state in (7, 8):
                raise RuntimeError(f"PixVerse scene {index} failed or was moderated (status={state}).")
            print(f"Scene {index}: rendering (status={state}).", flush=True)
        if not result or not result.get("url"):
            raise RuntimeError(f"Timed out waiting for PixVerse scene {index}.")
        clip = clips_dir / f"scene-{index:02}.mp4"
        req = Request(result["url"], headers={"User-Agent": "FutureDecoded-Pipeline/1.0"})
        with urlopen(req, timeout=180) as response:
            clip.write_bytes(response.read())
        if clip.stat().st_size < 10000:
            raise RuntimeError(f"Scene {index} download is unexpectedly small.")
        clip_paths.append(clip)
        print(f"Scene {index}/{CLIP_COUNT}: downloaded {clip.stat().st_size} bytes.", flush=True)

    concat_file = OUT / "pixverse-concat.txt"
    concat_file.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in clip_paths), encoding="utf-8")
    narration = OUT / "narration.mp3"
    voice = os.environ.get("PIXVERSE_TTS_VOICE", "en-US-GuyNeural")
    run(["edge-tts", "--voice", voice, "--rate=+4%", "--text", script, "--write-media", str(narration)])

    subtitle_rows = []
    for index, scene in enumerate(scenes):
        caption = str(scene.get("on_screen_caption") or scene.get("voiceover") or "").strip()
        if caption:
            subtitle_rows += [str(index + 1), f"{srt_time(index * 8)} --> {srt_time(min((index + 1) * 8, 55))}", caption.replace("-->", "—"), ""]
    (OUT / "captions.srt").write_text("\n".join(subtitle_rows), encoding="utf-8")

    output = OUT / "futuredecoded-pixverse-draft.mp4"
    vf = "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,subtitles=output/captions.srt:force_style='FontName=DejaVu Sans,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=100'"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-i", str(narration),
         "-t", "55", "-vf", vf, "-af", "apad=pad_dur=55,atrim=0:55", "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(output)])

    manifest = {
        "provider": "PixVerse API", "model": MODEL, "quality": QUALITY, "aspect_ratio": "9:16",
        "clip_count": len(tasks), "clip_duration_seconds": CLIP_SECONDS, "target_duration_seconds": 55,
        "estimated_credits": estimated, "reported_task_credits": sum(x["credits_reported"] for x in tasks),
        "tasks": tasks, "draft_file": str(output), "approval_required": True,
        "uploaded": False, "published": False
    }
    (OUT / "pixverse-render.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"PIXVERSE_DRAFT_READY={output}", flush=True)
    print("Draft created. It has not been uploaded or published; owner review and explicit approval are required.", flush=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("PIXVERSE RENDER ERROR: " + str(exc), file=sys.stderr)
        sys.exit(1)
