# FutureDecoded backend setup

This folder is deployed as Vercel Node.js serverless functions in the existing `ai-business-managerbb` project.

## Endpoints
- `GET /api/futuredecoded/health`: reports which integrations are configured (never exposes secret values).
- `POST /api/futuredecoded/run`: requires `Authorization: Bearer <FUTUREDECODED_AGENT_TOKEN>`; gathers public YouTube channel/trend signals when configured, then creates a researched English Shorts script and timed production brief with Gemini.

## Vercel environment variables
Add encrypted environment variables for Production (and Preview if desired):
- `FUTUREDECODED_AGENT_TOKEN`: a long random private token. Put the same value in the MacroDroid HTTP Authorization header. Never commit it or share it publicly.
- `GEMINI_API_KEY`: Gemini API key used server-side.
- `YOUTUBE_DATA_API_KEY`: optional YouTube Data API v3 key for public channel statistics and search samples.
- `GEMINI_MODEL`: optional; defaults to `gemini-2.5-flash`.

Private YouTube Analytics requires a separate OAuth consent flow and channel-owner authorization; a public Data API key cannot read private analytics.

## Current limitation
This backend generates the researched script and production brief. It does not yet render an MP4. A video-rendering provider and its API credentials must be selected and configured before MacroDroid can send a finished video file/link. Publishing remains disabled; human approval is mandatory.
