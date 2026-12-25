"""Conform locally supplied original renders to the 16 guide intervals."""
import argparse
from pathlib import Path
import os
import subprocess as sp
from tempfile import TemporaryDirectory

from guides import groups
from produce import OUT, check, inspect


def plan(directory,base="anime"):
    """Coalesce adjacent intervals that still come from the original master."""
    if base not in ("anime","render"):raise ValueError("Unknown base")
    master=OUT/("Strait_anime.mp4" if base=="anime" else "Strait.mp4")
    prev=0
    for slug,shots in groups():
        path=directory/(slug+".mp4")
        if not path.is_file():
            continue
        a,b=shots[0]["first"],shots[-1]["end"]
        if a>prev:
            yield master,prev,a,False
        yield path,a,b,True
        prev=b
    yield master,prev,4551,False


def decode(path,a,b,replace,w,h):
    seconds=(b-a)/60
    cmd=["ffmpeg","-v","error","-xerror","-nostdin","-threads","3"]
    if replace:
        v=next(v for v in inspect(path) if v["codec_type"]=="video")
        duration=float(v["duration"])
        if duration<=0:
            raise ValueError(f"Invalid clip duration for {path}")
        scale=seconds/duration
    else:
        # Allow for the alternating 267/266 tick durations on the 16 kHz clock.
        cmd+=["-ss",f"{max(0,a-.15)/60:.9f}"]
        scale=1.
    filters=(f"settb=AVTB,setpts=(PTS-STARTPTS)*{scale:.12f},fps=60,"
             f"scale={w}:{h}:force_original_aspect_ratio=increase:out_color_matrix=bt709,"
             f"crop={w}:{h},setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=1")
    cmd+=["-i",str(path),"-map","0:v:0","-an","-vf",filters,
          "-frames:v",str(b-a),"-f","rawvideo","pipe:1"]
    return cmd


def transfer(source, sink, frame_count, w, h):
    """Copy a YUV420P run, rejecting both missing frames and partial frames."""
    expected=frame_count*w*h*3//2
    copied=0
    while data:=source.read(262144):
        copied+=len(data)
        if copied>expected:
            raise RuntimeError(f"Clip exceeds its {frame_count}-frame interval")
        sink.write(data)
    if copied!=expected:
        raise RuntimeError(f"Expected {expected} bytes, decoded {copied}")


def render(directory,out,small=False,base="anime"):
    parts=list(plan(directory,base))
    if not any(item[-1] for item in parts):
        raise ValueError("No named replacements found. See out/guides/segments.csv")
    if out.exists() or out.suffix.lower()!=".mp4":
        raise ValueError("Choose an unused .mp4 output filename")
    out.parent.mkdir(exist_ok=True,parents=True)
    w,h=(476,270) if small else (1902,1080)
    with TemporaryDirectory(dir=out.parent,prefix=".conform-") as folder:
        tmp=Path(folder)/"edit.mp4"
        assemble(parts,w,h,tmp)
        # The temporary file lives on the destination volume. Link atomically,
        # without replacing a movie that appeared while the edit was encoding.
        os.link(tmp,out)


def assemble(parts,w,h,tmp):
    # Raw YUV carries no matrix tags. Without explicit input tags FFmpeg may
    # interpret the pipe as 601 and convert already-graded 709 a second time.
    cmd=["ffmpeg","-n","-v","error","-nostdin","-f","rawvideo","-pix_fmt","yuv420p",
         "-s",f"{w}x{h}","-framerate","60","-colorspace","bt709","-color_trc","bt709",
         "-color_primaries","bt709","-color_range","tv","-i","pipe:0","-i",str(OUT/"strait.wav"),
         "-map","0:v:0","-map","1:a:0","-c:v","libx264","-threads","5",
         "-preset","veryfast","-crf","18","-g","60","-c:a","aac","-b:a","224k",
         "-colorspace","bt709","-color_trc","bt709","-color_primaries","bt709",
         "-video_track_timescale","16000","-movflags","+faststart",str(tmp)]
    with sp.Popen(cmd,stdin=sp.PIPE) as encoder:
        for path,a,b,replace in parts:
            print(f"{a:04d}–{b-1:04d} {path.name}",flush=True)
            with sp.Popen(decode(path,a,b,replace,w,h),stdout=sp.PIPE) as source:
                transfer(source.stdout,encoder.stdin,b-a,w,h)
                if source.wait():
                    raise RuntimeError(f"Decode failed for {path}")
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Encode failed")
    check(tmp,w,h,60,4551,True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    p.add_argument("--out",type=Path,default=OUT/"Strait_edit.mp4")
    p.add_argument("--small",action="store_true",help="476 × 270 test edit")
    p.add_argument("--base",choices=["anime","render"],default="anime")
    args=p.parse_args()
    render(args.directory,args.out,args.small,args.base)
