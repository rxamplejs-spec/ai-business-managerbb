const CHANNEL_URL = "https://youtube.com/@futuredecoded-q7u";
const MODEL = process.env.GEMINI_MODEL || "gemini-2.5-flash";
const MAX_BODY = 24000;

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
export default async function handler(request, response) {
  if (request.method !== "POST") return json(response, { error: "Method not allowed. Use POST." }, 405);
  const expected = process.env.FUTUREDECODED_AGENT_TOKEN;
  const supplied = (request.headers.authorization || "").replace(/^Bearer\s+/i, "");
  if (!expected || !safeEqual(supplied, expected)) return json(response, { error: "Unauthorized." }, 401);
  const length = Number(request.headers["content-length"] || 0);
  if (length > MAX_BODY) return json(response, { error: "Request too large." }, 413);
  let body;
  try {
    body = request.body && typeof request.body === "object" ? request.body :
      JSON.parse(typeof request.body === "string" ? request.body : "{}");
  } catch { return json(response, { error: "Invalid JSON body." }, 400); }
  const draft = body.draft;
  const feedback = typeof body.feedback === "string" ? body.feedback.trim().slice(0, 3000) : "";
  if (!draft || typeof draft !== "object" || !feedback) {
    return json(response, { error: "Provide draft (the previous production object) and feedback (your requested changes)." }, 400);
  }
  if (!process.env.GEMINI_API_KEY) return json(response, { error: "AI is not configured." }, 503);
  const prompt = `You are the FutureDecoded Shorts editor. Revise the supplied draft using the owner's feedback.
Channel: ${CHANNEL_URL}
Owner feedback: ${feedback}
Previous draft: ${JSON.stringify(draft).slice(0, 16000)}
Keep all viewer-facing content in natural English. Preserve verified facts; never invent sources, analytics, or evidence. Improve only what the feedback requests while retaining a strong honest hook, a 50-60 second script, and a timed 6-10 scene storyboard with complete standalone Higgsfield Seedance 2.5 prompts. Return valid JSON only with the same production keys: status, selected_idea, rationale, audience, evidence_and_uncertainty, scorecard, hooks, chosen_hook, script, storyboard (start,end,voiceover,visual_prompt,higgsfield_prompt,on_screen_caption), title, description, hashtags, fact_check, editing_notes, estimated_duration_seconds, approval_required, publish_automatically. Set status="revised_draft", approval_required=true, publish_automatically=false.`;
  try {
    const upstream = await fetch("https://generativelanguage.googleapis.com/v1beta/models/" + encodeURIComponent(MODEL) + ":generateContent?key=" + encodeURIComponent(process.env.GEMINI_API_KEY), {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ contents: [{ role: "user", parts: [{ text: prompt }] }], generationConfig: { temperature: 0.45, maxOutputTokens: 6000, responseMimeType: "application/json" } }),
      signal: AbortSignal.timeout(55000)
    });
    const payload = await upstream.json();
    if (!upstream.ok) return json(response, { error: "Gemini revision failed.", provider_status: upstream.status, details: payload?.error?.message || "Unknown provider error." }, 502);
    const raw = (payload?.candidates?.[0]?.content?.parts || []).map(p => p.text || "").join("").trim();
    let production;
    try { production = JSON.parse(raw); } catch { return json(response, { error: "AI returned malformed JSON." }, 502); }
    if (typeof production.script !== "string" || production.script.split(/\s+/).filter(Boolean).length < 35 || !Array.isArray(production.storyboard)) {
      return json(response, { error: "Revised draft failed quality validation. Try a more specific revision request." }, 502);
    }
    production.approval_required = true;
    production.publish_automatically = false;
    return json(response, { ok: true, channel: CHANNEL_URL, revised_at: new Date().toISOString(), production, approval_required: true, publish_automatically: false });
  } catch (error) {
    return json(response, { error: "Revision pipeline failed.", details: String(error?.message || error) }, 502);
  }
}
