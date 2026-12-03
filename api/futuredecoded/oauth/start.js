const CALLBACK = "https://ai-business-managerbb.vercel.app/api/futuredecoded/oauth/callback";
export default function handler(req, res) {
  if (req.method !== "GET") { res.statusCode = 405; return res.end("Method not allowed"); }
  const id = process.env.YOUTUBE_CLIENT_ID;
  if (!id || !process.env.FUTUREDECODED_AGENT_TOKEN) {
    res.statusCode = 503; res.setHeader("content-type","application/json");
    return res.end(JSON.stringify({error:"OAuth is not configured yet.", required:["YOUTUBE_CLIENT_ID","YOUTUBE_CLIENT_SECRET","FUTUREDECODED_AGENT_TOKEN"], redirect_uri:CALLBACK}));
  }
  const state = require("crypto").randomBytes(24).toString("hex");
  const mac = require("crypto").createHmac("sha256", process.env.FUTUREDECODED_AGENT_TOKEN).update(state).digest("hex");
  res.setHeader("set-cookie", "fd_oauth_state="+state+"."+mac+"; HttpOnly; Secure; SameSite=Lax; Path=/api/futuredecoded/oauth; Max-Age=600");
  const u = new URL("https://accounts.google.com/o/oauth2/v2/auth");
  u.search = new URLSearchParams({
    client_id:id, redirect_uri:CALLBACK, response_type:"code",
    scope:"https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/yt-analytics.readonly",
    access_type:"offline", prompt:"consent", include_granted_scopes:"true", state
  });
  res.statusCode=302; res.setHeader("location",u.toString()); res.end();
}