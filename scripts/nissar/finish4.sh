# $@ = halves to join, in order; output r4/<halves>/
set -e; cd "$(dirname "$0")/.."; o=r4/$(printf %s "$@"); mkdir -p $o
for h in "$@"; do for p in 0 1 2 3; do echo "file '../$h$p.mp4'"; done; done > $o/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $o/list.txt -c copy -tag:v hvc1 -movflags +faststart $o/brasa-4k.mp4
ffmpeg -v error -y -i $o/brasa-4k.mp4 -an -vf scale=1920:1080:flags=lanczos,format=yuv420p -c:v libx264 -preset fast -crf 19 -profile:v high -level 4.1 -maxrate 14M -bufsize 20M -g 48 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart $o/brasa-1080.mp4
for f in 4k 1080; do ffprobe -v error -count_packets -show_entries stream=codec_name,profile,codec_tag_string,width,height,nb_read_packets,duration -of csv=p=0 $o/brasa-$f.mp4; done; ls -l $o/*.mp4; echo FILM-KLAR $o
