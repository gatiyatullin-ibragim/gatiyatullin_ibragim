#!/usr/bin/env bash
# Renders tools/cv/cv.html to assets/cv/Ibragim_Gatiyatullin_CV.pdf with headless Chromium.
# CHROME can point to any Chromium/Chrome binary; defaults to the Playwright headless shell.
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME="${CHROME:-$(ls -d "$HOME"/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell 2>/dev/null | tail -1)}"
mkdir -p assets/cv
"$CHROME" --headless --no-pdf-header-footer --print-to-pdf="assets/cv/Ibragim_Gatiyatullin_CV.pdf" "file://$PWD/tools/cv/cv.html"
echo "CV written to assets/cv/Ibragim_Gatiyatullin_CV.pdf"
