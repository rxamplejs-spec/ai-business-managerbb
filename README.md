# AI Business Manager — FutureDecoded

لوحة إدارة لمشروع FutureDecoded، مع Backend على Vercel وخط إنتاج Shorts يعمل عبر GitHub Actions.

## Current production flow

1. The manual GitHub Actions workflow runs the 12-specialist research and script pipeline.
2. It creates an evidence-gated English Shorts script, fact-check records, seven 8-second vertical scene prompts, and editorial captions.
3. PixVerse API generation is a separate, explicit opt-in step. It is OFF by default and requires a GitHub Actions secret named \`PIXVERSE_API_KEY\`.
4. When the owner enables the workflow input \`generate_pixverse_video\`, the renderer checks the API credit balance and configured budget, generates seven 8-second clips at 720p, adds English Edge TTS narration and captions, and assembles a 55-second MP4.
5. The MP4 and research package are stored as a GitHub Actions artifact for 14 days. The artifact is a draft, not a published video.

## PixVerse API setup

- API platform: https://platform.pixverse.ai
- Create an API key in the PixVerse API Platform and add it to GitHub repository Settings → Secrets and variables → Actions as \`PIXVERSE_API_KEY\`.
- PixVerse Web/App credits and API credits are separate. A mobile-app free allowance does not automatically cover API generation.
- API access may require developer qualification/review.
- At the documented V6 720p no-audio reference rate, seven 8-second clips estimate to about 504 API credits. Actual charges are determined by the API response and billing ledger.
- Paid generation is OFF by default. Each run must be explicitly enabled, and the workflow enforces a maximum estimated-credit cap.

See \`FUTUREDECODED_SETUP.md\` for the setup checklist and constraints.

## YouTube connection

The channel is already connected through Windsor.ai. Its upload action accepts a publicly accessible video URL (up to 100 MB), not a GitHub Actions artifact. A temporary/private hosting handoff still needs to be configured before automatic upload can be completed.

The system never publishes automatically. Every generated video remains a draft until the owner reviews it and explicitly approves the upload/publish action.

## Endpoints

- \`GET /api/futuredecoded/health\`: integration status without exposing secrets.
- \`POST /api/futuredecoded/run\`: authenticated Gemini Shorts production brief.
- \`POST /api/futuredecoded/revise\`: authenticated revision using owner feedback.

## Other configuration

GitHub Actions secrets:
- \`GEMINI_API_KEY\` — required for research and script generation.
- \`PIXVERSE_API_KEY\` — required only for the explicitly approved PixVerse render step.
- \`YOUTUBE_DATA_API_KEY\` — optional public YouTube search sampling.
- \`TELEGRAM_BOT_TOKEN\` and \`TELEGRAM_CHAT_ID\` — optional text notifications.

Vercel production variables:
- \`FUTUREDECODED_AGENT_TOKEN\`
- \`GEMINI_API_KEY\`

Private YouTube Analytics and direct YouTube OAuth upload are not configured through the Vercel app. Do not put credentials in source code or chat.


## Higgsfield production path (current)
- The ChatGPT Higgsfield connection is available for interactive generation; it is not a server-side API credential for Vercel.
- The Vercel `/api/futuredecoded/run` endpoint now prepares a research-backed Higgsfield Seedance 2.5 prompt pack (7 vertical scenes) and does not spend media credits.
- Each clip must be generated through the connected Higgsfield workflow after checking the credit estimate. A 55-second Short is assembled from scene clips and reviewed before upload.
- The YouTube account is connected through Windsor.ai, but its uploader accepts a publicly accessible video URL (maximum 100 MB). The project still needs a secure temporary media handoff before the assistant can upload the final file.
- YouTube OAuth in Vercel is not configured yet; private Analytics and direct server-side YouTube upload are not ready.
- No automatic public publishing is enabled. Human approval remains mandatory.
