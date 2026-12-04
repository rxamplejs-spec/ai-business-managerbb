#!/usr/bin/env python3
"""Render a FutureDecoded production JSON into a vertical MP4 using FFmpeg + Edge TTS."""
import argparse
import asyncio
import textwrap
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

VOICE = os.environ.get("FUTUREDECODED_VOICE", "en-US-GuyNeural")
WIDTH, HEIGHT, FPS = 1080, 1920, 30

def run(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode:
        raise RuntimeError(proc.stderr[-5000:] or "Command failed: " + " ".join(cmd))
    return proc.stdout.strip()

def clean(value, limit=500):
    return re.sub(r"\s+", " ", str(value or "")).strip()[:limit]

def stamp(seconds):
    ms = max(0, int(float(seconds) * 1000))
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"

def make_srt(storyboard, duration):
    rows = []
    for item in storyboard:
        start = max(0.0, float(item.get("start", 0) or 0))
        end = min(duration, float(item.get("end", start + 4) or start + 4))
        caption = clean(item.get("on_screen_caption") or item.get("voiceover"), 110)
        if caption and end > start:
            rows.append((start, end, caption))
    if not rows:
        rows = [(0, duration, "Follow for more FutureDecoded stories.")]
    rows.sort(key=lambda row: row[0])
    return "\n\n".join(
        f"{index}\n{stamp(start)} --> {stamp(end)}\n{caption}"
        for index, (start, end, caption) in enumerate(rows, 1)
    ) + "\n"

async def synthesize(text, output):
    import edge_tts
    communicator = edge_tts.Communicate(text, VOICE, rate="+4%", volume="+0%")
    await communicator.save(str(output))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, default=Path("output"))
    args = parser.parse_args()

    if not args.input.is_file():
        raise SystemExit(f"Input JSON not found: {args.input}")
    data = json.loads(args.input.read_text(encoding="utf-8"))
    production = data.get("production", data)
    script = clean(production.get("script"), 5000)
    if len(script.split()) < 35:
        raise SystemExit("The production JSON has no usable English script (need at least 35 words).")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("FFmpeg/FFprobe are missing. Install FFmpeg first.")

    args.output.mkdir(parents=True, exist_ok=True)
    work = args.output / "_work"
    work.mkdir(exist_ok=True)
    audio = work / "narration.mp3"
    captions = work / "captions.srt"
    title_file = work / "title.txt"
    title = clean(production.get("title") or production.get("selected_idea") or "FutureDecoded", 90)
    title_lines = textwrap.wrap(title, width=26)[:2]
    title_files = []
    for index, line in enumerate(title_lines):
        line_file = work / f"title-{index}.txt"
        line_file.write_text(line, encoding="utf-8")
        title_files.append(line_file)
    asyncio.run(synthesize(script, audio))

    duration = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=noprint_wrappers=1:nokey=1", str(audio)]))
    if duration < 10 or duration > 180:
        raise SystemExit("Narration duration must be between 10 and 180 seconds.")
    captions.write_text(make_srt(production.get("storyboard") or [], duration), encoding="utf-8")

    font = os.environ.get("FUTUREDECODED_FONT", "")
    if not font:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
            "/data/data/com.termux/files/usr/share/fonts/DejaVuSans-Bold.ttf",
        ]
        font = next((candidate for candidate in candidates if Path(candidate).exists()), "")
    if not font or not Path(font).exists():
        raise RuntimeError("DejaVu Sans Bold font not found. Install fonts-dejavu-core or ttf-dejavu.")

    caption_filters = []
    for index, item in enumerate(production.get("storyboard") or []):
        start = max(0.0, float(item.get("start", 0) or 0))
        end = min(duration, float(item.get("end", start + 4) or start + 4))
        caption = clean(item.get("on_screen_caption") or item.get("voiceover"), 100)
        if not caption or end <= start:
            continue
        for line_index, line in enumerate(textwrap.wrap(caption, width=26)[:2]):
            caption_file = work / f"caption-{index}-{line_index}.txt"
            caption_file.write_text(line, encoding="utf-8")
            caption_filters.append(
                f"drawtext=fontfile='{font}':textfile='{caption_file.as_posix()}':fontcolor=white:"
                "fontsize=46:borderw=3:bordercolor=0x071426:box=1:"
                "boxcolor=0x071426@0.78:boxborderw=24:x=(w-text_w)/2:"
                f"y=main_h*0.68+{line_index * 58}:enable='between(t,{start:.3f},{end:.3f})'"
            )
    output = args.output / ("FutureDecoded_" + re.sub(r"[^A-Za-z0-9_-]+", "_", title)[:36] + ".mp4")
    filters = [
        "drawbox=x=0:y=0:w=iw:h=ih:color=0x071426:t=fill",
        "drawbox=x='mod(t*95,iw)':y=0:w=8:h=ih:color=0x22D3EE@0.55:t=fill",
        "drawbox=x=70:y=125:w=940:h=2:color=0x22D3EE@0.7:t=fill",
        *[
            f"drawtext=fontfile='{font}':textfile='{line_file.as_posix()}':fontcolor=white:fontsize=54:"
            f"x=(w-text_w)/2:y={170 + index * 72}:box=1:boxcolor=0x0B1B30@0.65:boxborderw=26"
            for index, line_file in enumerate(title_files)
        ],
        *caption_filters,
        f"drawtext=fontfile='{font}':text='FUTUREDECODED':fontcolor=0x67E8F9:"
        "fontsize=30:x=(w-text_w)/2:y=main_h-150",
    ]
    video_filter = ",".join(filters)
    run([
        "ffmpeg", "-y", "-f", "lavfi", "-i",
        f"color=c=0x071426:s={WIDTH}x{HEIGHT}:r={FPS}:d={duration:.3f}",
        "-i", str(audio), "-vf", video_filter, "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
        "-shortest", "-movflags", "+faststart", str(output)
    ])
    print("MP4_READY=" + str(output))
    print("DURATION_SECONDS=" + str(round(duration, 1)))
    print("NOTE=Typography-led video with narration and captions; review facts before approval. Nothing is published.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("RENDER_ERROR=" + str(exc), file=sys.stderr)
        sys.exit(1)
