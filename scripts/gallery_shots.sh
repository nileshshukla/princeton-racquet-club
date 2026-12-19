#!/bin/sh
# Homepage thumbnails for the gallery index (docs/gallery/<design>.jpg).
# Needs the preview server (scripts/serve.sh) running.
cd "$(dirname "$0")/.." || exit 1
mkdir -p docs/gallery
for d in $(ls designs); do
  [ -f "designs/$d/templates.py" ] || continue
  case "$d" in _*) continue;; esac
  scripts/shot.sh "/$d/" "/tmp/prc-gallery-$d.png" 1440 900 >/dev/null
  sips -s format jpeg -s formatOptions 80 --resampleWidth 960 "/tmp/prc-gallery-$d.png" --out "docs/gallery/$d.jpg" >/dev/null
  echo "docs/gallery/$d.jpg"
done
