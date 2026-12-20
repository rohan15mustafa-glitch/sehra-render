#!/bin/bash
# USER KA HUKM (2026-12-20), kabhi mat badlo: poora intro -> disclaimer -> jhalak + kahani -> wahi poora intro. Intro kabhi nahi katta.
# bash wrap.sh <list.txt> <kahani ki aawaz>  => list.txt badalta hai, full.flac banata hai. Jhalak kahani ke apne shuru mein hai (shots ka pehla hissa).
set -e
L="$1"; A="$2"; Z="$(cd "$(dirname "$0")" && pwd)"
X="-an -c:v libx264 -threads 1 -preset fast -crf 22 -pix_fmt yuv420p -r 24"
frames() { ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$1" | tr -d '\r,'; }
sec() { awk "BEGIN{printf \"%.6f\", $1/24}"; }
for k in disclaimer intro; do ffmpeg -nostdin -v error -y -i "$Z/$k.mp4" $X w_$k.mp4; done
S=0
while read -r line; do f="${line#file \'}"; f="${f%\'}"; S=$((S + $(frames "$f"))); done < "$L"
D=$(sec $(frames w_disclaimer.mp4)); O=$(sec $(frames w_intro.mp4)); T=$(sec $S)
N="aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,apad"
ffmpeg -nostdin -v error -y -i "$Z/intro.mp4" -i "$Z/disclaimer.mp4" -i "$A" -filter_complex "[0:a]$N,atrim=0:$O,asplit=2[a][d];[1:a]$N,atrim=0:$D[b];[2:a]$N,atrim=0:$T[c];[a][b][c][d]concat=n=4:v=0:a=1" full.flac
(echo "file 'w_intro.mp4'"; echo "file 'w_disclaimer.mp4'"; cat "$L"; echo "file 'w_intro.mp4'") > "$L.new"; mv "$L.new" "$L"
echo "wrap: poora intro $O + disclaimer $D + jhalak aur kahani $T + poora intro $O"
