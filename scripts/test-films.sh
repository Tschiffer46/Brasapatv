#!/usr/bin/env bash
# Puts the small test films where the project expects the real ones, so that the
# apps can be built without the gigabyte of film that is not in git.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p ios/Film
for f in jul nyar jubel; do
  if [ -e "ios/Film/$f-4k.mp4" ]; then echo "ios/Film has real films, nothing done" >&2; exit 1; fi
done
cp tests/film/* ios/Film/
for f in jul nyar jubel; do cp "ios/Film/$f-1080.mp4" "ios/Film/$f-4k.mp4"; done
