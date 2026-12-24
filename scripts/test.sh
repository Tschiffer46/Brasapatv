#!/usr/bin/env bash
# The logic both apps share, tested without a Mac. Needs swiftc (swift.org) and
# zlib's header; any arguments are pairs of a track and its raw frames.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
${SWIFTC:-swiftc} -O -I tests/czlib -o "$out/prov" \
  ios/Shared/Show.swift ios/Shared/Midnight.swift ios/Shared/LabelTrack.swift tests/main.swift
"$out/prov" "$@"
