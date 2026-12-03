export default function handler(request) {
  if (request.method !== "GET") return new Response(JSON.stringify({ error: "Method not allowed" }), { status: 405, headers: { "content-type": "application/json" } });
  return new Response(JSON.stringify({
    service: "FutureDecoded AI Backend",
    status: "online",
    channel: "https://youtube.com/@futuredecoded-q7u",
    ai_configured: Boolean(process.env.GEMINI_API_KEY),
    youtube_public_data_configured: Boolean(process.env.YOUTUBE_DATA_API_KEY),
    agent_auth_configured: Boolean(process.env.FUTUREDECODED_AGENT_TOKEN),
    video_renderer_configured: Boolean(process.env.VIDEO_RENDER_API_URL && process.env.VIDEO_RENDER_API_KEY),
    publishing: "disabled"
  }), { headers: { "content-type": "application/json", "cache-control": "no-store" } });
}
