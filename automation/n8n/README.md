# FutureDecoded n8n video automation

This is an import-ready self-hosted n8n package for the Cats & Dogs channel. It renders an actual 55-second MP4 from Pexels portrait clips, adds English narration and captions, uploads the MP4 to Google Drive, then sends a Telegram notification containing the review/download link. It never publishes to YouTube.

## Prepared components
- render_and_deliver.py: Gemini script/storyboard generation, Pexels clip retrieval, FFmpeg vertical render, Edge TTS narration, Drive upload and Telegram message.
- Dockerfile: n8n image extended with FFmpeg, Python, requests and Edge TTS.
- docker-compose.yml: persistent n8n container with Cairo timezone.
- futuredecoded-daily.json: importable daily workflow (7 PM Cairo).

## Credentials required (not included in source)
1. Gemini API key.
2. Pexels API key (developer account; stock footage, not AI-generated footage).
3. Telegram bot token and numeric chat ID.
4. Google Drive OAuth client ID, client secret and refresh token with drive.file scope.
5. A strong n8n encryption key and unique admin password.

Put these in a local automation/n8n/.env file. Never commit the real .env. The GitHub Actions secret cannot be read back into this service; the Gemini key must be copied from its provider dashboard into the local secret store.

## Deployment
Requires a persistent Docker host supporting Docker Compose and outbound HTTPS. Vercel Hobby is not an n8n host and this repository does not contain a live n8n instance.
1. Copy .env.example to .env and fill the required credentials.
2. Build and start the stack with Docker Compose.
3. Open the n8n UI, import futuredecoded-daily.json, save, and activate the workflow.
4. Run it manually once and verify the MP4, Drive link, and Telegram message.

The Compose file sets NODES_EXCLUDE to keep Local File Trigger disabled while enabling the required Execute Command node. This node runs shell commands inside the n8n container; keep the instance private and do not give workflow-edit access to untrusted users. n8n Cloud does not support this local command-based design.

## Important limits
- Pexels footage is licensed stock footage illustrating the narration; it is not claimed to depict the exact narrated event.
- Edge TTS is an online speech service.
- Gemini and Pexels usage is subject to their quotas and terms.
- The Drive upload is shared as anyone-with-the-link reader so the download link works without sign-in. Do not upload private material.
- No YouTube upload or publication is performed. Human approval remains mandatory.
- These are prepared deployment files, not a claim that n8n has been deployed or credentials connected.
