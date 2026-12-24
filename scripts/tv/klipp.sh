#!/bin/bash
# klipp.sh <look> <film name> <half>…: joins the quarters to a film in two sizes with its track, in ios/Film
set -e; cd "$(dirname "$0")/.."; look=$1; name=$2; shift 2; F=/home/user/brasapatv/ios/Film; mkdir -p $F; L=r5/$name.list; : > $L; trk=()
for h in "$@"; do for p in 0 1 2 3; do echo "file '${look}_$h$p.mp4'" >> $L; trk+=(r5/${look}_$h$p.trk); done; done
C="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart"
ffmpeg -v error -y -f concat -safe 0 -i $L -c copy -tag:v hvc1 $C r5/$name-4k.mp4
nice -n 5 ffmpeg -v error -y -i r5/$name-4k.mp4 -an -vf scale=1920:1080:flags=lanczos,format=yuv420p -c:v libx264 -preset fast -crf 21 -profile:v high -level 4.1 -maxrate 9M -bufsize 14M -g 48 $C r5/$name-1080.mp4
python3 tool/track.py $look r5/$name.spar "${trk[@]}"
n=$(python3 -c "import json,struct;d=open('r5/$name.spar','rb').read();print(json.loads(d[8:8+struct.unpack('<I',d[4:8])[0]])['frames'])")
for q in 4k 1080; do m=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 r5/$name-$q.mp4); [ "$m" = "$n" ] || { echo "FEL: $name-$q har $m rutor, spåret $n"; exit 1; }; done
mv r5/$name-4k.mp4 r5/$name-1080.mp4 r5/$name.spar $F/; ls -l $F | grep "$name"; echo "KLIPPT $name $n rutor"
