#!/bin/bash
# The first pass is a clean UHD print including opening and closing titles.
set -euo pipefail
source env.sh
mkdir -p work qa deliverables
total=${1:-2880}
target=${2:-work/film.mp4}
w=3840
h=2160
export SHADOW=${SHADOW:-4096} MSAA=${MSAA:-4}
from=${FIRST:-0}
to=$((from+total))
if ((from<0 || total<=0 || to>2880)); then
    echo 'Expected a positive frame count within the 2880-frame timeline.' >&2
    exit 2
fi
work/scope "$w" "$from" "$to" 1 | "$FF" -hide_banner -nostdin -y -v warning -f rawvideo -pix_fmt bgra -s ${w}x${h} -framerate 24 -i - \
 -framerate 24 -i type/title.png -framerate 24 -i type/end.png -filter_complex_threads 3 -filter_complex "
 [0]scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p[base];
 [1]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p,loop=loop=179:size=1:start=0,setpts=N,fade=t=in:st=0.82:d=1.43:alpha=1,fade=t=out:st=5.75:d=1.4:alpha=1,setpts=PTS-$from[title];
 [2]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p,loop=loop=107:size=1:start=0,setpts=N,fade=t=in:st=0.40:d=0.95:alpha=1,fade=t=out:st=3.5:d=0.87:alpha=1,setpts=PTS+2772-$from[end];
 [base][title]overlay=repeatlast=0:eof_action=pass[a];
 [a][end]overlay=repeatlast=0:eof_action=pass,format=nv12[out]" -map '[out]' -an -r 24 -frames:v "$total" \
 -c:v h264_videotoolbox -b:v 76M -profile:v high -pix_fmt nv12 -g 48 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 24000 "$target"
