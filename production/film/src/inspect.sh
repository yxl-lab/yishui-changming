#!/bin/bash
set -euo pipefail
source env.sh
seqs="${1:-52,168,228,360,460,556,602,699,756,803,852,1004,1142,1273,1398,1556,1612,1733,1861,1965,2039,2127,2297,2460,2620,2745}"
dir="${2:-qa/proof}"
mkdir -p "$dir"
SHADOW=2048 MSAA=2 work/scope 960 0 0 0 "$seqs" | "$FF" -hide_banner -loglevel error -f rawvideo -pixel_format bgra -s 960x540 -framerate 24 -i - -y -threads 2 -q:v 2 "$dir/%03d.jpg"
