#!/usr/bin/env bash
# ship.sh <profile> <EAS build id> [--check]
# Waits for the build, checks what is inside the app, then sends it to Apple.
# Profiles: production (the TV) and telefon. With --check nothing is sent.
# Run in the folder with eas.json, logged in to Expo (npx eas-cli login, or EXPO_TOKEN).
set -euo pipefail
profile=$1; id=$2; mode=${3:-}
case $profile in production) platform=AppleTVOS;; telefon) platform=iPhoneOS;; *) echo "Okänd profil: $profile"; exit 1;; esac
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
ask() { curl -sS https://api.expo.dev/graphql -H 'content-type: application/json' ${EXPO_TOKEN:+-H "authorization: Bearer $EXPO_TOKEN"} \
  -d "{\"query\":\"{ builds { byId(buildId: \\\"$id\\\") { status artifacts { applicationArchiveUrl } } } }\"}"; }
pick() { python3 -I -c "import json,sys; b=json.load(sys.stdin)['data']['builds']['byId']; print($1)"; }
status=
for _ in $(seq 240); do
  status=$(ask | pick "b['status']" || echo "?")
  case $status in FINISHED) break;; ERRORED|CANCELED) echo "Bygget: $status"; exit 1;; esac
  sleep 15
done
[ "$status" = FINISHED ] || { echo "Gav upp: bygget är fortfarande $status"; exit 1; }
curl -sSfL -o "$tmp/app.ipa" "$(ask | pick "b['artifacts']['applicationArchiveUrl']")"
unzip -p "$tmp/app.ipa" 'Payload/*.app/Info.plist' > "$tmp/Info.plist"
# Both apps share one bundle id, so the wrong one would be accepted without a word.
python3 -I - "$tmp/Info.plist" "$platform" <<'PY'
import plistlib,sys
p=plistlib.load(open(sys.argv[1],'rb')); got=p['CFBundleSupportedPlatforms']
print(p['CFBundleIdentifier'],p['CFBundleShortVersionString'],'bygge',p['CFBundleVersion'],got[0],'från system',p['MinimumOSVersion'])
sys.exit(0 if got==[sys.argv[2]] else 'STOPP: fel sorts app')
PY
if [ "$profile" = production ]; then
  # An old film in the folder is easy to miss, and nothing else would tell.
  for f in {jul,nyar,jubel}{-4k.mp4,-1080.mp4,.spar}; do
    a=$(unzip -p "$tmp/app.ipa" "Payload/*.app/$f" | sha256sum | cut -d' ' -f1); b=$(sha256sum < "ios/Film/$f" | cut -d' ' -f1)
    [ "$a" = "$b" ] || { echo "STOPP: $f i appen är inte den i ios/Film"; exit 1; }
  done
  echo "Rätt filmer i appen."
fi
ls -l "$tmp/app.ipa" | awk '{printf "%.0f MB\n", $5/1e6}'
[ "$mode" = --check ] && { echo "Bara kontroll, inget skickat."; exit 0; }
${EAS:-npx eas-cli} submit -p ios --profile "$profile" --id "$id" --non-interactive --no-wait
