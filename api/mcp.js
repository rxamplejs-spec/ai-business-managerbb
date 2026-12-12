const DEFAULT_MODEL = process.env.GROQ_MODEL || "openai/gpt-oss-20b";
const MAX_BODY = 18000;
const SERVER_INFO = { name: "futuredecoded-groq-mcp", version: "1.0.0" };

function send(res, status, body) {
  res.statusCode = status;
  res.setHeader("content-type", "application/json; charset=utf-8");
  res.setHeader("cache-control", "no-store");
  res.end(body === undefined ? "" : JSON.stringify(body));
}

function safeEqual(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

async function readBody(req) {
  if (req.body && typeof req.body === "object") return req.body;
  if (typeof req.body === "string") return JSON.parse(req.body || "{}");
  let raw = "";
  for await (const chunk of req) {
    raw += chunk;
    if (raw.length > MAX_BODY) throw new Error("BODY_TOO_LARGE");
  }
  return JSON.parse(raw || "{}");
}

function rpcError(id, code, message) {
  return { jsonrpc: "2.0", id: id ?? null, error: { code, message } };
}

function toolResult(text, isError = false) {
  return { content: [{ type: "text", text }], isError };
}

async function callGroq({ prompt, system, model, temperature, max_tokens }) {
  const apiKey = process.env.GROQ_API_KEY;
  if (!apiKey) return toolResult("Groq is not configured yet. Add GROQ_API_KEY as an encrypted Vercel environment variable, then redeploy.", true);
  if (typeof prompt !== "string" || !prompt.trim()) return toolResult("The prompt field is required.", true);
  if (prompt.length > 12000) return toolResult("Prompt is too long (maximum 12,000 characters).", true);

  const selectedModel = typeof model === "string" && /^[a-zA-Z0-9._/-]{2,100}$/.test(model) ? model : DEFAULT_MODEL;
  const messages = [];
  if (typeof system === "string" && system.trim()) messages.push({ role: "system", content: system.slice(0, 4000) });
  messages.push({ role: "user", content: prompt.trim() });

  let upstream;
  try {
    upstream = await fetch("https://api.groq.com/openai/v1/chat/completions", {
      method: "POST",
      headers: { "content-type": "application/json", authorization: "Bearer " + apiKey },
      body: JSON.stringify({
        model: selectedModel,
        messages,
        temperature: Number.isFinite(temperature) ? Math.min(1.5, Math.max(0, temperature)) : 0.65,
        max_completion_tokens: Number.isInteger(max_tokens) ? Math.min(6000, Math.max(128, max_tokens)) : 2500
      }),
      signal: AbortSignal.timeout(50000)
    });
  } catch (error) {
    return toolResult("Could not reach Groq: " + String(error?.message || error), true);
  }

  const data = await upstream.json().catch(() => ({}));
  if (!upstream.ok) {
    const detail = data?.error?.message || ("Groq returned HTTP " + upstream.status);
    return toolResult("Groq request failed: " + detail, true);
  }
  const answer = data?.choices?.[0]?.message?.content;
  if (typeof answer !== "string" || !answer.trim()) return toolResult("Groq returned an empty answer.", true);
  const usage = data.usage ? "\n\nToken usage: " + JSON.stringify(data.usage) : "";
  return toolResult(answer + usage);
}

const TOOLS = [
  {
    name: "ask_groq",
    description: "Send a prompt to the configured Groq LLM and return its answer. This is an external model tool; it does not replace Claude's own model.",
    inputSchema: {
      type: "object",
      properties: {
        prompt: { type: "string", description: "The task or question to send to Groq." },
        system: { type: "string", description: "Optional system instruction." },
        model: { type: "string", description: "Optional active Groq model ID. Defaults to the server's configured model." },
        temperature: { type: "number", description: "Optional sampling temperature from 0 to 1.5." },
        max_tokens: { type: "integer", description: "Optional output token limit, from 128 to 6000." }
      },
      required: ["prompt"],
      additionalProperties: false
    }
  },
  {
    name: "write_futuredecoded_short",
    description: "Create a draft English YouTube Short for FutureDecoded's cats-and-dogs audience. Returns a hook, 55-second narration, seven scene prompts, title, description and hashtags. Draft only: never publishes or renders a video.",
    inputSchema: {
      type: "object",
      properties: {
        topic: { type: "string", description: "The animal story, fact, or topic. If empty, ask Groq to suggest an original high-retention idea." },
        angle: { type: "string", description: "Optional emotional, funny, surprising, or educational angle." }
      },
      required: [],
      additionalProperties: false
    }
  },
  {
    name: "list_groq_models",
    description: "List currently active Groq model IDs available to this API key.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false }
  }
];

async function handleTool(name, args) {
  if (name === "ask_groq") return callGroq(args || {});
  if (name === "write_futuredecoded_short") {
    const topic = typeof args?.topic === "string" && args.topic.trim() ? args.topic.trim() : "Choose one original, emotionally engaging cat or dog story idea with strong Shorts retention potential.";
    const angle = typeof args?.angle === "string" ? args.angle.trim() : "";
    return callGroq({
      system: "You are a senior English-language YouTube Shorts writer and storyboard director for FutureDecoded, a cats-and-dogs channel. Be original, emotionally compelling, accurate, advertiser-friendly, and concise. Do not copy other creators.",
      prompt: "Create a complete draft for a 55-second vertical YouTube Short. Topic: " + topic + "\nAngle: " + angle + "\nReturn: (1) one powerful but honest opening hook; (2) spoken English narration of 110-130 words; (3) exactly 7 timed scenes covering 0-55 seconds, each with visual action, camera movement, and an image/video generation prompt; (4) short on-screen captions; (5) title, description, and 3-5 relevant hashtags; (6) sound/editing notes. Keep visual continuity for recurring animals. Do not claim video was rendered. Do not publish or upload. Clearly label the result as a draft.",
      model: DEFAULT_MODEL,
      max_tokens: 3000,
      temperature: 0.7
    });
  }
  if (name === "list_groq_models") {
    const apiKey = process.env.GROQ_API_KEY;
    if (!apiKey) return toolResult("Add GROQ_API_KEY in Vercel first.", true);
    const response = await fetch("https://api.groq.com/openai/v1/models", {
      headers: { authorization: "Bearer " + apiKey },
      signal: AbortSignal.timeout(15000)
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) return toolResult(data?.error?.message || ("Groq returned HTTP " + response.status), true);
    const models = (data.data || []).filter(item => item.active !== false).map(item => item.id);
    return toolResult(models.length ? models.join("\n") : "No active models were returned.");
  }
  return toolResult("Unknown tool: " + name, true);
}

export default async function handler(req, res) {
  if (req.method === "GET") {
    return send(res, 200, { service: SERVER_INFO.name, status: "online", transport: "MCP Streamable HTTP", endpoint: "/api/mcp", groq_configured: Boolean(process.env.GROQ_API_KEY), auth_configured: Boolean(process.env.MCP_ACCESS_TOKEN) });
  }
  if (req.method !== "POST") {
    res.setHeader("allow", "GET, POST");
    return send(res, 405, { error: "Method not allowed. Use POST." });
  }

  const expected = process.env.MCP_ACCESS_TOKEN;
  const supplied = (req.headers.authorization || "").replace(/^Bearer\\s+/i, "");
  if (!expected || !safeEqual(supplied, expected)) return send(res, 401, { error: "Unauthorized" });

  const length = Number(req.headers["content-length"] || 0);
  if (length > MAX_BODY) return send(res, 413, { error: "Request too large." });

  let message;
  try { message = await readBody(req); }
  catch (error) {
    return send(res, error?.message === "BODY_TOO_LARGE" ? 413 : 400, { error: "Invalid or oversized JSON body." });
  }

  if (!message || message.jsonrpc !== "2.0" || typeof message.method !== "string") {
    return send(res, 400, rpcError(message?.id, -32600, "Invalid JSON-RPC request."));
  }

  if (message.method.startsWith("notifications/")) return send(res, 202);
  const id = message.id;
  if (message.method === "initialize") {
    return send(res, 200, {
      jsonrpc: "2.0",
      id,
      result: {
        protocolVersion: message.params?.protocolVersion || "2025-03-26",
        capabilities: { tools: {} },
        serverInfo: SERVER_INFO
      }
    });
  }
  if (message.method === "ping") return send(res, 200, { jsonrpc: "2.0", id, result: {} });
  if (message.method === "tools/list") return send(res, 200, { jsonrpc: "2.0", id, result: { tools: TOOLS } });
  if (message.method === "tools/call") {
    const name = message.params?.name;
    const args = message.params?.arguments || {};
    if (typeof name !== "string") return send(res, 200, rpcError(id, -32602, "Tool name is required."));
    try {
      const result = await handleTool(name, args);
      return send(res, 200, { jsonrpc: "2.0", id, result });
    } catch (error) {
      return send(res, 200, { jsonrpc: "2.0", id, result: toolResult("Tool execution failed: " + String(error?.message || error), true) });
    }
  }
  return send(res, 200, rpcError(id, -32601, "Method not found: " + message.method));
}
