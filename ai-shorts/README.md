# FutureDecoded AI Shorts Studio

The workflow creates one English YouTube Short production pack per manual run. It optimizes for evidence quality, audience retention, originality, advertiser suitability, and repeatability. Views and revenue are not guaranteed.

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

## What the workflow produces
- Research-backed English narration of approximately 110–140 words.
- Exactly 7 timed scenes, each 8 seconds.
- Higgsfield Seedance 2.5 prompts for vertical 9:16 clips.
- Continuity guidance, captions, title, description, hashtags, and fact-check sources.
- A final edit target of approximately 55 seconds.
- JSON and Markdown artifacts retained for 14 days.

## What it does not do
- It does not generate video files or spend Higgsfield credits.
- It does not upload or publish to YouTube.
- It does not read private YouTube Analytics through the Vercel API unless OAuth is separately configured.

## Run
GitHub → Actions → **FutureDecoded Higgsfield Prompt Pack** → Run workflow. Download the artifact and generate the clips in Higgsfield after checking cost.

## Required GitHub Actions secret
- `GEMINI_API_KEY`

Optional:
- `YOUTUBE_DATA_API_KEY` for public YouTube search/channel signals.

## Publishing
The YouTube account is connected through Windsor.ai, but its upload action requires a public video URL (maximum 100 MB). GitHub Actions artifacts and Higgsfield media-library IDs are not directly accepted. A secure temporary media handoff and explicit owner approval are required before uploading.
