"""Render selected frames in a single device session. Supports a matched A/B board."""
import argparse
from pathlib import Path
import os
import subprocess as sp
import math
import tempfile
from produce import ROOT, BUILD, CONFIG, schedule

def select(name, params):
    shots=schedule(name)
    result=[]
    for item in params:
        if item=='all':
            result.extend((s['first']+s['end']-1)//2 for s in shots)
        elif item.isdigit():
            result.append(int(item))
        elif ':' in item:
            args=item.split(':')
            result.extend(range(*(int(v) for v in args)))
        else:
            cut=next(s for s in shots if s["scene"]==item)
            result.append((cut["first"]+cut["end"]-1)//2)
    if not result or min(result)<0 or max(result)>=shots[-1]['end']:
        raise ValueError("No frames or frame out of bounds")
    return result


def board(name, frames, cols, width, dest, motion=False, compare=None):
    fps,w,h,*_=CONFIG[name]
    height=round(h/w*width/2)*2
    tw=max(width,704)
    th=round(tw*h/w/2)*2
    def engine(choices):
        cmd=[str(BUILD/'film'),f'film/{name}.csv',str(fps),str(tw),str(th),"0",str(schedule(name)[-1]['end']),"1",
             str(int(motion)),",".join(map(str,choices))]
        return cmd
    rows=math.ceil(len(frames)/cols)
    dest.parent.mkdir(parents=True,exist_ok=True)
    ff=["ffmpeg","-y","-nostdin","-v","error"]
    inp=["-f","rawvideo","-s",f"{tw}x{th}","-pix_fmt","bgra","-i","pipe:0"]
    scale=f"scale={width}:{height}:flags=lanczos"
    opts=["-q:v","2","-frames:v","1",str(dest)]
    if not compare:
        output=ff+inp+["-vf",f"{scale},tile={cols}x{rows}"]+opts
    else:
        if frames!=sorted(set(frames)):
            raise ValueError("A/B requires unique frames in ascending order")
        expr="+".join(f"eq(n\\,{f})" for f in frames)
        graph=(f"[1:v]select={expr},{scale},setsar=1,format=rgb24,setpts=N/(25*TB)[before];"
               f"[0:v]{scale},setsar=1,format=rgb24,setpts=N/(25*TB)[after];"
               f"[before][after]hstack=inputs=2:shortest=1,tile={cols}x{rows}")
        output=ff+inp+['-i',str(compare),'-filter_complex',graph]+opts
    with sp.Popen(engine(frames),stdout=sp.PIPE) as proc:
        sp.run(output,stdin=proc.stdout,check=True)
        if proc.wait()!=0:raise RuntimeError('Rendering failed')

if __name__=="__main__":
    os.chdir(ROOT)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('frames',nargs='+',help="integers, scene labels or start:stop:step")
    ap.add_argument('--film',choices=CONFIG,default='strait')
    ap.add_argument('--out',type=Path,default=BUILD/'shots.jpg')
    ap.add_argument('--width',type=int,default=540)
    ap.add_argument('--cols',type=int,default=2)
    ap.add_argument('--compare',type=Path)
    ap.add_argument('--motion',action='store_true')
    ap.add_argument('--beats',action='store_true',help='Positions supplied at 30 Hz for the 60 fps film')
    args=ap.parse_args()
    if args.cols<1 or args.width<=0:ap.error("Invalid sheet size")
    sp.run(["make","build/film"],check=True)
    frames=select(args.film,args.frames)
    if args.beats and args.film=='strait':
        if not all(v.isdigit() or ':' in v for v in args.frames):ap.error('--beats expects indices or ranges')
        frames=[2*f for f in frames]
    print(args.out,frames)
    board(args.film,frames,args.cols,args.width,args.out,args.motion,args.compare)
