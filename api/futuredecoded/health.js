export default function handler(request, response) {
  if (request.method !== "GET") {
    response.statusCode = 405;
    response.setHeader("content-type", "application/json; charset=utf-8");
    return response.end(JSON.stringify({ error: "Method not allowed" }));
  }
  const whatsappConfigured = Boolean(
    process.env.WHATSAPP_ACCESS_TOKEN &&
    process.env.WHATSAPP_PHONE_NUMBER_ID &&
    process.env.WHATSAPP_TO &&
    process.env.WHATSAPP_GRAPH_VERSION
  );
  const youtubeOAuthConfigured = Boolean(
    process.env.YOUTUBE_CLIENT_ID &&
    process.env.YOUTUBE_CLIENT_SECRET &&
    process.env.YOUTUBE_REFRESH_TOKEN
  );
  response.statusCode = 200;
  response.setHeader("content-type", "application/json; charset=utf-8");
  response.setHeader("cache-control", "no-store");
  response.end(JSON.stringify({
    service: "FutureDecoded AI Backend",
    status: "online",
    channel: "https://youtube.com/@futuredecoded-q7u",
    ai_configured: Boolean(process.env.GEMINI_API_KEY),
    youtube_public_data_configured: Boolean(process.env.YOUTUBE_DATA_API_KEY),
    youtube_oauth_configured: youtubeOAuthConfigured,
    agent_auth_configured: Boolean(process.env.FUTUREDECODED_AGENT_TOKEN),
    whatsapp_cloud_configured: whatsappConfigured,
    cloud_video_renderer_configured: Boolean(process.env.VIDEO_RENDER_API_URL && process.env.VIDEO_RENDER_API_KEY),
    google_flow_prompt_pack_enabled: true,
    video_generation_mode: "google_flow_browser",
    video_generation_requires_operator: true,
    legacy_termux_renderer_active: false,
    approval_required: true,
    oauth_start_url: "https://ai-business-managerbb.vercel.app/api/futuredecoded/oauth/start",
    oauth_redirect_uri: "https://ai-business-managerbb.vercel.app/api/futuredecoded/oauth/callback",
    publishing: youtubeOAuthConfigured ? "local_termux_uploader_available" : "disabled_missing_youtube_oauth"
  }));
}
