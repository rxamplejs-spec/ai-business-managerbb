export default function handler(request, response) {
  if (request.method !== "GET") {
    response.statusCode = 405;
    response.setHeader("content-type", "application/json; charset=utf-8");
    return response.end(JSON.stringify({ error: "Method not allowed" }));
  }

  response.statusCode = 200;
  response.setHeader("content-type", "application/json; charset=utf-8");
  response.setHeader("cache-control", "no-store");
  response.end(JSON.stringify({
    service: "FutureDecoded AI Backend",
    status: "online",
    channel: "https://youtube.com/@futuredecoded-q7u",
    ai_configured: Boolean(process.env.GEMINI_API_KEY),
    youtube_public_data_configured: Boolean(process.env.YOUTUBE_DATA_API_KEY),
    agent_auth_configured: Boolean(process.env.FUTUREDECODED_AGENT_TOKEN),
    video_renderer_configured: Boolean(process.env.VIDEO_RENDER_API_URL && process.env.VIDEO_RENDER_API_KEY),
    publishing: "disabled"
  }));
}
