#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
BASE="https://ai-business-managerbb.vercel.app"
CHANNEL="https://youtube.com/@futuredecoded-q7u"
WORK="$HOME/FutureDecoded"
CFG="$HOME/.config/futuredecoded"
TOKEN_FILE="$CFG/agent_token"
mkdir -p "$WORK/inbox" "$CFG"
chmod 700 "$CFG"

if [ ! -s "$TOKEN_FILE" ]; then
  printf "Paste the FutureDecoded agent token (not the Gemini API key): "
  read -r -s TOKEN
  printf "\n"
  if [ -z "$TOKEN" ]; then echo "Token is required."; exit 2; fi
  printf "%s" "$TOKEN" > "$TOKEN_FILE"
  chmod 600 "$TOKEN_FILE"
fi
TOKEN="$(cat "$TOKEN_FILE")"
RESPONSE="$WORK/inbox/latest-response.json"
HTTP_CODE="$(curl -sS -o "$RESPONSE" -w '%{http_code}' \
  -X POST "$BASE/api/futuredecoded/run" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  --data "{\"channel_url\":\"$CHANNEL\"}")"

if [ "$HTTP_CODE" != "200" ]; then
  echo "Backend request failed (HTTP $HTTP_CODE). Response:"
  jq . "$RESPONSE" 2>/dev/null || cat "$RESPONSE"
  if [ "$HTTP_CODE" = "401" ]; then
    echo "If the token was rotated, remove $TOKEN_FILE and run again."
  fi
  exit 1
fi
if [ "$(jq -r '.ok // false' "$RESPONSE")" != "true" ]; then
  echo "Backend did not return a successful production brief:"
  jq . "$RESPONSE"
  exit 1
fi
echo "Production brief received. Rendering the Short locally..."
bash "$WORK/run_pipeline.sh" "$RESPONSE"
