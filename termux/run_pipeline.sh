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
mkdir -p "$OUT" /storage/emulated/0/Movies/FutureDecoded
python "$WORK/render_short.py" "$INPUT" --output "$OUT"
LATEST="$(ls -t "$OUT"/*.mp4 2>/dev/null | head -n 1 || true)"
if [ -z "$LATEST" ]; then echo "No MP4 was generated."; exit 1; fi
cp "$LATEST" /storage/emulated/0/Movies/FutureDecoded/
echo
echo "READY FOR REVIEW:"
echo "/storage/emulated/0/Movies/FutureDecoded/$(basename "$LATEST")"
