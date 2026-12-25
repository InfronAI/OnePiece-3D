#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
# EDL at 24 fps. Out positions are exclusive. Reuse only the first 5 s from the old sound design.
root=../../../../../build/infron/clips
ffmpeg -v error -nostdin -y -i k40-A.mp4 -i "$root/ph-ab16p1-k40-b.mp4" -i "$root/ph-ab16p1-k40-a4.mp4" -i ../../short10_v01/preview.mp4 \
 -filter_complex '[0:v]trim=start_frame=0:end_frame=34,setpts=PTS-STARTPTS,setsar=1,format=yuv420p[a];[1:v]trim=start_frame=36:end_frame=98,setpts=PTS-STARTPTS,scale=1280:720:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1280:720:-1:-1,setsar=1,format=yuv420p[b];[2:v]trim=start_frame=25:end_frame=49,setpts=PTS-STARTPTS,scale=1280:720:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1280:720:-1:-1,setsar=1,format=yuv420p[c];[a][b][c]concat=n=3:v=1:a=0,settb=1/24,setpts=N[edit];[3:a:0]atrim=start=0:end=5,asetpts=PTS-STARTPTS,afade=t=out:st=4.92:d=0.08[audio]' \
 -map '[edit]' -map '[audio]' -map_metadata -1 -map_chapters -1 -r 24 -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -t 5 -movflags faststart mix.mp4
ffprobe -v error -show_entries stream=duration,nb_frames,width,height,avg_frame_rate -of csv mix.mp4
