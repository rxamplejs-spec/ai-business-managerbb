# FutureDecoded backend setup

The Vercel production project serves the FutureDecoded API. GitHub Actions runs evidence-gated research, PixVerse generation, and video assembly.

## Endpoints
- \`GET /api/futuredecoded/health\`: reports integration readiness without exposing secrets.
- \`POST /api/futuredecoded/run\`: Bearer-authenticated Gemini Shorts research and production brief.
- \`POST /api/futuredecoded/revise\`: Bearer-authenticated revision of a supplied draft using owner feedback.

## PixVerse video generation
The workflow is \`.github/workflows/daily-shorts.yml\` and is manual-only.
- Research/script generation does not start PixVerse video generation.
- Paid video generation is OFF by default. The workflow input \`generate_pixverse_video\` must be explicitly enabled to spend API credits.
- The renderer generates seven 8-second vertical clips with PixVerse V6 at 720p, then assembles a 55-second MP4 with Edge TTS narration and captions.
- The workflow checks the API balance and a configurable maximum estimated credit budget before submitting video tasks.
- The resulting MP4 is a draft artifact only. It is not uploaded or published.

### Required secrets for GitHub Actions
- `GEMINI_API_KEY` is required for research and script generation. A Vercel environment variable is not automatically shared with GitHub Actions; add the GitHub Actions secret separately if it is not already present.
- `PIXVERSE_API_KEY` is required only for the optional paid video-generation step.

## Required PixVerse setup
1. Open the PixVerse API Platform: https://platform.pixverse.ai
2. Sign in and check whether API access is enabled. API access may require developer qualification/review.
3. Create an API key in the API Platform account settings.
4. In GitHub, open this repository → Settings → Secrets and variables → Actions → New repository secret.
5. Set the secret name to \`PIXVERSE_API_KEY\` and paste the API key directly into GitHub. Never put it in chat, source files, screenshots, or client-side code.
6. Check the API account balance and pricing in PixVerse API Platform before enabling a paid run.

Important: PixVerse Web/App credits and PixVerse API credits are separate products. A free balance in the mobile/web app does not automatically fund API calls. At the documented V6 720p no-audio reference rate, seven 8-second clips are estimated at about 504 API credits; the live API response and billing ledger determine actual usage. Do not enable paid generation unless the API balance and budget are acceptable.

## YouTube connection and publishing
The YouTube account is already connected through Windsor.ai. Its uploader accepts a publicly accessible video URL (maximum 100 MB), not a GitHub Actions artifact or a local file.
A temporary/private video-hosting integration is still required before the workflow can hand the MP4 directly to that uploader. Do not make review drafts publicly accessible without the owner's approval.
The workflow never publishes automatically. The owner must review the completed MP4 and explicitly approve upload/publishing.

## Other optional integrations
- \`YOUTUBE_DATA_API_KEY\`: public YouTube search/channel signals.
- \`TELEGRAM_BOT_TOKEN\` and \`TELEGRAM_CHAT_ID\`: optional notifications.
- WhatsApp Cloud credentials are not required for the current workflow.

## Security and operational limits
- Keep all API keys in encrypted GitHub/Vercel environment variables.
- No automatic public publishing is enabled.
- PixVerse API generation is a paid-capable operation and requires explicit workflow approval.
- GitHub Actions artifacts are retained for 14 days.
