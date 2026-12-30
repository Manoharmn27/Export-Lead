#!/bin/bash
# Encode the v2 cartoon walkthrough and lay the voice track under it.
#   bash assemble_v2.sh
# Needs: frames_cartoon2/f0000.png … f2219.png and voice_v2/v1.wav … v8.wav
set -e
cd "$(dirname "$0")"
OUT=../INVICTUS_CARTOON_WALKTHROUGH_v2.mp4

ffmpeg -y -framerate 30 -i frames_cartoon2/f%04d.png \
  -i voice_v2/v1.wav -i voice_v2/v2.wav -i voice_v2/v3.wav -i voice_v2/v4.wav \
  -i voice_v2/v5.wav -i voice_v2/v6.wav -i voice_v2/v7.wav -i voice_v2/v8.wav \
  -filter_complex "\
[0:v]scale=1920:1080:flags=lanczos,fade=t=in:st=0:d=0.5,fade=t=out:st=73:d=1,format=yuv420p[v];\
[1:a]aresample=48000,adelay=1000:all=1[a1];\
[2:a]aresample=48000,adelay=8000:all=1[a2];\
[3:a]aresample=48000,adelay=15800:all=1[a3];\
[4:a]aresample=48000,adelay=29000:all=1[a4];\
[5:a]aresample=48000,adelay=39200:all=1[a5];\
[6:a]aresample=48000,adelay=47800:all=1[a6];\
[7:a]aresample=48000,adelay=55800:all=1[a7];\
[8:a]aresample=48000,adelay=66200:all=1[a8];\
[a1][a2][a3][a4][a5][a6][a7][a8]amix=inputs=8:duration=longest:normalize=0,\
alimiter=limit=0.95,apad[a]" \
  -map "[v]" -map "[a]" -t 74 \
  -c:v libx264 -preset slow -crf 19 -r 30 -pix_fmt yuv420p \
  -c:a aac -b:a 160k -ar 48000 -ac 2 \
  -movflags +faststart "$OUT"

echo "wrote $OUT"
