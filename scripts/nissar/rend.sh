cd "$(dirname "$0")"; for g in ${2:-0 1 2 3 4 5 6 7 8 9}; do venv/bin/python nisse.py i=$g poses=p$1$g.json out=ns threads=4 spp=12 2>&1 | grep -E '^done|rror'; done
