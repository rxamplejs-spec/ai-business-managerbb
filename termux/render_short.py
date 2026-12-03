#!/usr/bin/env python3
"""Render a FutureDecoded production JSON into a vertical MP4 using FFmpeg + Edge TTS."""
import argparse
import asyncio
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

VOICE = "en-US-GuyNeural"
WIDTH, HEIGHT, FPS = 1080, 1920, 30

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-5000:] or "Command failed: " + " ".join(cmd))
    return p.stdout.strip()

def clean(value, limit=500):
    value = re.sub(r"\s+", " ", str(value or "")).strip()
    return value[:limit]

def stamp(seconds):
    ms = max(0, int(float(seconds) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def make_srt(storyboard, duration):
    rows = []
    for item in storyboard:
        start = max(0.0, float(item.get("start", 0) or 0))
        end = min(duration, float(item.get("end", start + 4) or start + 4))
        caption = clean(item.get("on_screen_caption") or item.get("voiceover"), 110)
        if caption and end > start:
            rows.append((start, end, caption))
    if not rows:
        rows = [(0, duration, "Follow for more future decoded.")]
    rows.sort(key=lambda x: x[0])
    return "\n\n".join(
        f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}"
        for i, (a, b, t) in enumerate(rows, 1)
    ) + "\n"

async def synthesize(text, output):
    import edge_tts
    communicate = edge_tts.Communicate(text, VOICE, rate="+4%", volume="+0%")
    await communicate.save(str(output))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path)
    ap.add_argument("--output", type=Path, default=Path("output"))
    args = ap.parse_args()

    if not args.input.is_file():
        raise SystemExit(f"Input JSON not found: {args.input}")
    data = json.loads(args.input.read_text(encoding="utf-8"))
    production = data.get("production", data)
    script = clean(production.get("script"), 5000)
    if len(script.split()) < 35:
        raise SystemExit("The production JSON has no usable English script (need at least 35 words).")

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("FFmpeg/FFprobe are missing. Run the Termux setup script first.")

    args.output.mkdir(parents=True, exist_ok=True)
    work = args.output / "_work"
    work.mkdir(exist_ok=True)
    audio = work / "narration.mp3"
    srt = work / "captions.srt"
    title_file = work / "title.txt"

    title = clean(production.get("title") or production.get("selected_idea") or "FutureDecoded", 90)
    title_file.write_text(title, encoding="utf-8")
    asyncio.run(synthesize(script, audio))

    duration = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=noprint_wrappers=1:nokey=1", str(audio)]))
    if duration < 10:
        raise SystemExit("Narration is too short to make a Short.")
    storyboard = production.get("storyboard") or []
    srt.write_text(make_srt(storyboard, duration), encoding="utf-8")

    font = "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
    if not Path(font).exists():
        font = "/data/data/com.termux/files/usr/share/fonts/DejaVuSans-Bold.ttf"
    out = args.output / ("FutureDecoded_" + re.sub(r"[^A-Za-z0-9_-]+", "_", title)[:36] + ".mp4")
    # Typography-led motion design: original dark gradient-like palette, animated accent bars,
    # high-contrast captions and a persistent channel mark. No copyrighted footage/music.
    vf = (
        "drawbox=x=0:y=0:w=iw:h=ih:color=0x071426:t=fill,"
        "drawbox=x='mod(t*95,iw)':y=0:w=8:h=ih:color=0x22D3EE@0.55:t=fill,"
        "drawbox=x=70:y=125:w=940:h=2:color=0x22D3EE@0.7:t=fill,"
        f"drawtext=fontfile='{font}':textfile='{title_file}':fontcolor=white:fontsize=58:"
        "x=(w-text_w)/2:y=170:box=1:boxcolor=0x0B1B30@0.65:boxborderw=26,"
        "drawtext=fontfile='" + font + "':text='FUTUREDECODED':fontcolor=0x67E8F9:"
        "fontsize=30:x=(w-text_w)/2:y=ih-150,"
        f"subtitles='{srt}':force_style='FontName=DejaVu Sans,FontSize=46,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00101828,BorderStyle=1,Outline=3,Shadow=1,Alignment=2,MarginV=250'"
    )
    run([
        "ffmpeg", "-y", "-f", "lavfi", "-i",
        f"color=c=0x071426:s={WIDTH}x{HEIGHT}:r={FPS}:d={duration:.3f}",
        "-i", str(audio), "-vf", vf, "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
        "-shortest", "-movflags", "+faststart", str(out)
    ])
    print("MP4_READY=" + str(out))
    print("DURATION_SECONDS=" + str(round(duration, 1)))
    print("NOTE=Review facts, captions and pronunciation before approval. Nothing is published.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("RENDER_ERROR=" + str(exc), file=sys.stderr)
        sys.exit(1)
