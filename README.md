# FutureDecoded — Cats & Dogs Shorts

FutureDecoded has a daily content workflow and a daily video-rendering workflow.

## Automated video workflow
The primary path uses GitHub Actions, so it does not require an always-on n8n server:
- Gemini creates an English 55-second cats-and-dogs Short script and seven scene searches.
- Pexels supplies licensed stock pet footage (illustrative footage, not AI-generated scenes).
- FFmpeg renders a vertical MP4 with captions.
- Edge TTS generates the English narration.
- Google Drive stores the MP4 and creates a review/download link.
- Telegram sends a notification with the link.
- No YouTube upload or publication occurs.

Workflow: .github/workflows/daily-video-short.yml
Schedule: daily at 19:00 Egypt time; manual run is also available.

## Required GitHub Actions secrets for video delivery
- GEMINI_API_KEY (already referenced by the content workflow; secret values are not readable through GitHub).
- PEXELS_API_KEY
- GOOGLE_DRIVE_CLIENT_ID
- GOOGLE_DRIVE_CLIENT_SECRET
- GOOGLE_DRIVE_REFRESH_TOKEN
- TELEGRAM_BOT_TOKEN
- TELEGRAM_CHAT_ID
- Optional: GOOGLE_DRIVE_FOLDER_ID

Optional Actions variables: GEMINI_MODEL, TTS_VOICE.

## Existing content-pack workflow
The separate GitHub Actions workflow creates the research-backed script, storyboard, editing plan, title, description, hashtags and sources. Optional WhatsApp Cloud API integration sends text only.

## Optional n8n package
automation/n8n/ contains a self-hosted n8n alternative with Docker Compose and an importable workflow. It is not required for the GitHub Actions video path and is not deployed as a live n8n instance.

## Current status and limits
- GitHub repository and Vercel project are connected; latest Vercel deployment was checked READY.
- Python syntax, n8n workflow JSON and Docker Compose configuration passed GitHub Actions validation.
- The video workflow is prepared and scheduled, but no MP4 delivery has been confirmed yet because Pexels, Drive OAuth and Telegram credentials are not confirmed as configured in GitHub Secrets.
- Pexels provides licensed stock footage, not AI-generated footage.
- The Drive upload is shared as anyone-with-the-link reader for download convenience.
- Human approval is required. Nothing is automatically published to YouTube.
- Do not commit .env files, API keys, refresh tokens or bot tokens.
