#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

echo "[1/4] Updating Termux packages..."
pkg update -y
pkg upgrade -y
echo "[2/4] Installing FFmpeg, Python and fonts..."
pkg install -y python ffmpeg fontconfig ttf-dejavu curl jq
echo "[3/4] Installing Python dependencies..."
python -m pip install --upgrade pip
python -m pip install edge-tts google-api-python-client google-auth google-auth-httplib2
echo "[4/4] Creating workspace..."
mkdir -p "$HOME/FutureDecoded/inbox" "$HOME/FutureDecoded/output" "$HOME/FutureDecoded/tmp"
mkdir -p "$HOME/.config/futuredecoded" /storage/emulated/0/Movies/FutureDecoded
cp "$(dirname "$0")/render_short.py" "$HOME/FutureDecoded/render_short.py"
cp "$(dirname "$0")/run_pipeline.sh" "$HOME/FutureDecoded/run_pipeline.sh"
cp "$(dirname "$0")/start.sh" "$HOME/FutureDecoded/start.sh"
cp "$(dirname "$0")/send_whatsapp.sh" "$HOME/FutureDecoded/send_whatsapp.sh"
cp "$(dirname "$0")/upload_youtube.py" "$HOME/FutureDecoded/upload_youtube.py"
cp "$(dirname "$0")/youtube.env.example" "$HOME/.config/futuredecoded/youtube.env.example"
cp "$(dirname "$0")/whatsapp.env.example" "$HOME/.config/futuredecoded/whatsapp.env.example"
chmod +x "$HOME/FutureDecoded/start.sh" "$HOME/FutureDecoded/run_pipeline.sh" "$HOME/FutureDecoded/send_whatsapp.sh" "$HOME/FutureDecoded/upload_youtube.py"
chmod 700 "$HOME/.config/futuredecoded"
echo
echo "Setup complete."
echo "Local renderer installed in: $HOME/FutureDecoded"
echo "Optional WhatsApp Cloud API template: $HOME/.config/futuredecoded/whatsapp.env.example"
echo "Copy it to whatsapp.env and add Meta Cloud API credentials only after creating/authorizing a Meta app."
echo "No YouTube upload or auto-publishing is enabled."
