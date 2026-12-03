# AI Shorts Studio — 12-Agent Daily Pipeline

This folder adds the first safe production layer to AI Business Manager. It is deliberately **draft-first**: it researches available YouTube signals, creates a 55-second Arabic Shorts package, saves artifacts, and can notify Telegram. It does not upload or publish videos.

## The 12 specialist agents

1. Trend Scout — extracts candidate topics from YouTube search signals.
2. Market Analyst — scores audience demand and competition.
3. Algorithm Analyst — checks hook, retention, pacing, and viewer-intent fit (heuristics, not secret YouTube ranking access).
4. Audience Strategist — defines the target viewer and promise.
5. Idea Director — selects one original angle.
6. Fact Checker — flags claims that need reliable citations / human verification.
7. Hook Writer — creates the opening 1–3 seconds.
8. Scriptwriter — writes a concise Arabic script targeted to 55 seconds.
9. Storyboard Artist — maps narration to timed scenes.
10. Visual Director — writes image / footage prompts and visual continuity notes.
11. Editor & Sound Director — creates edit, captions, voice and sound instructions.
12. QA & SEO Publisher — checks timing, originality, title, description, hashtags and packaging.

These are 12 separately prompted specialist passes, not 12 independent paid subscriptions or 12 always-on autonomous models. They currently share one configured Gemini model.

## What runs today

- Daily GitHub Actions workflow (manual dispatch is also available).
- Optional YouTube Data API search for recent topic signals.
- 12 sequential Gemini specialist passes.
- Saves a timestamped JSON production brief and a Markdown script/storyboard.
- Optional Telegram notification containing the result summary.

## Required GitHub Actions secrets

- `GEMINI_API_KEY` — Gemini API key.
- `YOUTUBE_DATA_API_KEY` — optional; enables YouTube public search signals.
- `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` — optional; enables Telegram notifications.

Set repository variable `SHORTS_NICHE` to the channel topic. Optional variables: `SHORTS_LANGUAGE` (default `Arabic`), `SHORTS_DURATION_SECONDS` (default `55`), `GEMINI_MODEL` (default `gemini-2.5-flash`).

## Not yet connected

Video/image generation, YouTube OAuth upload, scheduled publishing, and channel analytics require their own provider credentials and explicit setup. GitHub Actions cannot sign into your YouTube or Telegram accounts merely because GitHub is connected. Do not paste API tokens into source files or chat; add them as repository Actions secrets. The workflow never publishes automatically.

## Run

GitHub → Actions → Daily AI Shorts Draft → Run workflow. Or wait for the daily cron. Download the generated artifact from the workflow run.
