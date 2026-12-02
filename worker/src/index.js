// Development starter only. Add authentication, rate limits, quotas, and strict validation before production.
export default {
  async fetch(request, env) {
    const cors = {"Access-Control-Allow-Origin":"*","Access-Control-Allow-Methods":"POST, OPTIONS","Access-Control-Allow-Headers":"Content-Type, Authorization"};
    if (request.method === "OPTIONS") return new Response(null,{headers:cors});
    if (request.method !== "POST") return Response.json({error:"Method not allowed"},{status:405,headers:cors});
    if (!env.GEMINI_API_KEY) return Response.json({error:"AI provider is not configured"},{status:503,headers:cors});
    let body;
    try { body = await request.json(); } catch { return Response.json({error:"Invalid JSON"},{status:400,headers:cors}); }
    const prompt = typeof body.prompt === "string" ? body.prompt.trim() : "";
    if (!prompt || prompt.length > 8000) return Response.json({error:"Prompt is required (max 8000 chars)"},{status:400,headers:cors});
    const upstream = await fetch("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key="+encodeURIComponent(env.GEMINI_API_KEY),{
      method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({contents:[{parts:[{text:prompt}]}]})
    });
    const payload = await upstream.json();
    if (!upstream.ok) return Response.json({error:"AI provider request failed",status:upstream.status},{status:502,headers:cors});
    const text = payload?.candidates?.[0]?.content?.parts?.map(p=>p.text||"").join("")||"";
    return Response.json({text},{headers:{...cors,"Content-Type":"application/json"}});
  }
};
