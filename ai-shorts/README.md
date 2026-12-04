# AI Shorts Studio — 12-Agent Daily Production

This draft-first workflow produces one English FutureDecoded Short per run. It prioritizes sustainable audience growth, viewer satisfaction, originality, advertiser suitability, and monetization readiness. No view or revenue outcome is guaranteed.

## The 12 specialist passes

1. Trend Scout — identifies timely topics from available evidence.
2. Market & Monetization Analyst — assesses demand, competition, advertiser suitability, repeatability, and feasibility without inventing RPM.
3. Retention & Recommendation Analyst — improves hook, pacing, payoff, and viewer satisfaction; no secret algorithm claims.
4. Audience Strategist — defines the English-speaking target viewer.
5. Idea Director — selects an original topic.
6. Fact Checker — flags claims and sources requiring verification.
7. Hook Writer — creates honest openings.
8. English Scriptwriter — writes the spoken script.
9. Storyboard Artist — creates timed 9:16 scenes.
10. Visual Director — specifies visual direction.
11. Editor & Sound Director — specifies captions, narration, cuts, and sound.
12. Quality, SEO & Monetization Readiness — checks originality, suitability, metadata, and policy risks.

These are 12 sequential specialist passes sharing one Gemini model, not 12 separate paid agents.

## What the GitHub Actions workflow does

- Runs daily at 16:17 UTC (18:17 Egypt time), on manual dispatch, and when production files change.
- Optionally samples public YouTube search signals when `YOUTUBE_DATA_API_KEY` is configured.
- Runs the 12 specialist passes and a final executive-producer synthesis.
- Saves JSON and Markdown production briefs.
- Uses Edge TTS for English narration and FFmpeg to render a vertical 1080x1920 MP4 with animated typography and timed captions.
- Uploads the MP4 and review package as a GitHub Actions artifact retained for 14 days.
- Optionally sends a Telegram text notification.

## Important limitations

- The current free renderer creates typography-led motion graphics, narration, and captions. It does not generate custom AI images or cinematic footage.
- YouTube Data API search results are public signals, not private channel Analytics.
- YouTube OAuth upload and private Analytics are not configured. No video is uploaded or published.
- WhatsApp reply-driven APPROVE/REVISE handling is not implemented. Review the artifact manually.
- The output is draft-only. The workflow always sets approval_required=true and publish_automatically=false.

## Required GitHub Actions secrets

- `GEMINI_API_KEY` — required. This must be added separately to GitHub Actions; a Vercel environment variable is not automatically shared with GitHub.
- `YOUTUBE_DATA_API_KEY` — optional public YouTube search sampling.
- `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` — optional text notifications.

Optional repository variables:
- `SHORTS_NICHE` (default: animated POV mysteries, forbidden places, and hidden-history mini-stories)
- `SHORTS_LANGUAGE` (default: English)
- `SHORTS_DURATION_SECONDS` (default: 55; allowed 30–60)
- `GEMINI_MODEL` (default: gemini-2.5-flash)

## Run and retrieve

Open GitHub → Actions → **FutureDecoded Daily Shorts Production** → Run workflow. When completed, download the artifact named `futuredecoded-short-<run number>`. It contains the MP4 and its JSON/Markdown production files.
