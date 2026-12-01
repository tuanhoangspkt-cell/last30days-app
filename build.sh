#!/usr/bin/env bash
set -euo pipefail

echo "==> Cloning last30days-skill engine into ./vendor_skill..."
rm -rf vendor_skill
git clone --depth 1 https://github.com/mvanhorn/last30days-skill.git vendor_skill

echo "==> Installing optional helpers (yt-dlp)..."
pip install --no-cache-dir -r requirements.txt || true

echo "==> Verifying engine..."
python3 vendor_skill/skills/last30days/scripts/last30days.py --diagnose || true
echo "==> Build completed."
