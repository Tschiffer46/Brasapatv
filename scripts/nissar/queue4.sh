# $1 = half (a or b). Two parts at a time: four at once need more memory than the machine has.
cd "$(dirname "$0")/.."; h=$1
part(){ python3 tool/render4.py $h $1 > r4/render$h$1.log 2>&1 || echo "DEL $h$1 MISSLYCKADES"; }
(part 0; part 1) & (part 2; part 3) & wait
want=(490 490 490 491); for p in 0 1 2 3; do n=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 r4/$h$p.mp4 | tr -d ,); echo "del $h$p: $n av ${want[$p]} rutor"; [ "$n" = "${want[$p]}" ] || { echo STOPP; exit 1; }; done
echo DELAR-KLARA $h
