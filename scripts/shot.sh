#!/bin/sh
# Screenshot a page from the local preview server.
#   scripts/shot.sh /rally/ /tmp/rally-home.png [width] [height]
# width defaults to 1440, height to 2400 (tall, to see several sections).
# Mobile: scripts/shot.sh /rally/ /tmp/rally-mobile.png 390 2400
# Headless Chrome will not size a window under ~500px, so narrow widths are
# rendered in an iframe of exactly that width (output image is 520px wide).
# REDUCED=1 scripts/shot.sh ... forces prefers-reduced-motion (final, static state).
# WAIT=ms sets how long the page runs before capture (default 15000 virtual ms).
PORT="${PRC_PORT:-8765}"
P="$1"; OUT="$2"; W="${3:-1440}"; H="${4:-2400}"
URL="http://localhost:$PORT/princeton-racquet-club$P"
WIN="$W"
if [ "$W" -lt 520 ]; then
  WRAP="$(mktemp -d)/wrap.html"
  printf '<html><body style="margin:0;background:#888"><iframe src="%s" style="border:0;width:%spx;height:%spx;display:block;background:#fff"></iframe></body></html>' "$URL" "$W" "$H" > "$WRAP"
  URL="file://$WRAP"; WIN=520
fi
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
  --user-data-dir="$(mktemp -d)" --run-all-compositor-stages-before-draw --virtual-time-budget="${WAIT:-15000}" ${REDUCED:+--force-prefers-reduced-motion} \
  --blink-settings=lazyLoadEnabled=false --window-size="$WIN,$H" \
  --screenshot="$OUT" "$URL" >/dev/null 2>&1
echo "$OUT"
