#!/bin/bash
set -euo pipefail
source env.sh
mkdir -p deliverables qa work
v=work/film.mp4
if [ "${1:-}" = "proof" ]; then v=qa/intro.mp4; fi
ff=("$FF" -nostdin -hide_banner -y -v warning)
# Stereo tracks remain switchable in both prints, with VO as the default.
au=(-i voice/MIX.wav -i sound/ME.wav)
tracks=(-map 0:v:0 -map 1:a:0 -map 2:a:0)
props=(-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -video_track_timescale 24000
 -metadata title='一水长明 · 圆明园' -metadata comment='园林历史意象短片　｜　Blender 三维动画　｜　AI 合成普通话旁白'
 -c:a aac -b:a 320k -ar 48000 -filter:a:1 volume=3dB
 -metadata:s:a:0 language=zho -metadata:s:a:0 handler_name='普通话旁白与配乐'
 -metadata:s:a:1 language=zxx -metadata:s:a:1 handler_name='配乐与环境声'
 -disposition:a:0 default -disposition:a:1 0 -movflags +faststart -t 120)
if [ "${1:-}" = "proof" ]; then
  "${ff[@]}" -hwaccel videotoolbox -i "$v" -vf 'format=yuv420p,ass=type/zh.ass,format=nv12' -c:v h264_videotoolbox -b:v 64M -profile:v high -pix_fmt nv12 -g 48 -filter_threads 3 -frames:v 24 qa/encoder.mp4
  exit
fi
if [[ "${1:-both}" != "open" ]];then
  "${ff[@]}" -hwaccel videotoolbox -i "$v" "${au[@]}" "${tracks[@]}" -vf "format=yuv420p,ass=type/zh.ass,format=nv12" -filter_threads 3 \
  -c:v h264_videotoolbox -b:v 64M -profile:v high -pix_fmt nv12 -g 48 -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 "${props[@]}" -stats_period 4 -progress qa/package.progress work/main.mp4
  mv work/main.mp4 'deliverables/一水长明.mp4'
fi
if [[ "${1:-both}" != "burn" ]];then
  "${ff[@]}" -i "$v" "${au[@]}" -i voice/zh.srt "${tracks[@]}" -map 3:s:0 -c:s mov_text -metadata:s:s:0 language=zho -metadata:s:s:0 handler_name=简体中文 -disposition:s:0 0 \
   -c:v copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 "${props[@]}" work/open.mp4
  mv work/open.mp4 'deliverables/一水长明·可选字幕.mp4'
fi
"$PY" src/check.py --disable-subtitles
