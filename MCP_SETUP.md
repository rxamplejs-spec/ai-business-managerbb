# FutureDecoded Groq MCP connector

Remote MCP endpoint: https://ai-business-managerbb.vercel.app/api/mcp

## Vercel environment variables
- MCP_ACCESS_TOKEN: long random secret used as Bearer authentication for Claude.
- GROQ_API_KEY: Groq API key (encrypted/sensitive).
- GROQ_MODEL: optional; defaults to openai/gpt-oss-20b.

Never commit API keys or the MCP access token.

## Claude setup
In Claude, open Customize > Connectors > Add > Custom connector (Web).
- Name: FutureDecoded Groq
- URL: https://ai-business-managerbb.vercel.app/api/mcp
- Authentication: API key / Bearer token (if prompted), or set a fixed Authorization: Bearer request header using the MCP_ACCESS_TOKEN value.
Then connect the connector and enable it in the chat.

Claude Free supports one custom connector. Mobile connector setup is in beta; if the add flow is missing in the app, configure it at claude.ai in a browser, then return to the mobile app.

## Tools
- ask_groq: send a prompt to Groq.
- write_futuredecoded_short: draft a 55-second English cats-and-dogs Short (does not render or publish).
- list_groq_models: list active models available to the configured Groq key.

This connector calls Groq as a tool. It does not replace Claude's built-in model.
