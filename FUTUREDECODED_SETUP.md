# FutureDecoded — Setup and readiness

## Active components
- GitHub repository: `rxamplejs-spec/ai-business-managerbb`
- Vercel project: `ai-business-managerbb`
- Gemini: configured in Vercel; GitHub Actions has a Gemini secret used by the existing workflow.
- Higgsfield: connected in ChatGPT for interactive generation; no server-side Higgsfield API credential is configured in Vercel.
- YouTube: connected through Windsor.ai for analytics and upload actions.

## Production workflow
The manual GitHub Actions workflow **FutureDecoded Higgsfield Prompt Pack**:
- Uses Gemini to create a research-backed English script and fact-check package.
- Produces exactly seven vertical 9:16 Higgsfield Seedance 2.5 scene prompts, 8 seconds each.
- Targets a 55-second final edit.
- Uploads the research/prompt package as a GitHub Actions artifact for 14 days.
- Does not render video, consume Higgsfield media credits, or publish anything.

## Run it
GitHub → Actions → FutureDecoded Higgsfield Prompt Pack → Run workflow. Download the resulting artifact from the completed run.

## Remaining blockers
1. **Video rendering:** use the connected Higgsfield workflow after a cost estimate; the ChatGPT plugin connection is not available as a backend credential inside Vercel/GitHub Actions.
2. **YouTube OAuth:** Vercel is missing `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, and `YOUTUBE_REFRESH_TOKEN`. The existing OAuth start/callback routes are present but cannot complete until the Google OAuth client is configured and approved.
3. **Media handoff:** Windsor.ai upload accepts a public video URL up to 100 MB. GitHub artifacts and Higgsfield media-library IDs are not directly accepted. A secure temporary hosting step is still needed.
4. **Approval:** every final video must be reviewed and explicitly approved before upload/public publication.

## Safety and cost
- Do not enable any paid video generation without checking the account's quoted credits and available balance.
- The current connected Higgsfield profile showed no free generation allowance on 2026-12-04.
- No automatic public publishing is enabled.
- Keep secrets in encrypted environment variables; rotate credentials previously shared in chat.
