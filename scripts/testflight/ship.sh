#!/usr/bin/env bash
# ship.sh <EAS build id> <folder with the two films>
# Waits for the build, checks that the films inside the app are the ones just made, then sends it to Apple.
# Run in the folder with eas.json, logged in to Expo (npx eas-cli login, or EXPO_TOKEN).
set -euo pipefail
id=$1; films=$2; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
ask() { curl -sS https://api.expo.dev/graphql -H 'content-type: application/json' ${EXPO_TOKEN:+-H "authorization: Bearer $EXPO_TOKEN"} \
  -d "{\"query\":\"{ builds { byId(buildId: \\\"$id\\\") { status artifacts { applicationArchiveUrl } } } }\"}"; }
pick() { python3 -I -c "import json,sys; b=json.load(sys.stdin)['data']['builds']['byId']; print($1)"; }
status=
for _ in $(seq 160); do
  status=$(ask | pick "b['status']" || echo "?")
  case $status in FINISHED) break;; ERRORED|CANCELED) echo "Bygget: $status"; exit 1;; esac
  sleep 15
done
[ "$status" = FINISHED ] || { echo "Gav upp: bygget är fortfarande $status"; exit 1; }
curl -sSfL -o "$tmp/app.ipa" "$(ask | pick "b['artifacts']['applicationArchiveUrl']")"
for f in brasa-4k.mp4 brasa-1080.mp4; do      # build 5 to 7 were checked the same way: an old film in the folder is easy to miss
  a=$(unzip -p "$tmp/app.ipa" "Payload/*.app/$f" | sha256sum | cut -d' ' -f1); b=$(sha256sum < "$films/$f" | cut -d' ' -f1)
  [ "$a" = "$b" ] || { echo "STOPP: $f i appen är inte den nya filmen"; exit 1; }; echo "$f: rätt film i appen"
done
${EAS:-npx eas-cli} submit -p ios --profile production --id "$id" --non-interactive --no-wait
