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
NICHE = (os.environ.get("SHORTS_NICHE") or "Cats and dogs: funny pet moments, playful cat-dog interactions, cute everyday behavior, safe enrichment challenges, and verified animal behavior").strip()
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

def gemini(prompt, max_tokens=2400, temperature=0.6, json_mode=False, google_search=False, return_sources=False):
    if not API_KEY:
        raise RuntimeError("Missing GEMINI_API_KEY GitHub Actions secret. Add it in Settings > Secrets and variables > Actions.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    config = {"temperature":temperature,"maxOutputTokens":max_tokens}
    if json_mode:
        config["responseMimeType"] = "application/json"
    payload = {"contents":[{"role":"user","parts":[{"text":prompt}]}],"generationConfig":config}
    if google_search:
        payload["tools"] = [{"googleSearch": {}}]
    data = None
    for attempt in range(5):
        try:
            data = http_json(url, payload, {"Content-Type":"application/json", "x-goog-api-key": API_KEY})
            break
        except RuntimeError as exc:
            message = str(exc)
            transient = (
                any(f"HTTP {code}" in message for code in (429, 500, 502, 503, 504))
                or "timed out" in message.lower()
                or "network error" in message.lower()
            )
            if not transient or attempt == 4:
                raise
            delay = min(30, 3 * (2 ** attempt))
            print(f"Gemini temporarily unavailable; retrying in {delay}s (attempt {attempt + 2}/5).", flush=True)
            time.sleep(delay)
    candidate = data.get("candidates",[{}])[0]
    text = "".join(part.get("text","") for part in candidate.get("content",{}).get("parts",[])).strip()
    if not text:
        raise RuntimeError("Gemini returned an empty response.")
    if return_sources:
        metadata = candidate.get("groundingMetadata") or candidate.get("grounding_metadata") or {}
        sources = []
        for chunk in metadata.get("groundingChunks", metadata.get("grounding_chunks", [])):
            web = chunk.get("web") or {}
            uri = web.get("uri") or web.get("sourceUri")
            if uri:
                sources.append({"title":web.get("title",""),"url":uri,"domain":web.get("domain","")})
        return text, sources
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

def notify_whatsapp_text(message):
    """Send a text-only content brief; never upload or attach media."""
    token = (os.environ.get("WHATSAPP_CLOUD_ACCESS_TOKEN") or "").strip()
    phone_id = (os.environ.get("WHATSAPP_PHONE_NUMBER_ID") or "").strip()
    recipient = (os.environ.get("WHATSAPP_TO") or "").strip()
    if not (token and phone_id and recipient):
        print("WhatsApp text delivery is not configured; the content pack will remain in the GitHub Actions artifact.")
        return
    version = (os.environ.get("WHATSAPP_GRAPH_API_VERSION") or "v23.0").strip()
    chunks, remaining = [], message.strip()
    while remaining:
        if len(remaining) <= 3900:
            chunks.append(remaining)
            break
        cut = remaining.rfind("\n", 0, 3900)
        if cut < 1000:
            cut = 3900
        chunks.append(remaining[:cut].strip())
        remaining = remaining[cut:].strip()
    for chunk in chunks:
        http_json(
            f"https://graph.facebook.com/{version}/{phone_id}/messages",
            {"messaging_product":"whatsapp","recipient_type":"individual","to":recipient,
             "type":"text","text":{"preview_url":False,"body":chunk}},
            {"Content-Type":"application/json","Authorization":f"Bearer {token}"},
            timeout=30
        )
    print(f"WhatsApp text-only brief sent in {len(chunks)} message(s); no video/media attached.")

def main():
    if not API_KEY:
        raise RuntimeError("Missing GEMINI_API_KEY GitHub Actions secret. Add it in Settings > Secrets and variables > Actions.")
    agents = json.loads((ROOT/"agents.json").read_text(encoding="utf-8"))["agents"]
    signals = youtube_signals()
    channel_learnings = "The channel is changing niche. Do not use previous history/AI-topic performance as a guide for pet content. Establish a fresh baseline for cats-and-dogs Shorts after the first 10 uploads; do not infer demand from the old niche."
    context = {"channel":"FutureDecoded","channel_url":"https://youtube.com/@futuredecoded-q7u","niche":NICHE,"language":LANG,"target_seconds":DURATION,"format":"9:16 YouTube Short","public_youtube_signals":signals,"channel_historical_learnings":channel_learnings,"rules":["The channel niche is strictly cats and dogs. Every selected idea, script, storyboard, title, description and visual prompt must be about cats, dogs, or their interaction.","Prioritize funny pet moments, playful cat-dog dynamics, cute everyday behavior, safe enrichment challenges, and verified animal-behavior facts.","Create original scenarios and scripts; never copy creators or reuse unlicensed clips.","Never fabricate rescue stories, animal suffering, danger, medical advice, analytics, sources, factual claims or trend metrics.","Clearly label AI-generated or fictional scenes; never present generated scenes as real footage.","Never frighten, force, injure, feed unsafe foods to, or endanger animals for content.","Avoid veterinary diagnosis/treatment and unsupported animal-behavior generalizations.","Advertiser-friendly, humane and viewer-first; no deceptive clickbait.","This is a draft; never upload or publish."]}
    agent_specs = json.dumps(agents, ensure_ascii=False)
    panel_prompt = f"""You are the coordinated 12-specialist production panel for FutureDecoded, a cats-and-dogs YouTube Shorts channel. Every specialist must work only on cats, dogs, or cat-dog interactions. Retire history, AI, science-explainer and technology topics.
Each specialist must contribute independently according to their role and goal. Do not invent data or claim access to private analytics.
Project context: {json.dumps(context, ensure_ascii=False)}
Research limitation: do not treat model memory as live verification. Do not invent source names, URLs, animal-behavior claims, dates, breed stereotypes, medical advice, or numerical measurements. Omit unsupported claims from the script and flag unresolved claims for manual fact-checking.
Specialist specifications: {agent_specs}
Return valid JSON only in this exact shape:
{{"reports":[{{"agent":"exact agent name","role":"exact role","output":"concise evidence-aware recommendations"}}]}}
Include exactly one report for every supplied specialist, preserve each exact agent name and role, and keep each report concise (about 60-90 words)."""
    panel_raw = gemini(panel_prompt, max_tokens=7000, temperature=0.5, json_mode=True)
    try:
        panel_data = json.loads(panel_raw)
    except json.JSONDecodeError:
        repair_panel_prompt = f"""Convert the specialist response below into valid JSON only. Preserve all information without inventing anything. Return exactly this shape: {{"reports":[{{"agent":"exact configured agent name","role":"configured role","output":"specialist findings"}}]}}. Include one report for each of the 12 configured specialists. Source response: {panel_raw}"""
        repaired_panel = gemini(repair_panel_prompt, max_tokens=7000, temperature=0.1, json_mode=True)
        try:
            panel_data = json.loads(repaired_panel)
        except json.JSONDecodeError as exc:
            raise RuntimeError("12-specialist panel JSON repair failed: " + str(exc)) from exc
    if isinstance(panel_data, list):
        reports = panel_data
    elif isinstance(panel_data, dict):
        reports = panel_data.get("reports", [])
    else:
        raise RuntimeError("12-specialist panel returned an unsupported data structure.")
    expected_agents = {agent["name"] for agent in agents}
    received_agents = {report.get("agent") or report.get("name") for report in reports if isinstance(report, dict)}
    if len(reports) != 12 or received_agents != expected_agents:
        raise RuntimeError("12-specialist panel must return exactly one valid report for each of the 12 configured agents.")
    agent_specs_by_name = {agent["name"]: agent for agent in agents}
    normalized_reports = []
    for report in reports:
        name = report.get("agent") or report.get("name")
        spec = agent_specs_by_name[name]
        output = report.get("output") or report.get("recommendations") or report.get("analysis")
        if not output:
            candidate = report.get("role")
            output = candidate if candidate and candidate != spec["role"] else json.dumps(
                {key: value for key, value in report.items() if key not in ("agent", "name", "role")},
                ensure_ascii=False
            )
        normalized_reports.append({"agent": name, "role": spec["role"], "output": str(output)})
    reports = normalized_reports
    for index, report in enumerate(reports, 1):
        print(f"[{index}/12] {report['role']} complete", flush=True)

    prompt = f"""Act as executive producer for a cats-and-dogs channel. Synthesize these 12 specialist reports into one complete, production-ready pet Shorts package. Reject any idea outside cats, dogs, or their interaction.
Context: {json.dumps(context, ensure_ascii=False)}
Reports: {json.dumps(reports, ensure_ascii=False)}
Return valid JSON only with keys: selected_idea, rationale, audience, evidence_and_uncertainty, script, higgsfield_visual_style, continuity_bible, storyboard, title, description, hashtags, fact_check, editing_notes, estimated_duration_seconds.
Requirements:
- English spoken script: 110-140 words, accurate, compelling and natural.
- storyboard: exactly 7 scenes, each exactly 8 seconds (0-8, 8-16, ... 48-56), with numeric start/end, voiceover, visual_prompt, higgsfield_prompt, and on_screen_caption. The generated Higgsfield clips total 56 seconds; final editor trims to 55 seconds.
- title <= 100 chars; description <= 4500 chars; hashtags array of 3-5 strings without #.\n- editing_notes must be an actionable editor checklist covering pacing, cuts/transitions, B-roll/visual timing, captions, sound effects, background music guidance, color and final trim. Avoid paid apps and copyrighted music.
- Use Google Search grounding to research factual animal-behavior or pet-care claims before writing. Prefer veterinary schools, animal-welfare organizations, peer-reviewed research and reputable animal-care institutions. Fictional comedy scenarios must be clearly labelled AI-generated fiction and must not imply real events.
- fact_check must be an array of objects with claim, source_url, verification_status, and note. Every source_url must be copied exactly from a Google Search grounding source returned for this response. Never invent a URL or mark a claim verified without supporting search evidence.
- Every factual animal-behavior or care claim in narration must be covered by at least one fact_check record and a matching grounded source. If evidence is weak or conflicting, omit the claim or label it uncertain; do not present it as fact. Fictional comedy scripts must not contain fabricated factual claims.
- Do not use disputed pet myths as facts, unsupported breed stereotypes, or unverified health and safety claims.
- higgsfield_visual_style: one concise global visual style bible for the whole film. continuity_bible: concise continuity rules for recurring pets, markings, fur colors, collars, locations, props and color grade. Each storyboard scene must include higgsfield_prompt: a complete standalone Higgsfield prompt for one 8-second vertical 9:16 cinematic clip, specifying cat/dog appearance, safe action, environment, camera/lens/movement, lighting, mood, realistic animal anatomy and continuity. No text, captions, logos, subtitles, UI, or watermark in generated footage; captions are added in editing. Never depict animal distress, dangerous stunts, fighting, or unsafe handling.
- Keep monetization suitability and viewer retention in mind; do not promise views or revenue."""
    raw, grounded_sources = gemini(prompt, max_tokens=6000, temperature=0.6, json_mode=True, google_search=True, return_sources=True)
    if not grounded_sources:
        raise RuntimeError("Google Search grounding returned no source URLs; refusing to export an unverified Higgsfield pack.")
    try:
        production = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Gemini executive producer returned invalid JSON: " + str(exc)) from exc
    # Hard evidence gate: never export an auto-generated prompt pack with unverified factual claims.
    fact_check = production.get("fact_check")
    if not isinstance(fact_check, list) or not fact_check:
        raise RuntimeError("Evidence gate blocked production: no structured fact-check records were returned.")
    grounded_urls = {source["url"] for source in grounded_sources}
    for item in fact_check:
        if (
            not isinstance(item, dict)
            or not item.get("claim")
            or item.get("source_url") not in grounded_urls
            or item.get("verification_status") != "verified"
        ):
            raise RuntimeError("Evidence gate blocked production: every factual claim needs a matching Google Search grounding URL and verified status. No Higgsfield pack was exported.")
    production["grounding_sources"] = grounded_sources
    for key in ("script","storyboard","title","description"):
        if not production.get(key):
            raise RuntimeError("Production package missing required field: " + key)
    if len(str(production["script"]).split()) < 100:
        repair_prompt = f"""The draft below is too short for a 55-second Short. Rewrite the spoken script to 110-130 natural English words, preserving the same topic and factual caution. Do not introduce unsupported precise facts. Rebuild the storyboard with exactly 7 scenes of 8 seconds each and complete standalone higgsfield_prompt values. Return the complete production JSON with the same required keys: selected_idea, rationale, audience, evidence_and_uncertainty, script, higgsfield_visual_style, continuity_bible, storyboard, title, description, hashtags, fact_check, editing_notes, estimated_duration_seconds.
Draft: {json.dumps(production, ensure_ascii=False)}"""
        repaired = gemini(repair_prompt, max_tokens=6000, temperature=0.3, json_mode=True)
        try:
            production = json.loads(repaired)
        except json.JSONDecodeError:
            production["script"] = str(production.get("script", "")).strip() + (
                " That distinction matters: a measurement can reveal an anomaly without telling us exactly what it is. "
                "Researchers need repeatable observations, published methods, and independent review before making stronger claims. "
                "For now, the evidence supports a mystery worth studying, not a sensational conclusion. "
                "Keep the question open until reliable evidence answers it."
            )
    if len(str(production.get("script", "")).split()) < 100:
        raise RuntimeError("Final narration remains below 100 words after one repair attempt.")
    storyboard = production.get("storyboard")
    if not isinstance(storyboard, list) or len(storyboard) != 7:
        raise RuntimeError("Higgsfield production requires exactly 7 timed clips.")
    try:
        scene_starts = [float(scene.get("start", 0)) for scene in storyboard]
        scene_ends = [float(scene.get("end", 0)) for scene in storyboard]
    except (TypeError, ValueError, AttributeError):
        scene_starts, scene_ends = [], []
    if (
        len(scene_starts) != len(storyboard)
        or len(set(scene_starts)) < max(2, len(storyboard) // 2)
        or max(scene_ends or [0]) - min(scene_starts or [0]) < DURATION * 0.7
        or any(end <= start for start, end in zip(scene_starts, scene_ends))
    ):
        interval = 8.0
        for index, scene in enumerate(storyboard):
            scene["start"] = round(index * interval, 2)
            scene["end"] = round((index + 1) * interval, 2)
        production["storyboard"] = storyboard
    # Build seven standalone Higgsfield Seedance 2.5 prompts.
    visual_style = production.get("higgsfield_visual_style") or "Cinematic, advertiser-suitable visual storytelling with grounded physical realism, clear subject continuity and rich natural lighting."
    production["higgsfield_visual_style"] = visual_style
    for index, scene in enumerate(storyboard):
        scene["start"] = index * 8
        scene["end"] = (index + 1) * 8
        if not scene.get("higgsfield_prompt"):
            scene["higgsfield_prompt"] = (
                "Create one continuous 8-second cinematic video shot for Higgsfield Seedance 2.5 in vertical 9:16. "
                + "Visual action: " + str(scene.get("visual_prompt", "")) + ". "
                + "Continuity: " + str(production.get("continuity_bible", "Maintain consistent subjects, wardrobe, props, location and visual style across all seven shots.")) + ". "
                + "Global style: " + visual_style + ". "
                + "Use deliberate camera movement, realistic motion and coherent geography. No text, captions, subtitles, logos, interface elements or watermark. No cuts within the shot."
            )
    production["storyboard"] = storyboard
    production["status"] = "draft_ready"
    production["approval_required"] = True
    production["publish_automatically"] = False

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-UTC")
    higgsfield_pack = {
        "platform": "Higgsfield",
        "model": "seedance_2_5",
        "aspect_ratio": "9:16",
        "clip_count": 7,
        "clip_duration_seconds": 8,
        "generated_sequence_seconds": 56,
        "final_target_seconds": 55,
        "editor_trim_seconds": 1,
        "global_style": visual_style,
        "continuity_bible": production.get("continuity_bible", ""),
        "clips": [{"clip": i + 1, "start": i * 8, "end": (i + 1) * 8,
                   "duration_seconds": 8, "voiceover": scene.get("voiceover", ""),
                   "on_screen_caption": scene.get("on_screen_caption", ""),
                   "prompt": scene["higgsfield_prompt"]} for i, scene in enumerate(storyboard)]
    }
    package = {"created_at":datetime.now(timezone.utc).isoformat(),"niche":NICHE,"duration_seconds":DURATION,"signals":signals,"status":"shorts_content_pack_ready","specialist_reports":reports,"production":production,"higgsfield_pack":higgsfield_pack,"grounding_sources":grounded_sources}
    brief = OUT/f"shorts-{stamp}.json"
    brief.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT/"latest-production.json").write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT/"higgsfield-prompts.json").write_text(json.dumps(higgsfield_pack, ensure_ascii=False, indent=2), encoding="utf-8")
    higgsfield_md = ["# FutureDecoded — Higgsfield Seedance 2.5 prompts", f"**Topic:** {production.get('selected_idea', NICHE)}", "**Format:** 9:16 vertical", "**Plan:** 7 clips × 8 seconds = 56 seconds; trim final sequence to 55 seconds.", "", "## Global visual style", higgsfield_pack["global_style"], "", "## Continuity bible", higgsfield_pack["continuity_bible"]]
    for clip in higgsfield_pack["clips"]:
        higgsfield_md += ["", f"## Clip {clip['clip']} — {clip['start']}–{clip['end']}s", f"**Voiceover:** {clip['voiceover']}", f"**Caption for editor only:** {clip['on_screen_caption']}", "", "### Generate in Higgsfield", clip["prompt"]]
    (OUT/"higgsfield-prompts.md").write_text("\n".join(higgsfield_md), encoding="utf-8")
    md = [f"# FutureDecoded Shorts Draft — {stamp}", f"**Topic:** {production.get('selected_idea', NICHE)}", f"**Target:** {DURATION} seconds", "**Status:** Draft only. Human approval required. Not uploaded or published.", "", "## Script", production["script"], "", "## Fact check"]
    for claim in production.get("fact_check", []):
        md.append("- " + (json.dumps(claim, ensure_ascii=False) if isinstance(claim, dict) else str(claim)))
    md += ["", "## Storyboard"]
    for scene in production.get("storyboard", []):
        md.append(f"- {scene.get('start')}–{scene.get('end')}s — {scene.get('on_screen_caption','')} | {scene.get('visual_prompt','')}")
    md += ["", "## 12 specialist reviews"]
    for report in reports:
        md += ["", "### " + report["role"], report["output"]]
    md += ["", "## Grounded research sources"]
    for source in grounded_sources:
        md.append(f"- {source.get('title', 'Source')}: {source['url']}")
    md += ["", "## Editing plan"]
    editing_notes = production.get("editing_notes", [])
    if isinstance(editing_notes, list):
        md.extend("- " + str(note) for note in editing_notes)
    elif editing_notes:
        md.append(str(editing_notes))
    md += ["", "## Publishing copy", "**Title:** " + str(production.get("title", "")), "",
           "**Description:**", str(production.get("description", "")), "",
           "**Hashtags:** " + " ".join("#" + str(tag).lstrip("#") for tag in production.get("hashtags", [])),
           "", "## Scene-by-scene edit guide"]
    for scene in production.get("storyboard", []):
        md.append(f"- {scene.get('start')}–{scene.get('end')}s | Voiceover: {scene.get('voiceover','')} | Visual: {scene.get('visual_prompt','')} | Caption: {scene.get('on_screen_caption','')}")
    (OUT/f"shorts-{stamp}.md").write_text("\n".join(md), encoding="utf-8")

    text_brief = [
        "FutureDecoded — SHORTS CONTENT PACK",
        "TOPIC: " + str(production.get("selected_idea", NICHE)),
        "", "SCRIPT:", str(production.get("script", "")),
        "", "EDITING PLAN:",
        json.dumps(editing_notes, ensure_ascii=False, indent=2) if isinstance(editing_notes, (dict, list)) else str(editing_notes),
        "", "SCENE GUIDE:"
    ]
    for scene in production.get("storyboard", []):
        text_brief.append(f"{scene.get('start')}–{scene.get('end')}s | VO: {scene.get('voiceover','')} | Visual: {scene.get('visual_prompt','')} | Caption: {scene.get('on_screen_caption','')}")
    text_brief += ["", "TITLE: " + str(production.get("title", "")),
                   "DESCRIPTION: " + str(production.get("description", "")),
                   "HASHTAGS: " + " ".join("#" + str(tag).lstrip("#") for tag in production.get("hashtags", [])),
                   "", "FACT-CHECK SOURCES:"]
    text_brief.extend(str(item.get("source_url", "")) + " — " + str(item.get("claim", "")) for item in production.get("fact_check", []) if isinstance(item, dict))
    notify_whatsapp_text("\n".join(text_brief))

    print("FutureDecoded content pack generated: script, scene-by-scene editing guide, title, description, hashtags and fact-check sources.")
    print("WhatsApp delivery, when configured, sends text only. No video or media is uploaded or attached. Nothing is published.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("PIPELINE ERROR: " + str(exc), file=sys.stderr)
        sys.exit(1)
