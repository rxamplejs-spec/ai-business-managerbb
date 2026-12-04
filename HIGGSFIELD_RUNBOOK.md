# FutureDecoded Higgsfield prompt pack — manual operation

This workflow is intentionally manual and does not spend video credits.

1. Open GitHub Actions: https://github.com/rxamplejs-spec/ai-business-managerbb/actions/workflows/daily-shorts.yml
2. Run **FutureDecoded Higgsfield Prompt Pack**.
3. Wait for completion and download the artifact named `futuredecoded-higgsfield-prompts-<run>`.
4. Open `higgsfield-prompts.md` or `higgsfield-prompts.json`.
5. For each of the seven scenes, open Higgsfield, select Seedance 2.5, set 9:16 and 8 seconds, paste the scene prompt, and check the estimated credit cost before generating.
6. Generate the seven clips only if the account balance and price are acceptable.
7. Generate English narration, add captions, and assemble/trim the video to 55 seconds.
8. Review the final MP4 and its facts, music, rights, title, and description.
9. Keep it private or unlisted for review. Publish only after explicit owner approval.

## Important
- Current connected Higgsfield workspace balance (2026-12-04): 10 credits on the Free plan. A preflight quote for seven 8-second Seedance 2.5 clips at 9:16/720p was 392 credits (224 for four clips + 168 for three clips). The current balance is insufficient; do not submit generation. Actual quote may change by model settings and account pricing.
- This estimate does not include retries, narration, image generation, or editing.
- The connected Higgsfield tool is interactive in ChatGPT; no server-side Vercel Higgsfield API credential is configured.
- YouTube is connected through Windsor.ai, but upload requires a publicly accessible video URL up to 100 MB. A secure temporary media handoff is still missing.
- Vercel YouTube OAuth is not configured. Private analytics and direct Vercel upload are unavailable until Google OAuth client credentials and refresh token are configured.
- Do not paste API keys or OAuth tokens into chat or source code.
- Nothing in this workflow publishes automatically.

## Higgsfield project created
A private project named `FutureDecoded — Shorts Production` and a `01 — Shorts Drafts` folder were created in the connected Higgsfield workspace. The project currently has no generated assets.
