#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
# Compare the original first 120 frames, including the actual cuts of each treatment, without retiming.
prefix="$1"
swift credits.swift "$prefix.header.png" "$4" "$5"
ffmpeg -nostdin -v error -y -i "$2" -i "$3" -loop 1 -framerate 24 -i "$prefix.header.png" \
 -filter_complex '[0:v]setpts=PTS-STARTPTS,fps=24,trim=end_frame=120,scale=960:540:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=960:540:-1:-1,setsar=1,format=yuv420p[a];[1:v]setpts=PTS-STARTPTS,fps=24,trim=end_frame=120,scale=960:540:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=960:540:-1:-1,setsar=1,format=yuv420p[b];[a][b]hstack=shortest=1[row];[2:v]setsar=1,format=yuv420p[title];[title][row]vstack=shortest=1[out]' \
 -map '[out]' -map_metadata -1 -map_chapters -1 -an -frames:v 120 -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p -movflags faststart "$prefix.mp4"
ffmpeg -nostdin -v error -y -ss 3.25 -i "$prefix.mp4" -frames:v 1 -q:v 2 "$prefix.jpg"
ffprobe -v error -show_entries stream=width,height,nb_frames,duration,avg_frame_rate -of csv "$prefix.mp4"
