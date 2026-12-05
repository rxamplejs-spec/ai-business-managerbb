# FutureDecoded — Cats & Dogs Shorts Content Packs

A manual-first workflow for English YouTube Shorts focused exclusively on cats and dogs. Legacy history/AI topics are retired.

## What it creates
- Research-backed English narration script (about 55 seconds).
- Scene-by-scene visual/editing guide with timings and captions.
- Editing notes, title, description, hashtags and fact-check sources.
- Markdown and JSON artifacts retained for 14 days.

## WhatsApp delivery
When WhatsApp Cloud API credentials are configured in GitHub Actions, the workflow sends the content pack as **text messages only**. It never attaches or sends video files. If credentials are not configured, download the content pack from the Actions artifact.

Required GitHub Actions secrets for WhatsApp:
- `WHATSAPP_CLOUD_ACCESS_TOKEN`
- `WHATSAPP_PHONE_NUMBER_ID`
- `WHATSAPP_TO` (recipient number in international format, digits only)

Optional variable: `WHATSAPP_GRAPH_API_VERSION` (default `v23.0`).

## Run
GitHub → Actions → **FutureDecoded Shorts Content Pack** → Run workflow. Download the artifact named `futuredecoded-content-pack-*`.

## What it does not do
- Does not generate or send MP4/video files.
- Does not consume Higgsfield credits.
- Does not upload or publish to YouTube.
- Does not promise views or revenue.

## Required secret
- `GEMINI_API_KEY`

Optional:
- `YOUTUBE_DATA_API_KEY` for public YouTube search signals.

All API credentials must remain in encrypted repository secrets, never in source code or chat.
