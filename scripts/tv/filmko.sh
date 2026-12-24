#!/bin/bash
# filmko.sh <log to wait for> <word> <look> <half>…: renders laps, two quarters at a time, skips the ones that exist
cd $WORK; log=$1; word=$2; look=$3; shift 3
until grep -q "$word" "$log"; do sleep 10; done
for h in "$@"; do for p in 0 1 2 3; do echo "$h $p"; done; done | xargs -P 2 -L 1 bash -c '[ -e r5/'$look'_$0$1.trk ] || nice -n 8 python3 tool/rendtv.py '$look' $0 $1 > r5/r_'$look'_$0$1.log 2>&1 || echo "FEL '$look' $0 $1"'
echo "FILM KLAR $look $* $(date +%T)"
