#!/bin/bash
set -euo pipefail
source env.sh
mkdir -p qa work deliverables
movie=deliverables/一水长明.mp4
"$FF" -nostdin -y -v error -xerror -hwaccel videotoolbox -ss 95.8 -i "$movie" -i type/title.png -filter_complex_threads 2 -filter_complex "[0:v]scale=1920:1080:flags=lanczos[still];[1:v]scale=1350:760,format=yuva420p[logo];[still][logo]overlay=x=-300:y=-160[v]" -map '[v]' -frames:v 1 -q:v 2 deliverables/封面.jpg
"$FF" -nostdin -y -v error -xerror -hwaccel videotoolbox -i "$movie" -map 0:v:0 -map 0:a:0 -filter_threads 3 \
  -vf 'scale=1920:1080:flags=lanczos,format=nv12' -c:v h264_videotoolbox -profile:v high -b:v 5850k -g 48 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -video_track_timescale 24000 \
  -c:a aac -b:a 192k -ar 48000 -metadata:s:a:0 language=zho -metadata:s:a:0 handler_name='普通话旁白与配乐' -movflags +faststart -progress qa/mobile.progress work/mobile.mp4
mv work/mobile.mp4 'deliverables/一水长明·1080p.mp4'
