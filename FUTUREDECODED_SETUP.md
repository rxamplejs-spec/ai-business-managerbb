# FutureDecoded — Setup and readiness

## Active components
- GitHub repository: `rxamplejs-spec/ai-business-managerbb`
- Vercel project: `ai-business-managerbb`
- Gemini: configured for research and content drafting.
- YouTube: connected through Windsor.ai, but this workflow does not upload or publish.
- WhatsApp: the workflow supports **text-only** delivery of the content pack when WhatsApp Cloud API credentials are configured as GitHub Actions secrets.

## Production workflow
The manual GitHub Actions workflow **FutureDecoded Shorts Content Pack**:
- Runs daily at 19:00 Egypt time and creates an English 55-second Short package exclusively about cats and dogs; manual runs remain available.
- Produces a timed scene-by-scene visual/editing guide, captions, editing notes, title, description, hashtags, and fact-check sources.
- Exports Markdown and JSON as a GitHub Actions artifact for 14 days.
- If WhatsApp Cloud API credentials are present, sends the text brief only.
- Never attaches, uploads, or sends an MP4/video file.
- Does not render video, consume Higgsfield media credits, or publish anything.

## Run it
GitHub → Actions → **FutureDecoded Shorts Content Pack** → Run workflow. Download the artifact from the completed run. If WhatsApp is configured, the same text brief is sent there.

## WhatsApp text-only configuration
Add these under GitHub → repository Settings → Secrets and variables → Actions → Secrets:
- `WHATSAPP_CLOUD_ACCESS_TOKEN`
- `WHATSAPP_PHONE_NUMBER_ID`
- `WHATSAPP_TO` (recipient in international format, digits only)

Optional Actions variable:
- `WHATSAPP_GRAPH_API_VERSION` (defaults to `v23.0`)

If these secrets are absent, WhatsApp is skipped and the content pack remains downloadable as an artifact. No WhatsApp credentials are currently confirmed in this project, so do not assume delivery is active.

## Content direction
- Cats and dogs only: funny moments, playful interactions, cute behavior, safe challenges, and verified animal-behavior facts.
- Historical mysteries, AI explainers and unrelated subjects are excluded.
- AI-generated scenes must be presented as fictional, not as real footage. Animal welfare rules prohibit distress or dangerous stunts.

## Not included
- Video generation or editing.
- Automatic YouTube upload/publication.
- Private YouTube Analytics through Vercel; OAuth credentials remain unconfigured.

## Safety
- No paid video generation is triggered.
- No video or media is sent through WhatsApp.
- No automatic public publishing is enabled.
- Keep credentials in encrypted GitHub/Vercel secrets, never in source code or chat. Rotate any credentials previously pasted into chat.
