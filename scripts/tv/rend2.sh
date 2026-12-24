# rend2.sh <look> <out> <pose list letters> : two lanes, every gnome, skips what exists
cd "$(dirname "$0")"; export PYTHONWARNINGS=ignore
lane(){ for g in $4; do for l in $3; do nice -n 5 venv/bin/python ${SCR:-nisse2.py} look=$1 i=$g poses=p$l$g.json out=$2 threads=3 spp=12 2>&1 | grep -E '^done|rror'; done; done; }
lane $1 $2 "$3" "0 2 4 6 8" & lane $1 $2 "$3" "9 1 3 5 7" & wait; echo "KLAR $1 $(date +%T)"
