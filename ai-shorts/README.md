# FutureDecoded AI Shorts Studio — 12 Specialist Passes

The manual-first production workflow creates one English YouTube Short draft per run. It optimizes for honest hooks, audience retention, originality, advertiser suitability, and monetization readiness. Views and revenue are not guaranteed.

## The 12 specialist passes

1. Trend Scout
2. Market & Monetization Analyst
3. Retention & Recommendation Analyst
4. Audience Strategist
5. Idea Director
6. Fact Checker
7. Hook Writer
8. English Scriptwriter
9. Storyboard Artist
10. Visual Director
11. Editor & Sound Director
12. Quality, SEO & Monetization Readiness

These are coordinated specialist passes using one Gemini model, not twelve independent paid agents.

## What happens in each workflow run

- The workflow is manual-only.
- Gemini produces the research-backed script, seven timed 9:16 prompts, fact-check references, titles, descriptions and captions.
- The evidence gate rejects unsupported factual claims or missing source URLs.
- PixVerse generation is optional and OFF by default.
- If the owner explicitly enables \`generate_pixverse_video\`, the renderer checks API balance and a maximum credit budget, then creates seven 8-second V6 clips at 720p.
- Edge TTS supplies English narration; FFmpeg stitches the clips, burns editorial captions and trims the result to 55 seconds.
- Outputs are stored as a GitHub Actions artifact for 14 days.

## PixVerse API requirements

- Add \`PIXVERSE_API_KEY\` as a GitHub Actions repository secret.
- API access and API credits are separate from PixVerse Web/App subscriptions and free daily app credits.
- API access may require developer qualification/review.
- Seven 8-second V6 clips at 720p are estimated at about 504 API credits at the published no-audio reference rate. The live API response and billing ledger determine actual usage.
- The workflow will not spend credits unless the owner enables the paid-generation input.

## Publishing and approval

The YouTube channel is connected via Windsor.ai, but the uploader requires a public video URL. GitHub Actions artifacts are not public video URLs; a secure temporary hosting handoff still needs to be configured. No upload or public publishing is automatic. The owner must review the MP4 and explicitly approve publication.

## Required GitHub Actions secrets

- \`GEMINI_API_KEY\` — required for research and script generation.
- \`PIXVERSE_API_KEY\` — required only for PixVerse rendering.
- \`YOUTUBE_DATA_API_KEY\` — optional public YouTube search signals.
- \`TELEGRAM_BOT_TOKEN\` and \`TELEGRAM_CHAT_ID\` — optional notifications.

## Workflow

Open GitHub → Actions → **FutureDecoded PixVerse Production** → Run workflow. Leave paid video generation OFF for a script-only run. Enable it only after the PixVerse API key and acceptable credit budget are confirmed.
