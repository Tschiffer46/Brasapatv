#!/usr/bin/env bash
# Both apps for the simulators, without signing.
set -uo pipefail
cd "$(dirname "$0")/.."
xcodebuild -version
build() {
  xcodebuild -project ios/Brasa.xcodeproj -scheme "$1" -configuration Release -sdk "$2" \
    -destination "generic/platform=$3" -derivedDataPath build -IDEBuildingContinueBuildingAfterErrors=YES ARCHS=arm64 CODE_SIGNING_ALLOWED=NO build > "$1.log" 2>&1 \
    || { grep 'error:' "$1.log" | grep -v lstat | sort -u | head -60; tail -5 "$1.log"; return 1; }
  grep -E 'warning:' "$1.log" | sort -u | head -20 || true
}
status=0
build Brasa appletvsimulator 'tvOS Simulator' || status=1
build BrasaTelefon iphonesimulator 'iOS Simulator' || status=1
exit $status
