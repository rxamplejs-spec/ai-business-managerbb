# FutureDecoded backend setup

The Vercel production project serves the FutureDecoded API and the Termux renderer source is in this repository.

## Endpoints
- `GET /api/futuredecoded/health`: reports integration readiness without exposing secrets.
- `POST /api/futuredecoded/run`: Bearer-authenticated Gemini Shorts research and production brief.
- `POST /api/futuredecoded/revise`: Bearer-authenticated revision of a supplied draft using owner feedback. It is stateless: the caller must retain the prior draft and revised result.

## Vercel environment
Already present in production: `GEMINI_API_KEY` and `FUTUREDECODED_AGENT_TOKEN`.
Not configured in the latest health check:
- `YOUTUBE_DATA_API_KEY`: optional public YouTube Data API signals.
- `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`: OAuth credentials required for channel-owner upload and private analytics. Do not enable publishing without an explicit approval flow.
- `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_TO`, `WHATSAPP_GRAPH_VERSION`: WhatsApp Cloud API credentials. The current Termux sender reads these locally from `~/.config/futuredecoded/whatsapp.env`, not from Vercel.

## Termux
Run `bash termux/setup.sh`, then `bash ~/FutureDecoded/start.sh`.
The renderer uses FFmpeg + Edge TTS to create a typography-led vertical MP4. It does not currently generate AI images or stock footage.
To use direct WhatsApp Cloud API delivery, copy `~/.config/futuredecoded/whatsapp.env.example` to `whatsapp.env` and fill it with credentials from an authorized Meta app. The sender uploads the MP4 then sends it to the configured recipient. Meta account setup, recipient authorization, message-window/template rules, and possible charges apply.

## Important limits
- The Termux scripts cannot be installed or run on the owner's phone remotely from Vercel/GitHub.
- MacroDroid must be imported on the phone and granted file access before it can react to new MP4 files.
- The current WhatsApp helper sends a video outbound; it does not yet receive APPROVE/REVISE commands through a Meta webhook or persist approval state.
- YouTube upload and private Analytics are not configured. Publishing remains disabled.
- No InVideo credits are available in the connected workspace at the time of inspection.
