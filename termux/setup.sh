#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

echo "[1/4] Updating Termux packages..."
pkg update -y
pkg upgrade -y
echo "[2/4] Installing FFmpeg, Python and fonts..."
pkg install -y python ffmpeg fontconfig ttf-dejavu curl jq
echo "[3/4] Installing Python dependencies..."
python -m pip install --upgrade pip
python -m pip install edge-tts
echo "[4/4] Creating workspace..."
mkdir -p "$HOME/FutureDecoded/inbox" "$HOME/FutureDecoded/output" "$HOME/FutureDecoded/tmp"
mkdir -p /storage/emulated/0/Movies/FutureDecoded
cp "$(dirname "$0")/render_short.py" "$HOME/FutureDecoded/render_short.py"
cp "$(dirname "$0")/run_pipeline.sh" "$HOME/FutureDecoded/run_pipeline.sh"
cp "$(dirname "$0")/start.sh" "$HOME/FutureDecoded/start.sh"
chmod +x "$HOME/FutureDecoded/start.sh"
chmod +x "$HOME/FutureDecoded/run_pipeline.sh"
echo
echo "Setup complete."
echo "Put a FutureDecoded API response JSON file in: $HOME/FutureDecoded/inbox/"
echo "Then run: bash $HOME/FutureDecoded/run_pipeline.sh /path/to/response.json"
