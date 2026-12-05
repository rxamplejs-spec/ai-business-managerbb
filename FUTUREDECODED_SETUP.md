# FutureDecoded — Setup and readiness

## Connected and verified
- GitHub repository: rxamplejs-spec/ai-business-managerbb.
- Vercel project: ai-business-managerbb; latest production deployment checked as READY.
- GitHub Actions content-pack workflow is active and scheduled for 19:00 Egypt time.
- New daily video workflow is committed and scheduled for 19:00 Egypt time, with manual dispatch available.
- Python syntax, n8n workflow JSON and Docker Compose configuration passed GitHub Actions validation.
- The first video-workflow test confirmed the existing GEMINI_API_KEY secret is available.

## Daily MP4 workflow
The primary video path runs on GitHub Actions; no n8n server or paid hosting is required:
1. Gemini generates a grounded English Cats & Dogs Short and seven scene searches.
2. Pexels supplies licensed stock footage for each scene.
3. FFmpeg assembles a vertical 1080x1920 MP4 with captions.
4. Edge TTS creates English narration.
5. Telegram sends the finished MP4 directly as a downloadable video message.
6. The workflow never uploads or publishes to YouTube.

Workflow file: .github/workflows/daily-video-short.yml
Schedule: 17:00 UTC (19:00 Egypt in winter); manual run is available under GitHub Actions.

## Remaining GitHub Actions secrets
The first test showed these three are currently missing:
- PEXELS_API_KEY
- TELEGRAM_BOT_TOKEN
- TELEGRAM_CHAT_ID

GEMINI_API_KEY is already present. Optional Actions variables:
- GEMINI_MODEL (default gemini-3.5-flash-lite)
- TTS_VOICE (default en-US-JennyNeural)

Do not paste secrets into chat or source files. Add them under repository Settings → Secrets and variables → Actions.

## Delivery and approval
Telegram sends the MP4 itself so it can be downloaded from the chat. The workflow creates a draft only; no automatic YouTube upload or publication is enabled. Human approval remains mandatory.

## Optional n8n alternative
automation/n8n/ contains a self-hosted Docker Compose deployment and importable workflow. It is not live-deployed and is not needed for the scheduled GitHub Actions route. n8n requires a persistent Docker host.
