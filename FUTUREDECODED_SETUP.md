# FutureDecoded — Setup and readiness

## Connected and verified
- GitHub repository: rxamplejs-spec/ai-business-managerbb.
- Vercel project: ai-business-managerbb; latest production deployment checked as READY.
- GitHub Actions content-pack workflow is active and scheduled for 19:00 Egypt time.
- New daily video workflow is committed and scheduled for 19:00 Egypt time, with manual dispatch available.
- Python syntax, n8n workflow JSON and Docker Compose configuration passed GitHub Actions validation.

## Daily MP4 workflow
The primary video path runs on GitHub Actions; no n8n server or paid hosting is required:
1. Gemini generates a grounded English Cats & Dogs Short and seven scene searches.
2. Pexels supplies licensed stock footage for each scene.
3. FFmpeg assembles a vertical 1080x1920 MP4 with captions.
4. Edge TTS creates English narration.
5. Google Drive stores the MP4 and creates a link.
6. Telegram sends a ready-for-review notification with the Drive link.
7. The workflow never uploads or publishes to YouTube.

Workflow file: .github/workflows/daily-video-short.yml
Schedule: 17:00 UTC (19:00 Egypt in winter); manual run is available under GitHub Actions.

## Required GitHub Actions secrets
- GEMINI_API_KEY (already referenced by the current content workflow; the secret cannot be read back through GitHub).
- PEXELS_API_KEY
- GOOGLE_DRIVE_CLIENT_ID
- GOOGLE_DRIVE_CLIENT_SECRET
- GOOGLE_DRIVE_REFRESH_TOKEN
- TELEGRAM_BOT_TOKEN
- TELEGRAM_CHAT_ID
- Optional GOOGLE_DRIVE_FOLDER_ID

Optional Actions variables:
- GEMINI_MODEL (default gemini-3.5-flash-lite)
- TTS_VOICE (default en-US-JennyNeural)

The video workflow cannot complete until the required Pexels, Google Drive OAuth and Telegram secrets exist. Do not paste secrets into chat or source files.

## Delivery and privacy
The Drive file is shared as anyone-with-the-link reader so the link works without sign-in. Use a dedicated folder and do not upload private material. Telegram carries the notification and link, not the video file.

## Optional n8n alternative
automation/n8n/ contains a self-hosted Docker Compose deployment and importable workflow. It is not live-deployed and is not needed for the scheduled GitHub Actions route. n8n requires a persistent Docker host and the same external credentials.

## Approval
The workflow creates a review draft only. No automatic YouTube upload, publication, or monetization claim is enabled. Human approval remains mandatory.
