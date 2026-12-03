# AI Shorts Studio — 12-Agent Daily Pipeline

This is a draft-first production workflow for the English-language **Future Decoded** channel. Its objective is sustainable audience growth and monetization readiness—not empty viral chasing. It prepares one 55-second YouTube Shorts concept per run and can notify Telegram. It does not currently render a finished MP4 or upload/publish videos.

## The 12 specialist agents

1. Trend Scout — finds evidence-backed timely topics.
2. Market & Monetization Analyst — scores demand, competition, advertiser suitability, repeatability, and feasibility without inventing RPM.
3. Retention & Recommendation Analyst — improves hook, pacing, payoff, and viewer satisfaction; no claims of secret algorithm access.
4. Audience Strategist — defines the English-speaking target viewer.
5. Idea Director — selects an original topic balancing views and monetization suitability.
6. Fact Checker — identifies claims and sources requiring verification.
7. Hook Writer — creates strong, honest English openings.
8. English Scriptwriter — writes approximately 55 seconds of spoken English.
9. Storyboard Artist — maps the script to timed 9:16 scenes.
10. Visual Director — specifies original visual assets and prompts.
11. Editor & Sound Director — specifies captions, voice, cuts, and sound.
12. Quality, SEO & Monetization Readiness — checks originality, advertiser suitability, retention, metadata, and policy risks.

These are 12 separately prompted specialist passes, not 12 independent paid subscriptions or always-on autonomous models. They currently share one configured Gemini model.

## Growth and monetization principles

- Prioritize strong viewer satisfaction and retention, not misleading clickbait.
- Prefer original, fact-checked explainers with repeatable series potential.
- Avoid copied scripts, unlicensed clips, repetitive mass-produced templates, and low-effort slideshows.
- Treat US/UK/Canada/Australia targeting as a content-packaging hypothesis until channel analytics confirm audience geography.
- No system can guarantee views, revenue, RPM, or YouTube Partner Program acceptance. Shorts revenue depends on eligibility, audience, ad-market factors, and platform rules.

## What runs today

- Daily GitHub Actions workflow (manual dispatch also available).
- Optional YouTube Data API search for recent public topic signals.
- 12 sequential Gemini specialist passes.
- Saves timestamped JSON and Markdown production briefs.
- Optional Telegram text notification.

## Required GitHub Actions secrets

- `GEMINI_API_KEY` — Gemini API key.
- `YOUTUBE_DATA_API_KEY` — optional; enables public YouTube search signals.
- `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` — optional; enables Telegram notifications.

Set repository variable `SHORTS_NICHE` to the channel niche. Default: `AI, future technology, science breakthroughs, and surprising explainers`. Optional variables: `SHORTS_LANGUAGE` (default `English`), `SHORTS_DURATION_SECONDS` (default `55`), `GEMINI_MODEL` (default `gemini-2.5-flash`).

## Not yet connected

Actual image/video generation, voice rendering, MP4 editing, YouTube OAuth upload, channel analytics, and scheduled publishing still require separate provider integrations and credentials. GitHub connection alone does not grant access to YouTube or Telegram. Do not paste API tokens into source files or chat; add them as repository Actions secrets. The workflow never publishes automatically.

## Run

GitHub → Actions → Daily AI Shorts Draft → Run workflow. Download the generated artifact from the workflow run.
