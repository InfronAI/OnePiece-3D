set -euo pipefail
cd "$(dirname "$0")"
clang++ -O3 -std=c++17 strand.cpp -o strand
ffmpeg -v error -nostdin -i "$1" -vf 'trim=start_frame=140:end_frame=156,setpts=PTS-STARTPTS' -an -f rawvideo -pix_fmt rgb24 - | ./strand | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 800x448 -framerate 24 -i - -an -c:v ffv1 -level 3 -pix_fmt gbrp -colorspace bt709 eye.mkv
