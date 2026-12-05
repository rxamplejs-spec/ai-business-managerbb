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
    """Rotate original fictional pet-comedy concepts when Gemini is unavailable."""
    ideas = [
        {
            "idea":"A dog tries to understand the strange rules of living with a cat",
            "title":"POV: Your Dog Has a Cat Roommate 🐶🐱",
            "script":"POV: you are a dog, and your new roommate is a cat. First, you offer a friendly hello. The cat looks at you like you have interrupted an important meeting. You bring a toy. The cat chooses the box it came in. You try to share the sunny spot, but apparently that seat is reserved. At dinner, you finish your bowl in seconds while the cat inspects every bite like a restaurant critic. Then, just when you give up, the cat sits beside you. Friendship unlocked… on cat time. Would your dog survive this roommate?",
            "scenes":[
                {"caption":"New Roommate Alert","commons_query":"dog and cat sitting together","narration_segment":"POV: you are a dog, and your new roommate is a cat."},
                {"caption":"The Cat Is Not Impressed","commons_query":"cat looking unimpressed portrait","narration_segment":"First, you offer a friendly hello. The cat looks at you like you interrupted an important meeting."},
                {"caption":"Toy? What Toy?","commons_query":"dog with pet toy","narration_segment":"You bring a toy. The cat chooses the box it came in."},
                {"caption":"Seat Taken","commons_query":"cat lying in sun window","narration_segment":"You try to share the sunny spot, but apparently that seat is reserved."},
                {"caption":"Dinner Critic Mode","commons_query":"cat near food bowl","narration_segment":"At dinner, you finish your bowl in seconds while the cat inspects every bite like a restaurant critic."},
                {"caption":"Friendship Unlocked","commons_query":"cat and dog cuddling","narration_segment":"Then, just when you give up, the cat sits beside you. Friendship unlocked… on cat time."},
                {"caption":"Would Your Dog Survive?","commons_query":"golden retriever with cat","narration_segment":"Would your dog survive this roommate?"}
            ]
        },
        {
            "idea":"A cat acts like the boss of a household",
            "title":"My Cat Thinks It Pays The Rent 😹",
            "script":"I thought I adopted a cat. Turns out, I hired a tiny manager. The morning meeting starts with a loud meow at the bedroom door. The manager inspects the breakfast service, rejects the schedule, and sits directly on the laptop. A routine desk check follows: every pen must be pushed onto the floor. Then comes the daily performance review, delivered through one very judgmental stare. At the end of the day, the manager takes a four-hour nap in the best chair. Salary? Unlimited treats. Employee of the month? Somehow, still the cat.",
            "scenes":[
                {"caption":"Meet The Manager","commons_query":"cat sitting on chair portrait","narration_segment":"I thought I adopted a cat. Turns out, I hired a tiny manager."},
                {"caption":"Morning Meeting","commons_query":"cat meowing indoors","narration_segment":"The morning meeting starts with a loud meow at the bedroom door."},
                {"caption":"Breakfast Inspection","commons_query":"cat looking at food bowl","narration_segment":"The manager inspects the breakfast service, rejects the schedule, and sits directly on the laptop."},
                {"caption":"Desk Check","commons_query":"cat sitting on laptop keyboard","narration_segment":"A routine desk check follows: every pen must be pushed onto the floor."},
                {"caption":"Performance Review","commons_query":"serious cat face close up","narration_segment":"Then comes the daily performance review, delivered through one very judgmental stare."},
                {"caption":"Hard Work Is Exhausting","commons_query":"sleeping cat on chair","narration_segment":"At the end of the day, the manager takes a four-hour nap in the best chair."},
                {"caption":"Employee Of The Month","commons_query":"happy fluffy cat portrait","narration_segment":"Salary? Unlimited treats. Employee of the month? Somehow, still the cat."}
            ]
        },
        {
            "idea":"A puppy discovers the mirror and meets its new best friend",
            "title":"This Puppy Just Met Its Twin 😂🐶",
            "script":"This puppy has just discovered something unbelievable: another puppy lives inside the mirror. First comes the cautious stare. Then one tiny step forward. The puppy tilts its head, and the mirror puppy copies it perfectly. Suspicious. A little paw reaches out for a greeting, but the mysterious twin never comes closer. The puppy backs up, checks the room, then returns for one more investigation. Finally, it sits down beside its reflection like they have known each other forever. The funniest part? Every move is still being copied. Would you tell this puppy the secret?",
            "scenes":[
                {"caption":"Who Is That?","commons_query":"puppy looking at mirror","narration_segment":"This puppy has just discovered something unbelievable: another puppy lives inside the mirror."},
                {"caption":"The Stare Down","commons_query":"curious puppy face","narration_segment":"First comes the cautious stare. Then one tiny step forward."},
                {"caption":"Copycat!","commons_query":"puppy tilting head","narration_segment":"The puppy tilts its head, and the mirror puppy copies it perfectly. Suspicious."},
                {"caption":"A Friendly Paw","commons_query":"puppy paw close up","narration_segment":"A little paw reaches out for a greeting, but the mysterious twin never comes closer."},
                {"caption":"Investigating Again","commons_query":"small puppy standing indoors","narration_segment":"The puppy backs up, checks the room, then returns for one more investigation."},
                {"caption":"Best Friends Already","commons_query":"puppy sitting portrait","narration_segment":"Finally, it sits down beside its reflection like they have known each other forever."},
                {"caption":"Tell The Puppy?","commons_query":"adorable puppy looking at camera","narration_segment":"The funniest part? Every move is still being copied. Would you tell this puppy the secret?"}
            ]
        },
        {
            "idea":"A dog's dramatic reaction to bath time",
            "title":"The Most Dramatic Bath Time Ever 🛁🐕",
            "script":"Bath time has been announced, and this dog is already preparing its closing argument. First, it hears the water running and freezes. Then comes the slow walk in the opposite direction. The towel appears, and suddenly the dog remembers an urgent appointment under the table. One gentle bath later, the transformation is complete: wet ears, serious expression, maximum drama. But the moment the towel comes out, the dog becomes a professional sprinter and celebrates with the legendary post-bath zoomies. The verdict? Bath time was terrible. Being clean is apparently worth it.",
            "scenes":[
                {"caption":"Bath Time? No Thanks","commons_query":"dog looking worried bathroom","narration_segment":"Bath time has been announced, and this dog is already preparing its closing argument."},
                {"caption":"Water Detected","commons_query":"dog looking at bathtub","narration_segment":"First, it hears the water running and freezes."},
                {"caption":"Strategic Retreat","commons_query":"dog hiding under table","narration_segment":"Then comes the slow walk in the opposite direction. The towel appears, and suddenly the dog remembers an urgent appointment under the table."},
                {"caption":"The Big Transformation","commons_query":"wet dog after bath","narration_segment":"One gentle bath later, the transformation is complete: wet ears, serious expression, maximum drama."},
                {"caption":"Towel Incoming","commons_query":"dog wrapped in towel","narration_segment":"But the moment the towel comes out, the dog becomes a professional sprinter."},
                {"caption":"Zoomies Activated","commons_query":"happy dog running indoors","narration_segment":"It celebrates with the legendary post-bath zoomies."},
                {"caption":"The Final Verdict","commons_query":"clean fluffy dog portrait","narration_segment":"The verdict? Bath time was terrible. Being clean is apparently worth it."}
            ]
        }
    ]
    try:
        run_number = int(os.getenv("GITHUB_RUN_NUMBER", "1"))
    except ValueError:
        run_number = 1
    chosen = ideas[(max(run_number, 1) - 1) % len(ideas)]
    chosen.update({
        "description":"A fictional, AI-assisted pet comedy Short. This is a playful imagined scenario, not a claim about a real event. Pet photos are illustrative. #Cats #Dogs #FunnyPets #PetShorts #FutureDecoded",
        "hashtags":["#Cats","#Dogs","#FunnyPets","#PetShorts","#FutureDecoded"],
        "fact_check":[],
        "grounding_sources":[],
        "generation_mode":"rotating_fictional_fallback",
        "rotation_index":(max(run_number, 1) - 1) % len(ideas)
    })
    print(f"Using rotating fallback concept {chosen['rotation_index'] + 1}/{len(ideas)} (run {run_number}).", flush=True)
    return chosen

def make_package():
    if not GEMINI_KEY:
        print("Gemini key is not configured; using clearly labelled fictional fallback.",flush=True)
        return fallback_package()
    prompt = """Create one original advertiser-friendly English YouTube Short about cats, dogs, or their interaction. Target 55 seconds and 105-130 spoken words. The first spoken line must hook viewers immediately. Build a visual or comedic pattern interrupt every 2-3 seconds, escalate the situation, deliver a clear payoff, and end with a question or visual loop that encourages replay. Use Google Search grounding for factual pet behavior/care claims; prefer veterinary schools and animal-welfare organizations. Avoid unsupported claims, medical advice, unsafe challenges, distress, fighting, dangerous handling, and breed stereotypes. If fictional comedy, clearly label it AI-generated fiction in the description. Never claim the images show the exact narrated event.
Return JSON only with: idea, title, description, script, hashtags, scenes, fact_check.
scenes: exactly 7 objects with caption (max 5 words), commons_query (simple searchable phrase for a relevant cat/dog photo), narration_segment. Each scene should have a distinct visual beat; use close-ups, reactions, movement, and changing camera distance to keep the edit lively. Make queries distinct and suitable for real photographs. fact_check: array of {claim, source_url, note}; use only URLs returned by Google Search grounding; empty array if no factual claims. Keep the script coherent, engaging, and natural."""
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
