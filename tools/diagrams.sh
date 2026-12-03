#!/usr/bin/env bash
# Extracts the Mermaid diagrams from docs/03-design.md into docs/diagrams/*.mmd and renders them to SVG and PNG
# (the PNG goes into the PDF report: the submission files contain only text and images).
# Needs mermaid-cli (MMDC, e.g. node_modules/.bin/mmdc) and a Chromium binary (CHROME); neither is part of the site.
set -euo pipefail
cd "$(dirname "$0")/.."
MMDC="${MMDC:-mmdc}"
CHROME="${CHROME:-$(ls -d "$HOME"/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell 2>/dev/null | tail -1)}"
TMP="$(mktemp -d)"
printf '{"executablePath":"%s","args":["--no-sandbox"]}' "$CHROME" > "$TMP/puppeteer.json"
printf '{"theme":"neutral","themeVariables":{"fontFamily":"Helvetica, Arial, sans-serif","primaryColor":"#ece7dd","primaryBorderColor":"#0c0c0d","lineColor":"#0c0c0d","primaryTextColor":"#0c0c0d"}}' > "$TMP/config.json"
python3 - <<'PY'
import re
s = open("docs/03-design.md", encoding="utf-8").read()
names = ["sitemap", "architecture", "sequence-language-switch", "component-modules"]
blocks = re.findall(r"```mermaid\n(.*?)```", s, re.S)
assert len(blocks) == len(names), f"expected {len(names)} diagrams, found {len(blocks)}"
for n, b in zip(names, blocks):
    open(f"docs/diagrams/{n}.mmd", "w", encoding="utf-8").write(b)
PY
for f in docs/diagrams/*.mmd; do
  "$MMDC" -q -p "$TMP/puppeteer.json" -c "$TMP/config.json" -b white -i "$f" -o "${f%.mmd}.svg"
  "$MMDC" -q -p "$TMP/puppeteer.json" -c "$TMP/config.json" -b white -s 2 -i "$f" -o "${f%.mmd}.png"
done
echo "Rendered $(ls docs/diagrams/*.svg | wc -l | tr -d ' ') diagrams into docs/diagrams/"
