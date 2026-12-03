#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
if [ "$#" -lt 1 ]; then
  echo "Usage: bash run_pipeline.sh /path/to/futuredecoded-response.json"
  exit 2
fi
INPUT="$1"
if [ ! -f "$INPUT" ]; then echo "Input JSON not found: $INPUT"; exit 2; fi
WORK="$HOME/FutureDecoded"
OUT="$WORK/output"
DEST="/storage/emulated/0/Movies/FutureDecoded"
mkdir -p "$OUT" "$DEST"
python "$WORK/render_short.py" "$INPUT" --output "$OUT"
LATEST="$(ls -t "$OUT"/*.mp4 2>/dev/null | head -n 1 || true)"
if [ -z "$LATEST" ]; then echo "No MP4 was generated."; exit 1; fi
cp "$LATEST" "$DEST/"
FINAL="$DEST/$(basename "$LATEST")"
echo
echo "READY FOR REVIEW:"
echo "$FINAL"
if [ -s "$HOME/.config/futuredecoded/whatsapp.env" ]; then
  echo "WhatsApp Cloud API config found; attempting direct video delivery..."
  bash "$WORK/send_whatsapp.sh" "$FINAL"
else
  echo "WhatsApp Cloud API is not configured. The MacroDroid file-share macro can open the Android share sheet when the MP4 appears."
fi
echo "Nothing has been published to YouTube."
