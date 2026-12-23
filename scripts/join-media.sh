#!/usr/bin/env bash
# GitHub refuses files over 100 MB, so the 4K film is stored in parts. The build
# joins them before Xcode runs, and stops if a part is missing or damaged: the
# app would otherwise ship with a black screen.
set -euo pipefail
cd "$(dirname "$0")/.."
cat media/brasa-4k.mp4.part* > ios/Brasa/brasa-4k.mp4
shasum -a 256 -c media/brasa-4k.sha256
