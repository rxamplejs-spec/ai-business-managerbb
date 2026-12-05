# FutureDecoded — simplified setup

## Active workflow
- Creates an English Cats & Dogs YouTube Short targeting 55 seconds.
- Gemini generates the idea, script, title, description, hashtags, and seven-scene storyboard.
- Wikimedia Commons supplies photos with commercially usable open licenses; attribution details are included in the artifact.
- Edge TTS creates English narration; FFmpeg creates a vertical 1080×1920 MP4 with captions and gentle motion.
- GitHub Actions stores the MP4 and content/attribution pack as a downloadable artifact for 14 days.
- Runs daily at 17:00 UTC (19:00 Egypt in winter); can also be started manually from Actions.

## Required secret
Only \`GEMINI_API_KEY\` is required by the active video workflow. The existing Gemini secret is expected to be configured already.

No Pexels key, Google Drive OAuth credentials, Gmail app password, Telegram bot, WhatsApp, Vercel, or Termux is needed for this workflow.

## Review and publication
The workflow does not upload or publish to YouTube. Download the artifact from the successful GitHub Actions run, review the MP4, and use the included script/metadata and attribution files when publishing manually. Wikimedia Commons image credits and license links are included in \`visual-attributions.json\`.

Artifact retention is 14 days. Start a run from Actions → FutureDecoded Daily Video Short → Run workflow.
