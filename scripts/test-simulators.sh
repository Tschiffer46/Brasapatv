#!/usr/bin/env bash
# A TV and a phone in simulators on one Mac. Takes screenshots of what a person
# would see, and checks that what is changed on the phone arrives at the TV.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p shots
app=se.agiletransition.brasa

pick() {
  xcrun simctl list devices available -j | python3 -c "
import json, sys
d = json.load(sys.stdin)['devices']
hits = [x for k, v in sorted(d.items()) if '$1' in k for x in v if '$2' in x['name']]
print(hits[-1]['udid'])"
}
tv=$(pick tvOS 4K)
phone=$(pick iOS 'iPhone 16')
xcrun simctl boot "$tv"
xcrun simctl boot "$phone"
xcrun simctl bootstatus "$tv" -b > /dev/null
xcrun simctl bootstatus "$phone" -b > /dev/null
xcrun simctl install "$tv" build/Build/Products/Release-appletvsimulator/Brasa.app
xcrun simctl install "$phone" build/Build/Products/Release-iphonesimulator/Brasa.app

shot() { xcrun simctl io "$1" screenshot "shots/$2.png" > /dev/null 2>&1; echo "bild $2"; }
# What the app on the simulator has saved, as JSON. Read from the file: the
# defaults command does not see the app's own settings on tvOS.
saved() {
  python3 - "$(xcrun simctl get_app_container "$1" "$app" data)/Library/Preferences/$app.plist" <<'P'
import plistlib, sys
try: print(plistlib.load(open(sys.argv[1], 'rb')).get('show', b'').decode())
except FileNotFoundError: pass
P
}
wait_for() {   # <simulator> <text in the saved show> <seconds>
  for _ in $(seq "$3"); do
    if saved "$1" | grep -qF "$2"; then return 0; fi
    sleep 1
  done
  return 1
}
result=0
fail() { echo "::error::$1"; result=1; }

show='{"theme":"THEME","names":["Astrid","Bo","Cilla","Dag","Ebba","Folke","Greta","Hugo","Ida","Jöns"],"julText":"God Jul önskar provet","sound":false,"changed":CHANGED}'
christmas=${show/THEME/jul}
newyear=${show/THEME/nyar}

# The TV by itself.
SIMCTL_CHILD_BRASA_CODE=4711 xcrun simctl launch --terminate-running-process "$tv" $app
sleep 8;  shot "$tv" tv-1-forsta-start
SIMCTL_CHILD_BRASA_CODE=4711 SIMCTL_CHILD_BRASA_SHOW=${christmas/CHANGED/1} xcrun simctl launch --terminate-running-process "$tv" $app
sleep 32; shot "$tv" tv-2-jul

# A phone with the right code: the newer show wins, and the TV changes its film.
SIMCTL_CHILD_BRASA_CODE=4711 SIMCTL_CHILD_BRASA_SHOW=${newyear/CHANGED/3} xcrun simctl launch --terminate-running-process "$phone" $app
if wait_for "$tv" '"nyar"' 40; then echo "Tv:n fick telefonens ändring"; else fail "Telefonens ändring kom aldrig fram"; fi
sleep 3; shot "$phone" telefon-1-ansluten; shot "$tv" tv-3-nyar

# With the wrong one it gets nowhere, even with a newer show. After the right
# one, so that it is known that a change would have been seen.
SIMCTL_CHILD_BRASA_CODE=1234 SIMCTL_CHILD_BRASA_SHOW=${christmas/CHANGED/9} xcrun simctl launch --terminate-running-process "$phone" $app
sleep 25; shot "$phone" telefon-2-fel-kod
if ! saved "$tv" | grep -qF '"nyar"'; then fail "En telefon med fel kod ändrade tv:n"; fi

# Midnight, ordered from the phone.
SIMCTL_CHILD_BRASA_CODE=4711 SIMCTL_CHILD_BRASA_REHEARSE=1 SIMCTL_CHILD_BRASA_SHOW=${newyear/CHANGED/4} xcrun simctl launch --terminate-running-process "$phone" $app
sleep 9
for i in 1 2 3 4 5 6 7 8; do shot "$tv" "tv-4-tolvslag-$i"; sleep 1.5; done
sleep 40; shot "$tv" tv-5-efterat

# Both must still be alive at the end.
for d in "$tv" "$phone"; do
  xcrun simctl spawn "$d" launchctl list | grep -q "$app" || fail "En av apparna har kraschat"
done
for d in "$tv" "$phone"; do
  xcrun simctl spawn "$d" log show --last 15m --style compact --predicate "subsystem == '$app'" 2> /dev/null | tail -40 | cut -c1-200 || true
done
find ~/Library/Logs/DiagnosticReports -name 'Brasa*' -exec cp {} shots/ \; 2> /dev/null || true
exit $result
