import json, os, sys, time, subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parent
OUT = Path("output")
OUT.mkdir(exist_ok=True)
API_KEY = (os.environ.get("GEMINI_API_KEY") or "").strip()
MODEL = (os.environ.get("GEMINI_MODEL") or "gemini-3.5-flash-lite").strip()
NICHE = (os.environ.get("SHORTS_NICHE") or "animated POV mysteries, forbidden places, and hidden-history mini-stories").strip()
LANG = (os.environ.get("SHORTS_LANGUAGE") or "English").strip()
DURATION = int(os.environ.get("SHORTS_DURATION_SECONDS") or "55")
if not 30 <= DURATION <= 60:
    raise SystemExit("SHORTS_DURATION_SECONDS must be between 30 and 60.")

def http_json(url, data=None, headers=None, timeout=55):
    raw = None if data is None else json.dumps(data).encode()
    req = Request(url, data=raw, headers=headers or {}, method="GET" if data is None else "POST")
    try:
        with urlopen(req, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:3000]
        raise RuntimeError(f"HTTP {exc.code} from {exc.url.split('?')[0]}: {body}") from exc
    except URLError as exc:
        raise RuntimeError(f"Network error calling {url.split('?')[0]}: {exc.reason}") from exc

def youtube_signals():
    key = (os.environ.get("YOUTUBE_DATA_API_KEY") or "").strip()
    if not key:
        return {"available": False, "note": "YOUTUBE_DATA_API_KEY not configured; no live YouTube trend sampling."}
    params = urlencode({"part":"snippet", "q":NICHE, "type":"video", "order":"date", "maxResults":12, "key":key})
    try:
        data = http_json("https://www.googleapis.com/youtube/v3/search?" + params)
        return {"available": True, "items":[{"title":x["snippet"]["title"],"channel":x["snippet"]["channelTitle"],"publishedAt":x["snippet"]["publishedAt"],"description":x["snippet"].get("description","")[:250]} for x in data.get("items",[])]}
    except Exception as exc:
        return {"available": False, "error": str(exc)}

def gemini(prompt, max_tokens=2400, temperature=0.6, json_mode=False):
    if not API_KEY:
        raise RuntimeError("Missing GEMINI_API_KEY GitHub Actions secret. Add it in Settings > Secrets and variables > Actions.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    config = {"temperature":temperature,"maxOutputTokens":max_tokens}
    if json_mode:
        config["responseMimeType"] = "application/json"
    payload = {"contents":[{"role":"user","parts":[{"text":prompt}]}],"generationConfig":config}
    data = http_json(url, payload, {"Content-Type":"application/json", "x-goog-api-key": API_KEY})
    text = "".join(part.get("text","") for part in data.get("candidates",[{}])[0].get("content",{}).get("parts",[])).strip()
    if not text:
        raise RuntimeError("Gemini returned an empty response.")
    return text

def notify_telegram(message):
    token = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    chat_id = (os.environ.get("TELEGRAM_CHAT_ID") or "").strip()
    if not token or not chat_id:
        print("Telegram not configured; skipping notification.")
        return
    try:
        http_json(f"https://api.telegram.org/bot{token}/sendMessage", {"chat_id":chat_id,"text":message}, {"Content-Type":"application/json"})
    except Exception as exc:
        print("Telegram notification failed: " + str(exc))

def main():
    if not API_KEY:
        raise RuntimeError("Missing GEMINI_API_KEY GitHub Actions secret. Add it in Settings > Secrets and variables > Actions.")
    agents = json.loads((ROOT/"agents.json").read_text(encoding="utf-8"))["agents"]
    signals = youtube_signals()
    channel_learnings = "Channel baseline reviewed 2026-12-04: 10,106 lifetime views, 12 subscribers, 22 videos. Strongest lifetime-view formats in the connected channel snapshot: haunted-house mystery (1,728), Death Island / forbidden place (1,633), Great Pyramid POV history (1,151), Memories on Rice Paper (1,119), and Saydnaya POV (1,061). Treat these as historical format signals, not current trend metrics."
    context = {"channel":"FutureDecoded","channel_url":"https://youtube.com/@futuredecoded-q7u","niche":NICHE,"language":LANG,"target_seconds":DURATION,"format":"9:16 YouTube Short","public_youtube_signals":signals,"channel_historical_learnings":channel_learnings,"rules":["Original scripts only; no copying.","Never invent analytics, sources, factual claims or trend metrics.","Mark claims requiring verification.","Advertiser-friendly and useful content; no misleading clickbait.","This is a draft; never upload or publish."]}
    reports = []
    for index, agent in enumerate(agents, 1):
        prompt = f"""You are {agent['role']}, specialist {index} of 12 for FutureDecoded.
Mission: {agent['goal']}
Project context: {json.dumps(context, ensure_ascii=False)}
Produce concise expert recommendations for one original {DURATION}-second English YouTube Short. Clearly separate evidence from assumptions. Do not claim access to private YouTube Analytics or secret algorithm knowledge."""
        result = gemini(prompt)
        reports.append({"agent":agent["name"],"role":agent["role"],"output":result[:7000]})
        print(f"[{index}/12] {agent['role']} complete", flush=True)
        time.sleep(1)

    prompt = f"""Act as executive producer. Synthesize these 12 specialist reports into one complete, production-ready FutureDecoded Shorts package.
Context: {json.dumps(context, ensure_ascii=False)}
Reports: {json.dumps(reports, ensure_ascii=False)}
Return valid JSON only with keys: selected_idea, rationale, audience, evidence_and_uncertainty, script, storyboard, title, description, hashtags, fact_check, editing_notes, estimated_duration_seconds.
Requirements:
- English spoken script: 110-140 words, accurate, compelling and natural.
- storyboard: 6-10 objects, each with numeric start/end seconds, voiceover, visual_prompt, on_screen_caption. Cover the complete 30-60 sec duration.
- title <= 100 chars; description <= 4500 chars; hashtags array of 3-5 strings without #.
- fact_check array lists factual claims requiring verification; do not invent sources.
- visual_prompt is an editorial direction only. The current low-cost renderer produces animated typography, captions and narration, not custom AI images or footage.
- Keep monetization suitability and viewer retention in mind; do not promise views or revenue."""
    raw = gemini(prompt, max_tokens=6000, temperature=0.4, json_mode=True)
    try:
        production = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Gemini executive producer returned invalid JSON: " + str(exc)) from exc
    for key in ("script","storyboard","title","description"):
        if not production.get(key):
            raise RuntimeError("Production package missing required field: " + key)
    if len(str(production["script"]).split()) < 80:
        raise RuntimeError("Final narration is too short; expected a complete English Shorts script.")
    production["status"] = "draft_ready"
    production["approval_required"] = True
    production["publish_automatically"] = False

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-UTC")
    package = {"created_at":datetime.now(timezone.utc).isoformat(),"niche":NICHE,"duration_seconds":DURATION,"signals":signals,"status":"draft_only","specialist_reports":reports,"production":production}
    brief = OUT/f"shorts-{stamp}.json"
    brief.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT/"latest-production.json").write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
    md = [f"# FutureDecoded Shorts Draft — {stamp}", f"**Topic:** {production.get('selected_idea', NICHE)}", f"**Target:** {DURATION} seconds", "**Status:** Draft only. Human approval required. Not uploaded or published.", "", "## Script", production["script"], "", "## Fact check"]
    for claim in production.get("fact_check", []):
        md.append("- " + (json.dumps(claim, ensure_ascii=False) if isinstance(claim, dict) else str(claim)))
    md += ["", "## Storyboard"]
    for scene in production.get("storyboard", []):
        md.append(f"- {scene.get('start')}–{scene.get('end')}s — {scene.get('on_screen_caption','')} | {scene.get('visual_prompt','')}")
    md += ["", "## 12 specialist reviews"]
    for report in reports:
        md += ["", "### " + report["role"], report["output"]]
    (OUT/f"shorts-{stamp}.md").write_text("\n".join(md), encoding="utf-8")

    print("Production brief saved. Rendering vertical MP4...", flush=True)
    result = subprocess.run([sys.executable, "termux/render_short.py", str(brief), "--output", "output"])
    if result.returncode:
        raise RuntimeError("MP4 render failed; the JSON and Markdown brief remain in the artifact.")
    notify_telegram(f"FutureDecoded: a new English Shorts MP4 draft is ready. Topic: {production.get('selected_idea', NICHE)}. Draft only; review before any upload. Download the MP4 and brief from the GitHub Actions artifact.")
    print("MP4 and production brief generated. Nothing was uploaded or published.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("PIPELINE ERROR: " + str(exc), file=sys.stderr)
        sys.exit(1)
