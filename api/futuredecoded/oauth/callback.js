const CALLBACK = "https://ai-business-managerbb.vercel.app/api/futuredecoded/oauth/callback";
function page(res, title, body, status=200) {
  res.statusCode=status; res.setHeader("content-type","text/html; charset=utf-8"); res.setHeader("cache-control","no-store");
  res.end("<!doctype html><meta name=viewport content='width=device-width'><title>"+title+"</title><main style='font:16px system-ui;max-width:720px;margin:40px auto;padding:20px'><h2>"+title+"</h2>"+body+"</main>");
}
export default async function handler(req,res) {
  if(req.method!=="GET") return page(res,"Method not allowed","",405);
  if(req.query.error) return page(res,"Google authorization cancelled","<p>"+String(req.query.error).replace(/[<>&"]/g,"")+"</p>",400);
  const cookies=Object.fromEntries((req.headers.cookie||"").split(";").map(x=>x.trim()).filter(Boolean).map(x=>{const i=x.indexOf("=");return [x.slice(0,i),decodeURIComponent(x.slice(i+1))]}));
  const supplied=String(req.query.state||""); const saved=cookies.fd_oauth_state||"";
  const crypto=require("crypto"); const [state,mac]=saved.split(".");
  const expected=state&&process.env.FUTUREDECODED_AGENT_TOKEN?crypto.createHmac("sha256",process.env.FUTUREDECODED_AGENT_TOKEN).update(state).digest("hex"):"";
  const ok=state&&mac&&supplied===state&&crypto.timingSafeEqual(Buffer.from(mac),Buffer.from(expected||"x".repeat(mac.length)))&&mac.length===expected.length;
  res.setHeader("set-cookie","fd_oauth_state=; HttpOnly; Secure; SameSite=Lax; Path=/api/futuredecoded/oauth; Max-Age=0");
  if(!ok) return page(res,"Authorization state check failed","<p>For security, restart the connection from the dashboard.</p>",400);
  if(!req.query.code) return page(res,"Missing authorization code","",400);
  if(!process.env.YOUTUBE_CLIENT_ID||!process.env.YOUTUBE_CLIENT_SECRET) return page(res,"OAuth credentials missing","<p>Add YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET to Vercel, then retry.</p>",503);
  try {
    const tokenRes=await fetch("https://oauth2.googleapis.com/token",{method:"POST",headers:{"content-type":"application/x-www-form-urlencoded"},body:new URLSearchParams({code:String(req.query.code),client_id:process.env.YOUTUBE_CLIENT_ID,client_secret:process.env.YOUTUBE_CLIENT_SECRET,redirect_uri:CALLBACK,grant_type:"authorization_code"}),signal:AbortSignal.timeout(15000)});
    const data=await tokenRes.json();
    if(!tokenRes.ok) return page(res,"Google token exchange failed","<pre>"+String(data.error_description||data.error||"Unknown error").replace(/[<>&]/g,"")+"</pre>",502);
    if(!data.refresh_token) return page(res,"No refresh token returned","<p>Revoke this app in your Google Account permissions, then retry with consent. No token was saved.</p>",502);
    const token=String(data.refresh_token);
    const escaped=token.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
    return page(res,"YouTube account authorized","<p>Google authorization succeeded. Copy the refresh token below into Vercel as an <b>Encrypted Production</b> environment variable named <code>YOUTUBE_REFRESH_TOKEN</code>. This page does not store it.</p><textarea id=t readonly style='width:100%;height:90px'>"+escaped+"</textarea><p><button onclick='navigator.clipboard.writeText(document.getElementById("t").value)'>Copy token</button></p><p>Then redeploy the Vercel project. Never share this token in chat or GitHub.</p>");
  } catch(e) { return page(res,"OAuth callback error","<p>"+String(e.message||e).replace(/[<>&]/g,"")+"</p>",502); }
}