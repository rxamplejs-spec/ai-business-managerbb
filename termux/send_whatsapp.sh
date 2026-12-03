#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
if [ "$#" -lt 1 ] || [ ! -f "$1" ]; then
  echo "Usage: bash send_whatsapp.sh /path/to/video.mp4"
  exit 2
fi
VIDEO="$1"
CFG="$HOME/.config/futuredecoded/whatsapp.env"
if [ ! -s "$CFG" ]; then
  echo "WhatsApp Cloud API is not configured. Create $CFG from whatsapp.env.example."
  exit 3
fi
set -a
. "$CFG"
set +a
: "${WHATSAPP_ACCESS_TOKEN:?Missing WHATSAPP_ACCESS_TOKEN}"
: "${WHATSAPP_PHONE_NUMBER_ID:?Missing WHATSAPP_PHONE_NUMBER_ID}"
: "${WHATSAPP_TO:?Missing WHATSAPP_TO (international format, digits only)}"
: "${WHATSAPP_GRAPH_VERSION:?Missing WHATSAPP_GRAPH_VERSION}"
API="https://graph.facebook.com/$WHATSAPP_GRAPH_VERSION"
MEDIA="$(curl -fsS -X POST "$API/$WHATSAPP_PHONE_NUMBER_ID/media" \
  -H "Authorization: Bearer $WHATSAPP_ACCESS_TOKEN" \
  -F "messaging_product=whatsapp" -F "type=video/mp4" -F "file=@$VIDEO;type=video/mp4")"
MEDIA_ID="$(printf '%s' "$MEDIA" | jq -r '.id // empty')"
if [ -z "$MEDIA_ID" ]; then echo "WhatsApp media upload failed:"; printf '%s\n' "$MEDIA"; exit 1; fi
CAPTION="${WHATSAPP_VIDEO_CAPTION:-FutureDecoded Short — please review. Reply APPROVE or REVISE: followed by your changes.}"
BODY="$(jq -n --arg to "$WHATSAPP_TO" --arg id "$MEDIA_ID" --arg caption "$CAPTION" '{messaging_product:"whatsapp",recipient_type:"individual",to:$to,type:"video",video:{id:$id,caption:$caption}}')"
RESULT="$(curl -fsS -X POST "$API/$WHATSAPP_PHONE_NUMBER_ID/messages" \
  -H "Authorization: Bearer $WHATSAPP_ACCESS_TOKEN" -H "Content-Type: application/json" -d "$BODY")"
if [ -z "$(printf '%s' "$RESULT" | jq -r '.messages[0].id // empty')" ]; then
  echo "WhatsApp message was not confirmed:"; printf '%s\n' "$RESULT"; exit 1
fi
echo "WhatsApp accepted the video message. Delivery status must still be checked in Meta."
