# AI Business Manager

A browser-first starter workspace for managing an AI-assisted digital content business.

## Included
- Responsive Arabic RTL dashboard.
- Task queue, content pipeline, approval queue, and basic financial tracking.
- Demo data stored in the browser.
- Cloudflare Worker starter endpoint for server-side Gemini calls.
- GitHub Actions workflow for GitHub Pages.

## Important status
This is a starter application, not an autonomous revenue-generating agent. The dashboard currently uses demo/local data. AI calls, YouTube publishing, analytics ingestion, and payment integrations are not connected yet. No revenue is guaranteed.

## Deploy the dashboard
1. In GitHub, open Settings → Pages.
2. Set Build and deployment source to GitHub Actions.
3. The included workflow deploys the site on pushes to main.

## AI endpoint
Deploy worker/src/index.js as a Cloudflare Worker and add GEMINI_API_KEY as a Worker secret. Never put API keys in browser code or GitHub files.

Before public production use, add authentication, rate limiting, quotas, abuse protection, and provider-specific validation.

## Safety defaults
- No automatic publishing.
- No spending or purchases.
- Approval required before external actions.
- API keys must be stored as server-side secrets.
