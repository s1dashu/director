#!/bin/sh
# clip.sh <recording.mp4> <project> <name> [from frame] [to frame] — a 60 fps BT.709 recording as the numbered JPEGs a film draws. The colour matrix is converted: without it the film comes out greenish.
set -e; from=${4:-0}; o="$2/clips/$3"; mkdir -p "$o"; [ -n "$5" ] && n="-frames:v $(( $5 - from + 1 ))" || n=""
ss=$(awk "BEGIN{s=($from-0.4)/60; print (s<0?0:s)}")
ffmpeg -v error -y -ss "$ss" -i "$1" $n -start_number "$from" -vf scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc:flags=accurate_rnd+full_chroma_int+bicubic -pix_fmt yuvj420p -q:v 2 "$o/%05d.jpg"
echo "$3: $(ls "$o" | wc -l | tr -d ' ') frames"; [ -f "$o.json" ] || echo "write $o.json: {\"win\":[width,height],\"track\":[[x,y,pressed], …]}"
