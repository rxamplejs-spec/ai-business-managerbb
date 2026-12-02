# Cloudflare Worker

Minimal server-side Gemini proxy scaffold. Deploy worker/src/index.js as a Worker and add GEMINI_API_KEY as a Worker secret. Keep the key out of browser code and GitHub.

Before public production use, add authentication, rate limiting, per-user quotas, abuse protection, privacy-conscious logging, and provider error handling. This is not a production-secure public API.
