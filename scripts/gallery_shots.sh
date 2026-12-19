#!/bin/sh
# Homepage thumbnails for the gallery index (docs/gallery/<design>.jpg).
# Needs the preview server (scripts/serve.sh) running.
cd "$(dirname "$0")/.." || exit 1
mkdir -p docs/gallery
for d in $(ls designs); do
  [ -f "designs/$d/templates.py" ] || continue
  case "$d" in _*) continue;; esac
  node scripts/scrollshot.mjs "/$d/" "/tmp/prc-gallery-$d" 1440 900 0 >/dev/null && mv "/tmp/prc-gallery-$d-0.png" "/tmp/prc-gallery-$d.png"
  sips -s format jpeg -s formatOptions 80 --resampleWidth 960 "/tmp/prc-gallery-$d.png" --out "docs/gallery/$d.jpg" >/dev/null
  echo "docs/gallery/$d.jpg"
done
