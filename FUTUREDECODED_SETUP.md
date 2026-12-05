# FutureDecoded — Setup and readiness

## Current workflow
- GitHub repository: rxamplejs-spec/ai-business-managerbb.
- Daily video workflow runs at 17:00 UTC (19:00 Egypt in winter), with manual dispatch available in GitHub Actions.
- Gemini creates an English Cats & Dogs Short; Pexels supplies licensed stock clips; FFmpeg renders a vertical 55-second MP4; Edge TTS creates narration.
- The finished MP4 is uploaded to the private Google Drive folder named **FutureDecoded**.
- A Gmail notification is sent to the configured notification address with the Drive link.
- The workflow does not send videos or messages through Telegram or WhatsApp and never publishes to YouTube.

Workflow: .github/workflows/daily-video-short.yml

## GitHub Actions secrets still required
The existing GEMINI_API_KEY is already configured. Add these secrets under repository Settings → Secrets and variables → Actions:

- PEXELS_API_KEY — Pexels developer API key for licensed stock video.
- DRIVE_CLIENT_ID — Google OAuth 2.0 client ID.
- DRIVE_CLIENT_SECRET — Google OAuth 2.0 client secret.
- DRIVE_REFRESH_TOKEN — OAuth refresh token authorized for Google Drive API scope (drive.file).
- GMAIL_ADDRESS — Gmail account used to send the notification.
- GMAIL_APP_PASSWORD — Google App Password for that Gmail account; never use the normal account password.

Optional:
- DRIVE_FOLDER_ID — existing Google Drive folder ID. If omitted, the script finds or creates a folder named FutureDecoded.
- GitHub Actions variable NOTIFY_EMAIL — destination email; defaults to rxamplejs@gmail.com.
- GEMINI_MODEL — defaults to gemini-3.5-flash-lite.
- TTS_VOICE — defaults to en-US-JennyNeural.

Google OAuth must be configured in Google Cloud with the Google Drive API enabled. The refresh token must be granted the drive.file scope. Gmail SMTP requires a Google App Password and 2-Step Verification on the sending account. Never paste credentials into chat or commit them to the repository.

## Delivery and approval
The Drive file remains private to the Google account authorized by the refresh token unless that account's Drive sharing settings are changed. The email contains a link; open it while signed into the same Google account. The video is a review draft only. Human approval is required before any YouTube upload or publication.

## Optional n8n package
automation/n8n/ remains an optional self-hosted alternative and is not required by the GitHub Actions workflow.
