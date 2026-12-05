# FutureDecoded Shorts Content Pack

The workflow creates one English YouTube Shorts content pack per daily scheduled run (19:00 Egypt time) or manual run. Niche: cats and dogs only.

## 12 specialist passes
1. Trend Scout
2. Market & Monetization Analyst
3. Retention Analyst
4. Audience Strategist
5. Idea Director
6. Fact Checker
7. Hook Writer
8. English Scriptwriter
9. Storyboard Artist
10. Visual Director
11. Editor & Sound Director
12. Quality and SEO Reviewer

These are coordinated specialist passes using one Gemini model, not twelve independent paid agents.

## Content scope
Funny cat and dog moments, playful cat-dog interactions, cute pet behavior, safe enrichment challenges, and carefully sourced animal-behavior facts. Old history and AI topics are excluded.

## Output
- English narration script for an approximately 55-second Short.
- Timed scene-by-scene visual and editing guide.
- On-screen captions and editing notes.
- Title, description and 3–5 hashtags.
- Fact-check sources and 12 specialist reviews.
- Markdown and JSON artifacts retained for 14 days.

## WhatsApp
If WhatsApp Cloud API secrets are configured, the workflow sends the content pack as text only. It never attaches or sends video or other media. Without those secrets, the pack is available in the GitHub Actions artifact.

Required secrets: `WHATSAPP_CLOUD_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_TO`.

## Run
GitHub → Actions → **FutureDecoded Shorts Content Pack** → Run workflow.

## It does not
- Generate a video file or spend Higgsfield credits.
- Upload or publish to YouTube.
- Access private YouTube Analytics unless OAuth is configured.
