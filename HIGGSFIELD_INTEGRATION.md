# FutureDecoded — Higgsfield integration

This document records the connected Higgsfield production path and the guardrails for using it.

## Connected account
Higgsfield OAuth is connected in ChatGPT. Do not put access tokens, API keys, or generated media URLs in source control.

## Model defaults
- Video: Seedance 2.5, default general-purpose text-to-video model.
- Aspect ratio: 9:16 vertical.
- Resolution: 720p by default; higher resolutions only after explicit cost check.
- Native audio: enabled only where suitable; narration may be produced separately.
- English narration: use an available English TTS model, then sync captions in post-production.

## Cost and approval
- Always call Higgsfield's estimate_video_cost before generate_video.
- Do not submit a generation job unless the account has enough credits and the owner has explicitly accepted the quoted cost.
- Free generations are currently not available in the connected account snapshot (2026-12-04).
- Never generate a full 55-second video as a single request if the selected model's duration limit is lower. Use a scene plan and assemble clips externally.
- Never publish to YouTube without explicit approval for that specific final video.

## Production sequence
1. Research topic and fact-check sources.
2. Write a 110–140 word English narration for an approximately 55-second Short.
3. Plan 6–8 vertical scenes with consistent visual continuity.
4. Generate each scene through Higgsfield after cost preflight and approval.
5. Generate English narration, assemble video, mix sound and burn captions.
6. Inspect the final MP4, metadata, rights, and factual claims.
7. Create an unlisted/private draft or wait for explicit publication approval.

## YouTube handoff
The connected YouTube account exposed through Windsor.ai is rxamplejs@gmail.com (account id is managed by the connector). Its uploader accepts a publicly accessible video URL and does not take a GitHub artifact or Higgsfield media-library identifier directly. Do not publish until a secure temporary-hosting handoff is in place and the owner approves.

## Current project limitations
The Vercel health endpoint reports Gemini and FUTUREDECODED_AGENT_TOKEN configured, but YouTube OAuth secrets are not configured. Private analytics and direct Vercel OAuth upload are therefore not ready. The current AI endpoint returns Google Flow prompts, not a rendered MP4. Treat Higgsfield generation as a separately executed media step until a secure server-to-server integration and media storage handoff are implemented.

## Safety and secrets
- Keep all provider credentials in encrypted Vercel/GitHub secrets.
- Rotate credentials previously pasted into chat.
- No automatic public publishing. Human approval remains mandatory.
