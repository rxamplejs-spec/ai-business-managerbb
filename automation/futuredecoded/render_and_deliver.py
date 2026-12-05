#!/usr/bin/env python3
"""Build a 55-second FutureDecoded Cats & Dogs Short using Gemini and openly licensed Wikimedia Commons images."""
import asyncio, html, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
import edge_tts, requests

OUT = Path(os.getenv("OUTPUT_DIR", "output")).resolve()
OUT.mkdir(parents=True, exist_ok=True)
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
VOICE = os.getenv("TTS_VOICE", "en-US-JennyNeural").strip()
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "FutureDecoded/1.0 (YouTube Shorts educational project)"})

def require_config():
    if not GEMINI_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing in GitHub Actions secrets.")

def clean_html(value):
    value = re.sub(r"<br\s*/?>", " ", str(value or ""), flags=re.I)
    value = re.sub(r"<[^>]+>", "", value)
    return re.sub(r"\s+", " ", html.unescape(value)).strip()

def fallback_package():
    # Deterministic editorial fallback: keeps the production pipeline usable if Gemini
    # credentials are absent/invalid. This is clearly labelled as a fictional scenario.
    scenes = [
        {"caption":"Welcome to the Cat Hotel","commons_query":"cat sitting portrait","narration_segment":"Imagine a hotel run entirely by cats. The first rule is simple: check-in happens whenever the cat feels like it."},
        {"caption":"Room Service Is Complicated","commons_query":"kitten looking at food bowl","narration_segment":"Room service arrives on a silver tray, gets inspected for three full minutes, then gets ignored because the box is more interesting."},
        {"caption":"The Best Room Is The Box","commons_query":"cat inside cardboard box","narration_segment":"Every guest receives a luxury suite. Every guest chooses the cardboard delivery box instead. Management calls this premium minimalism."},
        {"caption":"Meet The Head Of Security","commons_query":"black cat looking alert","narration_segment":"Security is handled by one tiny supervisor who patrols the hallway at midnight and reports suspicious socks."},
        {"caption":"The Spa Has One Treatment","commons_query":"fluffy cat grooming paw","narration_segment":"The spa offers one treatment: a slow, serious grooming session, followed by a nap that cannot be interrupted."},
        {"caption":"Checkout Is Never Guaranteed","commons_query":"sleeping orange cat","narration_segment":"Checkout time is flexible. In fact, the guest may fall asleep on your suitcase and extend the stay indefinitely."},
        {"caption":"Would You Stay Here?","commons_query":"two cats together portrait","narration_segment":"Would you book a night at the Cat Hotel? Follow FutureDecoded for more playful pet stories. And remember: the cats are definitely in charge."}
    ]
    script = "Imagine a hotel run by cats. Check-in happens only when the cat says so. Room service arrives on a silver tray, gets inspected, then ignored because the cardboard box is better. Every guest gets a luxury suite, but every guest chooses the box. Management calls it minimalist design. Security is one tiny supervisor who patrols at midnight and reports suspicious socks. The spa offers one treatment: a serious grooming session followed by an uninterrupted nap. Checkout is flexible. A guest might fall asleep on your suitcase and stay forever. Would you book a night at the Cat Hotel? Follow FutureDecoded for more playful pet stories. The cats are definitely in charge."
    return {
        "idea":"A playful fictional tour of a hotel run by cats",
        "title":"I Checked Into a Hotel Run by CATS 🐱",
        "description":"A playful, fictional AI-assisted pet comedy Short. The cat photos are illustrative and do not depict a real hotel or narrated events. #Cats #FunnyCats #CatShorts #Pets #FutureDecoded",
        "script":script,
        "hashtags":["#Cats","#FunnyCats","#CatShorts","#Pets","#FutureDecoded"],
        "scenes":scenes,
        "fact_check":[],
        "grounding_sources":[]
    }

def make_package():
    if not GEMINI_KEY:
        print("Gemini key is not configured; using clearly labelled fictional fallback.",flush=True)
        return fallback_package()
    prompt = """Create one original advertiser-friendly English YouTube Short about cats, dogs, or their interaction. Target 55 seconds and 105-130 spoken words. Use Google Search grounding for factual pet behavior/care claims; prefer veterinary schools and animal-welfare organizations. Avoid unsupported claims, medical advice, unsafe challenges, distress, fighting, dangerous handling, and breed stereotypes. If fictional comedy, clearly label it AI-generated fiction in the description. Never claim the images show the exact narrated event.
Return JSON only with: idea, title, description, script, hashtags, scenes, fact_check.
scenes: exactly 7 objects with caption (max 8 words), commons_query (simple searchable phrase for a relevant cat/dog photo), narration_segment. Make queries distinct and suitable for real photographs. fact_check: array of {claim, source_url, note}; use only URLs returned by Google Search grounding; empty array if no factual claims. Keep the script coherent, engaging, and natural."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    payload = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
               "generationConfig": {"temperature": 0.65, "maxOutputTokens": 4500, "responseMimeType": "application/json"},
               "tools": [{"googleSearch": {}}]}
    try:
        response = SESSION.post(url, headers={"x-goog-api-key": GEMINI_KEY}, json=payload, timeout=150)
        if response.status_code in (401, 403):
            print(f"Gemini authentication rejected (HTTP {response.status_code}); using fictional fallback.",flush=True)
            return fallback_package()
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"Gemini request unavailable ({exc}); using fictional fallback.",flush=True)
        return fallback_package()
    candidate = response.json().get("candidates", [{}])[0]
    raw = "".join(p.get("text", "") for p in candidate.get("content", {}).get("parts", [])).strip()
    if not raw:
        print("Gemini returned no content; using fictional fallback.",flush=True)
        return fallback_package()
    obj = json.loads(raw)
    words, scenes = len(str(obj.get("script", "")).split()), obj.get("scenes")
    if not 95 <= words <= 140 or not isinstance(scenes, list) or len(scenes) != 7:
        print("Gemini output failed validation; using fictional fallback.",flush=True)
        return fallback_package()
    grounding = []
    for chunk in candidate.get("groundingMetadata", {}).get("groundingChunks", []):
        web = chunk.get("web", {})
        if web.get("uri"):
            grounding.append({"title": web.get("title", ""), "url": web["uri"]})
    valid = {x["url"] for x in grounding}
    for claim in obj.get("fact_check", []):
        if claim.get("source_url") not in valid:
            raise RuntimeError("A factual claim did not include a verified Google Search grounding URL.")
    obj["grounding_sources"] = grounding
    return obj

def commons_image(query, target, used_urls):
    api, last_error = "https://commons.wikimedia.org/w/api.php", None
    for term in (query, "cat"):
        try:
            response = SESSION.get(api, params={"action":"query","format":"json","generator":"search",
                "gsrsearch":f"filetype:bitmap {term}","gsrnamespace":6,"gsrlimit":18,
                "prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":1200}, timeout=60)
            response.raise_for_status()
            pages = response.json().get("query", {}).get("pages", {})
            for page in sorted(pages.values(), key=lambda p: p.get("index", 999)):
                info = (page.get("imageinfo") or [{}])[0]
                meta = info.get("extmetadata", {})
                lic = clean_html(meta.get("LicenseShortName", {}).get("value", ""))
                title_text = str(page.get("title", "")).lower()
                description_text = clean_html(meta.get("ImageDescription", {}).get("value", "")).lower()
                searchable_text = title_text + " " + description_text
                if not re.search(r"\b(cat|cats|kitten|kittens|feline)\b", searchable_text):
                    continue
                if any(term in title_text for term in ("painting", "illustration", "drawing", "art project", "dutch proverbs", "model airplane")):
                    continue
                if not lic or any(x in lic.upper() for x in ("NC", "ND")):
                    continue
                if not any(x.lower() in lic.lower() for x in ("CC0","CC BY","CC BY-SA","Public domain","PD")):
                    continue
                source, image_url = info.get("descriptionurl", ""), info.get("thumburl") or info.get("url", "")
                if not image_url or source in used_urls:
                    continue
                download = SESSION.get(image_url, timeout=90)
                download.raise_for_status()
                if len(download.content) < 4000:
                    continue
                target.write_bytes(download.content)
                used_urls.add(source)
                return {"search_query":query,"file_title":page.get("title",""),"source_page":source,
                    "creator":clean_html(meta.get("Artist",{}).get("value","")) or "Not stated",
                    "license":lic,"license_url":clean_html(meta.get("LicenseUrl",{}).get("value","")),
                    "credit":clean_html(meta.get("Credit",{}).get("value",""))}
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"No suitable openly licensed Commons photo found for '{query}'. {last_error or ''}")

def make_voice(script, target):
    async def run():
        await edge_tts.Communicate(script, VOICE, rate="+5%").save(str(target))
    asyncio.run(run())

def render(obj, tmp):
    clips, credits, used = [], [], set()
    for i, scene in enumerate(obj["scenes"], 1):
        image, clip = tmp / f"scene-{i}.jpg", tmp / f"clip-{i}.mp4"
        credits.append(commons_image(str(scene.get("commons_query") or "cat dog pet"), image, used))
        vf = ("scale=1200:2134:force_original_aspect_ratio=increase,crop=1200:2134,"
              "zoompan=z='min(zoom+0.001,1.12)':x='iw/2-(iw/zoom/2)':"
              "y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1")
        subprocess.run(["ffmpeg","-y","-loop","1","-framerate","30","-i",str(image),"-t","8",
            "-vf",vf,"-an","-c:v","libx264","-preset","veryfast","-crf","24",
            "-pix_fmt","yuv420p",str(clip)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        clips.append(clip)
    concat = tmp / "concat.txt"
    concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8")
    silent = tmp / "silent.mp4"
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)],
                   check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    voice, srt = tmp / "voice.mp3", tmp / "captions.srt"
    make_voice(obj["script"],voice)
    def stamp(sec):
        h,rem=divmod(sec,3600); m,s=divmod(rem,60)
        return f"{h:02}:{m:02}:{s:02},000"
    captions=[]
    for i,scene in enumerate(obj["scenes"]):
        captions.append(f"{i+1}\n{stamp(i*8)} --> {stamp(min((i+1)*8,55))}\n{str(scene.get('caption',''))[:70]}\n")
    srt.write_text("\n".join(captions),encoding="utf-8")
    final=OUT/"FutureDecoded-review.mp4"
    subprocess.run(["ffmpeg","-y","-i",str(silent),"-i",str(voice),
        "-vf","subtitles=captions.srt:force_style='FontName=Liberation Sans,FontSize=18,Bold=1,Outline=2,Shadow=1,Alignment=2,MarginV=120'",
        "-map","0:v:0","-map","1:a:0","-t","55","-c:v","libx264","-preset","veryfast","-crf","23",
        "-c:a","aac","-b:a","160k","-af","apad","-movflags","+faststart",str(final)],
        cwd=tmp,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    return final,credits

def write_content_pack(obj, credits):
    (OUT/"script-and-metadata.txt").write_text(
        f"TITLE\n{obj.get('title','')}\n\nDESCRIPTION\n{obj.get('description','')}\n\nSCRIPT\n{obj.get('script','')}\n\nHASHTAGS\n{' '.join(obj.get('hashtags',[]))}\n",encoding="utf-8")
    (OUT/"visual-attributions.json").write_text(json.dumps(credits,indent=2,ensure_ascii=False),encoding="utf-8")
    (OUT/"fact-check-and-sources.json").write_text(json.dumps({"fact_check":obj.get("fact_check",[]),
        "grounding_sources":obj.get("grounding_sources",[])},indent=2,ensure_ascii=False),encoding="utf-8")
    (OUT/"delivery-manifest.json").write_text(json.dumps({"title":obj.get("title",""),
        "idea":obj.get("idea",""),"duration_seconds":55,"resolution":"1080x1920",
        "video_file":"FutureDecoded-review.mp4","approval_required":True,
        "published_to_youtube":False,"delivery":"GitHub Actions artifact",
        "created_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())},indent=2,ensure_ascii=False),encoding="utf-8")

def main():
    print("Generating the English pet Short...",flush=True)
    package=make_package()
    with tempfile.TemporaryDirectory(prefix="futuredecoded-") as folder:
        video,credits=render(package,Path(folder))
        write_content_pack(package,credits)
    print(f"SUCCESS: rendered {video} ({video.stat().st_size} bytes). Not published to YouTube.",flush=True)

if __name__=="__main__":
    try: main()
    except Exception as exc:
        print("VIDEO PIPELINE FAILED: "+str(exc),file=sys.stderr,flush=True)
        sys.exit(1)
