#!/usr/bin/env bash
# Stops the build when the films are missing, or are the small ones for tests:
# the app would otherwise ship with a black screen, or two seconds of fire.
set -euo pipefail
cd "$(dirname "$0")/.."
for f in jul nyar jubel; do
  for q in 4k 1080; do
    file="ios/Film/$f-$q.mp4"
    [ -s "$file" ] || { echo "$file saknas" >&2; exit 1; }
    size=$(wc -c < "$file")
    [ "$size" -gt 20000000 ] || { echo "$file är bara $size byte: en provfilm?" >&2; exit 1; }
  done
  [ -s "ios/Film/$f.spar" ] || { echo "ios/Film/$f.spar saknas" >&2; exit 1; }
done
echo "Alla filmer finns."
