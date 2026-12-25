set -eu
cd "$(dirname "$0")"
clang++ -std=c++17 -O3 tide.cpp -o tide
function passvideo(){
 ffmpeg -nostdin -v error -i "$1" -vf "trim=start_frame=$2:end_frame=$3,setpts=N/(24*TB)" -an -pix_fmt rgb24 -fps_mode passthrough -f rawvideo - | ./tide "$4" | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 800x448 -framerate 24 -i - -an -c:v ffv1 -level 3 -pix_fmt gbrp "$5.mkv"
}
passvideo "$1" 469 484 1 impact
passvideo "$2" 200 225 2 wave
