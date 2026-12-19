#!/bin/sh
# Print browser console messages and JS errors for a page on the preview server.
#   scripts/console.sh /aurora/
PORT="${PRC_PORT:-8765}"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
  --user-data-dir="$(mktemp -d)" --enable-logging=stderr --v=0 --virtual-time-budget=8000 \
  --dump-dom "http://localhost:$PORT/princeton-racquet-club$1" 2>&1 >/dev/null | grep 'CONSOLE' | grep -v 'chrome-extension://' | grep -v 'openstreetmap.org' | sed 's/^.*CONSOLE[^]]*] //' || true
