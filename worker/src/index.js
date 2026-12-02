// Cloudflare Worker: Gemini proxy. Keep GEMINI_API_KEY in Worker Secrets only.
const JSON_HEADERS = {"Content-Type":"application/json"};
function json(data,status=200,origin="*"){return new Response(JSON.stringify(data),{status,headers:{...JSON_HEADERS,"Access-Control-Allow-Origin":origin,"Access-Control-Allow-Methods":"POST, OPTIONS","Access-Control-Allow-Headers":"Content-Type"}})}
export default {
 async fetch(request,env){
  const allowed=env.ALLOWED_ORIGIN||"*";
  const origin=request.headers.get("Origin")||"";
  if(allowed!=="*" && origin!==allowed) return json({error:"Origin not allowed"},403,allowed);
  if(request.method==="OPTIONS") return new Response(null,{status:204,headers:{"Access-Control-Allow-Origin":allowed,"Access-Control-Allow-Methods":"POST, OPTIONS","Access-Control-Allow-Headers":"Content-Type","Access-Control-Max-Age":"86400"}});
  if(request.method!=="POST") return json({error:"Method not allowed"},405,allowed);
  if(!env.GEMINI_API_KEY) return json({error:"AI provider is not configured. Add GEMINI_API_KEY as a Worker secret."},503,allowed);
  const length=Number(request.headers.get("Content-Length")||0);
  if(length>20000) return json({error:"Request too large"},413,allowed);
  let body;try{body=await request.json()}catch{return json({error:"Invalid JSON"},400,allowed)}
  const prompt=typeof body.prompt==="string"?body.prompt.trim():"";
  if(!prompt||prompt.length>8000)return json({error:"Prompt is required (max 8000 chars)"},400,allowed);
  try{
   const upstream=await fetch("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key="+encodeURIComponent(env.GEMINI_API_KEY),{
    method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({contents:[{role:"user",parts:[{text:prompt}]}],generationConfig:{temperature:0.7,maxOutputTokens:4096}})
   });
   const payload=await upstream.json();
   if(!upstream.ok)return json({error:"Gemini request failed",provider_status:upstream.status,details:payload?.error?.message||"Unknown provider error"},502,allowed);
   const text=payload?.candidates?.[0]?.content?.parts?.map(p=>p.text||"").join("")||"";
   if(!text)return json({error:"Gemini returned no text"},502,allowed);
   return json({text},200,allowed);
  }catch(error){return json({error:"Worker could not reach Gemini",details:String(error?.message||error)},502,allowed)}
 }
};
