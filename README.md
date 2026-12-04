# FutureDecoded — AI Shorts Production

A manual-first, evidence-gated workflow for producing English YouTube Shorts.

## Current architecture
- Vercel hosts the dashboard and authenticated Gemini research endpoints.
- GitHub Actions runs the 12-specialist research/script workflow on demand.
- The production workflow exports a 7-scene Higgsfield Seedance 2.5 prompt pack (vertical 9:16, 8 seconds per scene; final edit target 55 seconds).
- The connected Higgsfield app is available inside ChatGPT for interactive video generation. It is not a server-side Vercel API credential, so the workflow does not automatically submit Higgsfield jobs.
- The connected YouTube channel is available through Windsor.ai. Its uploader requires a publicly accessible video URL (maximum 100 MB).

## Run the research and prompt-pack workflow
1. Open GitHub → Actions → **FutureDecoded Higgsfield Prompt Pack**.
2. Choose **Run workflow**.
3. The workflow uses the GitHub Actions secret `GEMINI_API_KEY` and the `gemini-3.5-flash-lite` default.
4. Download the `futuredecoded-higgsfield-prompts-*` artifact.
5. Generate the seven clips in Higgsfield after checking the estimated credit cost; assemble the clips, narration and captions into a 55-second MP4.
6. Review the final MP4 and approve any upload explicitly.

This workflow does not render video, spend Higgsfield credits, or upload/publish to YouTube.

## Current channel signals
Verified snapshot (2026-12-04): 10,106 lifetime views, 12 subscribers, 22 published videos. The last-30-day Analytics sample returned 6 views across 5 video-day rows; that sample is too small to infer a reliable trend. Lifetime leaders include haunted-house mystery, Death Island/forbidden-place, Great Pyramid POV history, Memories on Rice Paper, and Saydnaya POV formats. These are historical signals, not proof of current demand.

The research prompt compares multiple advertiser-suitable formats rather than locking the channel to its old niche. Views and revenue are not guaranteed.

## Publishing status
- Windsor.ai YouTube account: connected.
- Windsor uploader: requires a publicly accessible video URL, not a GitHub artifact or Higgsfield media-library item.
- Vercel YouTube OAuth: not configured; `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, and `YOUTUBE_REFRESH_TOKEN` are not present.
- A secure temporary media-hosting handoff and final approval step are still required before the assistant can upload a generated MP4.
- No automatic public publishing is enabled. Human approval is mandatory.

## Required configuration
GitHub Actions:
- `GEMINI_API_KEY` — required.
- `YOUTUBE_DATA_API_KEY` — optional public channel/search signals.

Vercel Production:
- `GEMINI_API_KEY`
- `FUTUREDECODED_AGENT_TOKEN`
- YouTube OAuth variables listed above — currently missing.

Never place API keys, refresh tokens, or passwords in source files or chat. Rotate any credentials previously pasted into chat.
