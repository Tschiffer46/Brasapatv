#!/usr/bin/env bash
# The connection between the phone and the TV, on a Mac without simulators.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
swiftc -o "$out/prov" ios/Shared/Show.swift ios/Shared/Link.swift ios/Brasa/LinkServer.swift \
  ios/Telefon/LinkClient.swift tests/link/main.swift
status=0
"$out/prov" || status=$?
[ $status = 0 ] || log show --last 5m --style compact --predicate 'subsystem == "se.agiletransition.brasa"' | grep connection: | cut -c1-240 | head -60
exit $status
