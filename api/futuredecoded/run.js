const CHANNEL_URL = "https://youtube.com/@futuredecoded-q7u";
const MODEL = process.env.GEMINI_MODEL || "gemini-3.5-flash-lite";
const NICHE = "AI-selected high-potential English Shorts niche; compare historical mysteries, animated POV storytelling, science curiosities, technology and AI explainers, and other advertiser-suitable formats before choosing.";
const CHANNEL_LEARNINGS = "Verified channel snapshot 2026-12-04: 10,106 lifetime views, 12 subscribers, 22 published videos. Last-30-day connected Analytics sample: 6 views across 5 video-day rows, too small to infer a stable trend. Strongest lifetime-view formats in the channel snapshot: haunted-house mystery (1,728), Death Island / forbidden place (1,633), Great Pyramid POV history (1,151), Memories on Rice Paper (1,119), and Saydnaya POV (1,061). Treat lifetime leaders as historical creative signals only; do not assume they represent current demand.";
const MAX_BODY = 12000;

function json(res, data, status = 200) {
  res.statusCode = status;
  res.setHeader("content-type", "application/json; charset=utf-8");
  res.setHeader("cache-control", "no-store");
  res.end(JSON.stringify(data));
}

function safeEqual(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

async function youtubeContext(apiKey) {
  if (!apiKey) return { available: false, note: "YOUTUBE_DATA_API_KEY is not configured; public trend sampling is unavailable." };
  const channelUrl = new URL("https://www.googleapis.com/youtube/v3/channels");
  channelUrl.search = new URLSearchParams({ part: "snippet,statistics,contentDetails", forHandle: "@futuredecoded-q7u", key: apiKey });
  const channelResponse = await fetch(channelUrl, { signal: AbortSignal.timeout(12000) });
  const channelData = await channelResponse.json();
  if (!channelResponse.ok) throw new Error("YouTube channel lookup failed: " + (channelData?.error?.message || channelResponse.status));
  const channel = channelData.items?.[0];
  if (!channel) return { available: true, channel_found: false, note: "The YouTube API did not resolve the configured handle." };

  const searchUrl = new URL("https://www.googleapis.com/youtube/v3/search");
  searchUrl.search = new URLSearchParams({
    part: "snippet", type: "video", order: "viewCount", maxResults: "12",
    publishedAfter: new Date(Date.now() - 30 * 86400000).toISOString(),
    q: "animated mystery shorts history science technology AI", key: apiKey
  });
  const searchResponse = await fetch(searchUrl, { signal: AbortSignal.timeout(12000) });
  const searchData = await searchResponse.json();
  if (!searchResponse.ok) throw new Error("YouTube trend lookup failed: " + (searchData?.error?.message || searchResponse.status));
  return {
    available: true,
    channel: {
      title: channel.snippet?.title || "FutureDecoded",
      description: (channel.snippet?.description || "").slice(0, 1200),
      subscriber_count: channel.statistics?.subscriberCount || null,
      total_views: channel.statistics?.viewCount || null,
      video_count: channel.statistics?.videoCount || null
    },
    recent_high_view_search_sample: (searchData.items || []).map(item => ({
      title: item.snippet?.title || "",
      channel: item.snippet?.channelTitle || "",
      published_at: item.snippet?.publishedAt || "",
      description: (item.snippet?.description || "").slice(0, 240),
      video_id: item.id?.videoId || ""
    }))
  };
}

export default async function handler(request, response) {
  if (request.method !== "POST") return json(response, { error: "Method not allowed. Use POST." }, 405);
  const expected = process.env.FUTUREDECODED_AGENT_TOKEN;
  const supplied = (request.headers.authorization || "").replace(/^Bearer\s+/i, "");
  if (!expected || !safeEqual(supplied, expected)) return json(response, { error: "Unauthorized. Configure FUTUREDECODED_AGENT_TOKEN in Vercel and send it as a Bearer token." }, 401);

  const declaredLength = Number(request.headers["content-length"] || 0);
  if (declaredLength > MAX_BODY) return json(response, { error: "Request too large." }, 413);
  let body;
  try {
    body = request.body && typeof request.body === "object"
      ? request.body
      : JSON.parse(typeof request.body === "string" ? request.body : "{}");
  } catch {
    return json(response, { error: "Invalid JSON body." }, 400);
  }
  if (body.channel_url && body.channel_url !== CHANNEL_URL) return json(response, { error: "This endpoint is configured only for FutureDecoded." }, 400);

  const geminiKey = process.env.GEMINI_API_KEY;
  if (!geminiKey) return json(response, { error: "AI is not configured yet. Add GEMINI_API_KEY as an encrypted Vercel environment variable." }, 503);

  try {
    const youtube = await youtubeContext(process.env.YOUTUBE_DATA_API_KEY || "");
    const prompt = `You are the FutureDecoded Shorts editorial and production team. Work as 12 coordinated specialists: Trend Scout, Market & Monetization Analyst, Retention Analyst, Audience Strategist, Idea Director, Fact Checker, Hook Writer, English Scriptwriter, Storyboard Artist, Visual Director, Editor/Sound Director, and Quality/SEO Reviewer.

Channel: FutureDecoded
Channel URL: ${CHANNEL_URL}
Format: English YouTube Short, 9:16, 30-60 seconds (target 55 seconds).
Preferred niche: ${NICHE}
Historical channel learnings: ${CHANNEL_LEARNINGS}
Goal: sustainable views, audience retention, originality, advertiser suitability, and monetization readiness. Compare at least 4 candidate formats, score demand and competition using current grounded evidence, then select the strongest repeatable option. Do not automatically keep the channel in its existing niche. Avoid directing content specifically at children unless evidence strongly supports it and all child-directed compliance implications are explicitly considered.
Live/public context: ${JSON.stringify(youtube)}
Rules:
- Use Google Search grounding to research the selected topic; prefer official institutions, peer-reviewed research, reputable museums and established publishers.
- Do not invent private YouTube Analytics metrics, view counts, or audience demographics.
- Every factual claim in the script must be supported by a source returned in groundingMetadata. If evidence is weak or conflicting, omit the claim or label it uncertain.
- Public channel statistics are not private YouTube Analytics. Clearly state that private analytics require YouTube OAuth and owner authorization.
- Prefer a distinct, visually explainable topic and a strong honest hook; no misleading clickbait.
- Script must be natural spoken English, about 110-140 words, timed for 50-60 seconds.
- Provide exactly 7 timed storyboard scenes, each exactly 8 seconds (0-8 through 48-56), with original visual direction, caption, and a complete standalone Higgsfield Seedance 2.5 video prompt.
- No copyrighted clips, copyrighted music, or copied competitor scripts.
- Each higgsfield_prompt must be a complete 8-second vertical 9:16 cinematic prompt with subject, action, environment, camera movement, lens, lighting, atmosphere, realistic motion and continuity. No generated text, subtitles, logos, UI or captions; add captions in editing.
- Do not claim an MP4 has been rendered. Return a Higgsfield-ready prompt package only.
- Never upload or publish. Human approval is mandatory.
Return valid JSON only, with keys: status, selected_idea, rationale, audience, evidence_and_uncertainty, scorecard (demand, competition_opportunity, advertiser_suitability, repeatability, production_feasibility each 1-10 with explanation), hooks (3), chosen_hook, script, higgsfield_visual_style, continuity_bible, storyboard (array of {start,end,voiceover,visual_prompt,higgsfield_prompt,on_screen_caption}), title, description, hashtags (array), fact_check (array of {claim,source_url,verification_status,note}), editing_notes, estimated_duration_seconds, approval_required, publish_automatically.
Set status to "draft_ready"; approval_required true; publish_automatically false.`;

    const upstream = await fetch("https://generativelanguage.googleapis.com/v1beta/models/" + encodeURIComponent(MODEL) + ":generateContent?key=" + encodeURIComponent(geminiKey), {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        contents: [{ role: "user", parts: [{ text: prompt }] }],
        generationConfig: { temperature: 0.65, maxOutputTokens: 6000, responseMimeType: "application/json" },
        tools: [{ googleSearch: {} }]
      }),
      signal: AbortSignal.timeout(55000)
    });
    const payload = await upstream.json();
    if (!upstream.ok) return json(response, { error: "Gemini request failed.", provider_status: upstream.status, details: payload?.error?.message || "Unknown provider error." }, 502);
    const candidate = payload?.candidates?.[0] || {};
    const text = (candidate?.content?.parts || []).map(part => part.text || "").join("").trim();
    if (!text) return json(response, { error: "Gemini returned an empty response." }, 502);
    const grounding = candidate.groundingMetadata || {};
    const grounding_sources = (grounding.groundingChunks || []).map(chunk => chunk.web || {}).filter(web => web.uri).map(web => ({title:web.title || "",url:web.uri,domain:web.domain || ""}));
    if (!grounding_sources.length) return json(response, { error: "Evidence gate blocked production: Google Search returned no grounding sources." }, 422);
    let production;
    try { production = JSON.parse(text); }
    catch { return json(response, { error: "AI returned malformed JSON.", raw_output: text.slice(0, 12000) }, 502); }
    const groundedUrls = new Set(grounding_sources.map(source => source.url));
    if (!Array.isArray(production.storyboard) || production.storyboard.length !== 7 || production.storyboard.some(scene => !scene || typeof scene.higgsfield_prompt !== "string" || !scene.higgsfield_prompt.trim())) {
      return json(response, { error: "Production validation failed: exactly seven complete Higgsfield scene prompts are required.", grounding_sources }, 422);
    }
    const factCheck = production.fact_check;
    if (!Array.isArray(factCheck) || !factCheck.length || factCheck.some(item => !item || !item.claim || item.verification_status !== "verified" || !groundedUrls.has(item.source_url))) {
      return json(response, { error: "Evidence gate blocked production: every factual claim needs a matching Google Search source URL and verified status.", grounding_sources }, 422);
    }

    if (request.query?.format === "whatsapp" || new URL(request.url, "https://localhost").searchParams.get("format") === "whatsapp") {
      const p = production;
      const lines = [
        "FUTUREDECODED — SHORTS DRAFT",
        "",
        "IDEA: " + (p.selected_idea || ""),
        "TITLE: " + (p.title || ""),
        "",
        "SCRIPT:",
        p.script || "",
        "",
        "DESCRIPTION:",
        p.description || "",
        "",
        "HASHTAGS:",
        Array.isArray(p.hashtags) ? p.hashtags.join(" ") : "",
        "",
        "EDIT / MONTAGE PLAN:",
        p.editing_notes || "",
        "",
        "SCENES:"
      ];
      for (const [i, scene] of (p.storyboard || []).entries()) {
        lines.push(
          (i + 1) + ". " + (scene.start || (i * 8)) + "-" + (scene.end || ((i + 1) * 8)) + "s",
          "VO: " + (scene.voiceover || ""),
          "VISUAL: " + (scene.visual_prompt || ""),
          "CAPTION: " + (scene.on_screen_caption || ""),
          "GENERATION PROMPT: " + (scene.higgsfield_prompt || ""),
          ""
        );
      }
      lines.push("SOURCES:", ...grounding_sources.map(s => (s.title ? s.title + " — " : "") + s.url));
      lines.push("", "STATUS: Draft only. Human review required. Nothing has been published.");
      // MacroDroid Webhook trigger accepts an HTTP POST body and can save it to the configured string variable.
      const macroWebhook = process.env.FUTUREDECODED_WEBHOOK_URL;
      let whatsappDelivery = { sent: false, reason: "FUTUREDECODED_WEBHOOK_URL is not configured." };
      if (macroWebhook) {
        const compact = [
          "FUTUREDECODED — SHORTS DRAFT",
          "IDEA: " + (p.selected_idea || ""),
          "TITLE: " + (p.title || ""),
          "",
          "SCRIPT:",
          p.script || "",
          "",
          "DESCRIPTION:",
          p.description || "",
          "",
          "HASHTAGS: " + (Array.isArray(p.hashtags) ? p.hashtags.join(" ") : ""),
          "",
          "EDIT / MONTAGE:",
          p.editing_notes || "",
          "",
          "SCENE PLAN:",
          ...(p.storyboard || []).map((scene, i) => (i + 1) + ") " + (scene.start || i * 8) + "-" + (scene.end || (i + 1) * 8) + "s — " + (scene.visual_prompt || scene.on_screen_caption || "")),
          "",
          "STATUS: Draft only. Review required; nothing is published."
        ].join("\\n").slice(0, 3500);
        try {
          const hookResponse = await fetch(macroWebhook, {
            method: "POST",
            headers: { "content-type": "text/plain; charset=utf-8" },
            body: compact,
            signal: AbortSignal.timeout(12000)
          });
          whatsappDelivery = { sent: hookResponse.ok, status: hookResponse.status, reason: hookResponse.ok ? "MacroDroid accepted the webhook request." : "MacroDroid webhook rejected the request." };
        } catch (hookError) {
          whatsappDelivery = { sent: false, reason: String(hookError?.message || hookError) };
        }
      }
      response.statusCode = whatsappDelivery.sent ? 200 : 502;
      response.setHeader("content-type", "application/json; charset=utf-8");
      response.setHeader("cache-control", "no-store");
      return response.end(JSON.stringify({ ok: whatsappDelivery.sent, whatsapp_delivery: whatsappDelivery, approval_required: true, publish_automatically: false }));
    }

    return json(response, {
      ok: true,
      channel: CHANNEL_URL,
      created_at: new Date().toISOString(),
      youtube_context: youtube,
      grounding_sources,
      production,
      higgsfield_pack: {
        platform: "Higgsfield",
        model: "seedance_2_5",
        aspect_ratio: "9:16",
        clip_duration_seconds: 8,
        generated_sequence_seconds: 56,
        final_target_seconds: 55,
        global_style: production.higgsfield_visual_style || "",
        continuity_bible: production.continuity_bible || "",
        clips: (production.storyboard || []).map((scene, index) => ({
          clip: index + 1, start: index * 8, end: (index + 1) * 8,
          duration_seconds: 8, prompt: scene.higgsfield_prompt || scene.visual_prompt,
          voiceover: scene.voiceover || "", on_screen_caption: scene.on_screen_caption || ""
        }))
      },
      media_status: "higgsfield_prompt_pack_ready",
      media_note: "This endpoint creates Higgsfield-ready prompts only; it does not submit generation jobs. Higgsfield is connected inside ChatGPT, not as a server-side Vercel credential. Generate the seven clips through the connected Higgsfield workflow after checking the estimated credit cost, then assemble and review the 55-second MP4. This endpoint spends no media credits.",
      approval_required: true,
      publish_automatically: false
    });
  } catch (error) {
    return json(response, { error: "FutureDecoded pipeline failed.", details: String(error?.message || error) }, 502);
  }
}
