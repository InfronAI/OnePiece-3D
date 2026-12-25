set -euo pipefail
cd "$(dirname "$0")"
clang++ -O3 -std=c++17 weave.cpp -o weave
function composite_pass(){
ffmpeg -v error -nostdin -i "$1" -an -vf "$2" -framerate 24 -fps_mode passthrough -pix_fmt rgb24 -f rawvideo - | ./weave "$3" | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 800x448 -framerate 24 -i - -an -c:v ffv1 -level 3 -pix_fmt gbrp "$4.mkv"
}
ffmpeg -nostdin -v error -y -i "$1" -vf "trim=start_frame=193:end_frame=201" -an -pix_fmt rgb24 -fps_mode passthrough -f rawvideo wake.rgb
composite_pass "$1" "trim=start_frame=117:end_frame=156,setpts=N/(24*TB),tpad=stop_mode=clone:stop=8" 117 lock
composite_pass "$1" "trim=start_frame=488:end_frame=494,setpts=(PTS-STARTPTS)*38/6,tpad=stop_mode=clone:stop=12,fps=24:round=near,trim=end_frame=38" 456 slip
