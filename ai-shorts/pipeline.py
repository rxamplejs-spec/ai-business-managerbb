import json, os, re, sys, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
OUT = Path("output")
OUT.mkdir(exist_ok=True)
API_KEY = (os.environ.get("GEMINI_API_KEY") or "").strip()
MODEL = (os.environ.get("GEMINI_MODEL") or "").strip() or "gemini-2.5-flash"
NICHE = (os.environ.get("SHORTS_NICHE") or "").strip() or "AI, future technology, science breakthroughs, and surprising explainers"
LANG = (os.environ.get("SHORTS_LANGUAGE") or "").strip() or "English"
try:
    DURATION = int((os.environ.get("SHORTS_DURATION_SECONDS") or "").strip() or "55")
except ValueError as exc:
    raise SystemExit("SHORTS_DURATION_SECONDS must be an integer from 30 to 60.") from exc
if not 30 <= DURATION <= 60:
    raise SystemExit("SHORTS_DURATION_SECONDS must be between 30 and 60.")

def http_json(url, data=None, headers=None, timeout=45):
    raw = None if data is None else json.dumps(data).encode()
    req = Request(url, data=raw, headers=headers or {}, method="GET" if data is None else "POST")
    with urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))

def youtube_signals():
    key = (os.environ.get("YOUTUBE_DATA_API_KEY") or "").strip()
    if not key:
        return {"available": False, "note": "YOUTUBE_DATA_API_KEY not configured; trend signals are not live."}
    params = urlencode({"part":"snippet", "q":NICHE, "type":"video", "order":"date", "maxResults":12, "key":key})
    try:
        data = http_json("https://www.googleapis.com/youtube/v3/search?" + params)
        return {"available": True, "items":[{"title":x["snippet"]["title"],"description":x["snippet"].get("description","")[:300],"channel":x["snippet"]["channelTitle"],"publishedAt":x["snippet"]["publishedAt"]} for x in data.get("items",[])]}
    except Exception as e:
        return {"available": False, "error": str(e)}

def gemini(prompt, max_tokens=3500, temperature=0.65):
    if not API_KEY:
        raise RuntimeError("Missing GEMINI_API_KEY GitHub Actions secret. Add it in Settings > Secrets and variables > Actions.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"
    payload = {"contents":[{"role":"user","parts":[{"text":prompt}]}],"generationConfig":{"temperature":temperature,"maxOutputTokens":max_tokens}}
    data = http_json(url, payload, {"Content-Type":"application/json"})
    text = "".join(p.get("text","") for p in data.get("candidates",[{}])[0].get("content",{}).get("parts",[]))
    if not text.strip():
        raise RuntimeError("Gemini returned an empty response.")
    return text.strip()

def main():
    if not API_KEY:
        raise RuntimeError("Missing GEMINI_API_KEY GitHub Actions secret. Add it in Settings > Secrets and variables > Actions.")
    agents = json.loads((ROOT/"agents.json").read_text(encoding="utf-8"))["agents"]
    signals = youtube_signals()
    context = {"channel_niche":NICHE,"language":LANG,"target_duration_seconds":DURATION,"format":"YouTube Shorts 9:16", "business_objective":"sustainable views, audience retention, advertiser suitability, and monetization readiness", "target_audience":"English-speaking global viewers; prioritize US, UK, Canada, and Australia only as a packaging hypothesis, not an assumed analytics fact","youtube_signals":signals,"rules":["Be original; do not copy competitor scripts.","Do not invent analytics, sources, facts or trend metrics.","Mark unsupported factual claims for human review.","This is a draft. Do not upload or publish.","Optimize for sustainable views and monetization readiness, but never promise virality, revenue, or RPM.","Avoid reused-content patterns, low-effort slideshows, copied scripts, unlicensed clips, and mass-produced repetitive formats.","Prefer original explainers with clear viewer value, strong retention, advertiser-friendly framing, and repeatable series potential."]}
    outputs = []
    for i, agent in enumerate(agents, 1):
        prior = "\n\n".join(f"{x['role']}:\n{x['output']}" for x in outputs[-5:])
        prompt = f"""You are {agent['role']}, specialist {i} of 12 in a professional YouTube Shorts studio.
Mission: {agent['goal']}
Project brief: {json.dumps(context, ensure_ascii=False)}
Previous specialist outputs (if any):\n{prior or 'None'}
Produce all viewer-facing content in {LANG}; write concise, actionable production notes in English. For the script/storyboard, target {DURATION} seconds. Separate verified facts from assumptions. This is draft-only; never claim to have generated media or published a video."""
        result = gemini(prompt)
        outputs.append({"agent":agent["name"],"role":agent["role"],"output":result})
        print(f"[{i}/12] {agent['role']} complete", flush=True)
        time.sleep(1)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-UTC")
    package = {"created_at":datetime.now(timezone.utc).isoformat(),"niche":NICHE,"duration_seconds":DURATION,"signals":signals,"status":"draft_only","agents":outputs}
    (OUT/f"shorts-{stamp}.json").write_text(json.dumps(package,ensure_ascii=False,indent=2),encoding="utf-8")
    md = [f"# Daily Shorts Draft — {stamp}",f"**Topic:** {NICHE}",f"**Target duration:** {DURATION}s","**Status:** Draft only — not uploaded or published."]
    for x in outputs:
        md += ["",f"## {x['role']}",x["output"]]
    (OUT/f"shorts-{stamp}.md").write_text("\n".join(md),encoding="utf-8")
    notify_telegram(f"A new {DURATION}-second English Shorts draft is ready.\nNiche: {NICHE}\nStatus: draft only — not published.\nReview the output artifact in GitHub Actions.")
    print(f"Saved output/shorts-{stamp}.json and .md")

def notify_telegram(message):
    token, chat_id = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip(), (os.environ.get("TELEGRAM_CHAT_ID") or "").strip()
    if not token or not chat_id:
        print("Telegram not configured; skipping notification.")
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        http_json(url, {"chat_id":chat_id,"text":message}, {"Content-Type":"application/json"})
    except Exception as e:
        print(f"Telegram notification failed: {e}")

if __name__ == "__main__":
    try: main()
    except Exception as exc:
        print(f"PIPELINE ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
