#!/usr/bin/env bash
# One-time macOS setup. Run from the repo root.
set -euo pipefail
command -v brew >/dev/null || { echo "Install Homebrew first: https://brew.sh"; exit 1; }
brew install python android-platform-tools jadx apktool
brew install --cask wireshark || true
mkdir -p captures
python3 -m venv .venv
.venv/bin/pip install -U pip
.venv/bin/pip install -r requirements.txt
echo "Done. Activate with: source .venv/bin/activate"
echo "Grant Bluetooth to your terminal: System Settings → Privacy & Security → Bluetooth"
