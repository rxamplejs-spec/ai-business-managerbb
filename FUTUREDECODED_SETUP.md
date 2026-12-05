# FutureDecoded — Setup and readiness

## Connected and verified
- GitHub repository: rxamplejs-spec/ai-business-managerbb.
- Vercel project: ai-business-managerbb; latest production deployment checked as READY.
- GitHub Actions content-pack workflow is active and scheduled for 19:00 Egypt time.
- Gemini is referenced by the existing GitHub Actions workflow secret; its value is not readable through GitHub and is never copied into source code.

## Existing content workflow
The daily GitHub Actions job generates an English Cats & Dogs content package (about 55 seconds): script, storyboard, captions, editing plan, title, description, hashtags and grounded sources. Markdown/JSON artifacts are retained for 14 days. Optional WhatsApp integration sends text only. This workflow does not create MP4 or publish.

## New n8n video automation package
Files under automation/n8n/ and automation/futuredecoded/ prepare a self-hosted n8n workflow:
- Gemini creates a new English pet Short script and seven scene queries.
- Pexels supplies licensed stock video clips.
- FFmpeg crops and assembles a vertical 1080x1920 MP4 with captions.
- Edge TTS generates English narration.
- Google Drive stores the rendered MP4 and returns a review link.
- Telegram sends a notification with the link and a clear draft-only notice.
- No YouTube upload or publication occurs.

## Not yet connected or deployed
The n8n workflow is import-ready but is not a live running instance. It requires a persistent Docker Compose host and these credentials:
- GEMINI_API_KEY
- PEXELS_API_KEY
- TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID
- GOOGLE_DRIVE_CLIENT_ID, GOOGLE_DRIVE_CLIENT_SECRET and GOOGLE_DRIVE_REFRESH_TOKEN
- N8N_ENCRYPTION_KEY

The existing GitHub Actions secret cannot be read back into n8n. Credentials must be entered into the private local .env on the n8n host. Never commit the real .env.

## Delivery and privacy
The Drive file is configured to be downloadable by anyone with its link. Use a dedicated folder and do not place private material there. Telegram carries a notification/link, not the video itself. WhatsApp is not required for this design.

## Approval
The workflow creates a review draft only. No automatic YouTube upload, publication, or monetization claim is enabled. Human approval remains mandatory.
