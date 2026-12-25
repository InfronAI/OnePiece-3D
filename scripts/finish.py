"""Conform saved takes on a native timeline and render in a pair of bounded pipes."""
import argparse
from pathlib import Path
import os
import subprocess as sp
import tempfile
import time

from edit import PLATES, timeline, validate, flatten, write_map, export, underpaintings
from produce import ROOT, OUT, CONFIG, BUILD, check, compose, catalog, stills
from cadence import flatten_flow

FF=['ffmpeg','-nostdin','-v','error','-xerror']


def decoder(reel,takes,iw,ih):
    if reel.take=='geometry':
        return ['build/film','film/clash.csv','24',str(iw),str(ih),str(reel.first),str(reel.stop),'1','0']
    graph=(f'trim=start_frame={reel.first}:end_frame={reel.stop},'
           f'scale={iw}:{ih}:flags=lanczos,format=bgra')
    return [*FF,'-threads','4','-i',str(takes/(reel.take+'.mp4')),
            '-an','-vf',graph,'-fps_mode','passthrough','-f','rawvideo','pipe:1']


def encoder(dest,w,h,fps,audio,start,seconds,small,title):
    cmd=[*FF,'-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{w}x{h}',
         '-framerate',str(fps),'-i','pipe:0']
    if audio:
        cmd+=['-ss',f'{start:.9f}','-t',f'{seconds:.9f}','-i',str(audio),
              '-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','256k','-ar','48000']
    if fps==60 and w==1902 and seconds==4551/60:
        cmd+=['-video_track_timescale','16000']
    return [*cmd,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
            '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
            '-c:v','libx264','-g',str(fps),'-profile:v','high','-threads','6',
            '-preset','veryfast' if small else 'fast','-crf','17' if small else '16',
            '-movflags','+faststart','-metadata','title='+title,str(dest)]


def print_film(name='strait',takes=PLATES,*,dest=None,small=False,step=1,neutral=False,
               mute=False,first=0,stop=None,only=None,flow=None):
    os.chdir(ROOT)
    OUT.mkdir(exist_ok=True)
    BUILD.mkdir(exist_ok=True)
    fps,w,h,stem,_,title=CONFIG[name]
    iw,ih=1920,1080
    if small:
        iw,ih=768,432
        w,h=(760,432) if name=='strait' else (iw,ih)
    if step not in range(1,7) or fps%step:
        raise ValueError('Step must be a small positive divisor of the frame rate')
    rows=timeline(name)
    if only:
        segment=[r.number for r in rows if r.scene==only]
        if not segment:raise ValueError(only)
        first,stop=segment[0],segment[-1]+1
    stop=len(rows) if stop is None else stop
    if not 0<=first<stop<=len(rows):raise ValueError('Out of range')
    if flow is None:flow=name=='strait'
    if name!='strait' and flow:raise ValueError('Frame rate conversion is only available on Strait')
    master=not any([small,step!=1,neutral,mute,first,stop!=len(rows),name=='strait' and not flow])
    stem+='_anime'
    if dest is None:
        dest=OUT/(stem+'.mp4') if master else BUILD/(stem+'_view.mp4')
    dest=Path(dest).resolve()
    if not master and dest==OUT/(stem+'.mp4'):
        raise ValueError('Refusing to overwrite a master with a preview')
    dest.parent.mkdir(exist_ok=True,parents=True)
    rows=rows[first:stop:step]
    validate(rows,takes)
    flow=flow and any(r.take!='-' for r in rows)
    binaries=['build/finish']
    if name=='clash':binaries.append('build/film')
    if flow:binaries.append('build/cadence')
    sp.run(['make',*binaries],check=True)
    audio=None if mute else OUT/(name+'.wav')
    if audio and not audio.exists():
        compose(name,len(timeline(name))/fps,audio)
    t=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='conform-',dir=BUILD) as folder:
        decision=Path(folder)/'cue.tsv'
        sample_path=Path(folder)/'cadence.tsv'
        reels,indices=flatten_flow(rows,sample_path) if flow else flatten(rows)
        write_map(name,rows,indices,decision,neutral,flow)
        temp=Path(folder)/'result.mp4'
        compiler=['build/finish',str(iw),str(ih),str(w),str(h),str(decision)]
        plates=underpaintings(rows)
        if plates:compiler+=['--plates',str(len(plates))]
        command=encoder(temp,w,h,fps//step,audio,first/fps,len(rows)*step/fps,
                        small,title+(' · 赛璐璐动画' if name=='strait' else ' · 混合渲染'))
        with sp.Popen(compiler,stdin=sp.PIPE,stdout=sp.PIPE) as painter:
            with sp.Popen(command,stdin=painter.stdout) as encode:
                painter.stdout.close()
                try:
                    # Each decoder inherits the same pipe. Never buffer raw frames
                    # in Python, nor retain an uncompressed movie on disk.
                    def feed(stream):
                        for reel in reels:
                            sp.run(decoder(reel,takes,iw,ih),stdout=stream,check=True)
                    # Clean backgrounds are not part of the retimed stream.
                    for plate in plates:
                        sp.run(decoder(plate,takes,iw,ih),stdout=painter.stdin,check=True)
                    if flow:
                        motion=['build/cadence',str(iw),str(ih),str(sample_path)]
                        with sp.Popen(motion,stdin=sp.PIPE,stdout=painter.stdin) as converter:
                            try:
                                feed(converter.stdin)
                            finally:
                                converter.stdin.close()
                            if converter.wait():raise RuntimeError('Motion conversion failed')
                    else:
                        feed(painter.stdin)
                finally:
                    painter.stdin.close()
                if painter.wait() or encode.wait():
                    raise RuntimeError('Printer or encoder failed')
        check(temp,w,h,fps//step,len(rows),bool(audio))
        temp.replace(dest)
    if master and dest==OUT/(stem+'.mp4'):
        export(rows,OUT/(name+'-edit.csv'),name)
        catalog()
        stills(name,anime=True)
    print(f'{dest.name} in {time.perf_counter()-t:.1f} s')
    return dest


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name',choices=['strait','clash','all'],default='strait',nargs='?')
    parser.add_argument('--takes',type=Path,default=PLATES)
    parser.add_argument('--output',type=Path,dest='dest')
    parser.add_argument('--small',action='store_true')
    parser.add_argument('--step',type=int,default=1)
    parser.add_argument('--neutral',action='store_true',help='Only disable the per-shot grade')
    parser.add_argument('--mute',action='store_true')
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--flow',action='store_true',dest='flow',help='Use VideoToolbox (default for Strait)')
    group.add_argument('--hold',action='store_false',dest='flow',help='Preview without intermediate frames')
    parser.set_defaults(flow=None)
    parser.add_argument('--first',type=int,default=0)
    parser.add_argument('--stop',type=int)
    parser.add_argument('--only',help='Scene key')
    opts=vars(parser.parse_args())
    name=opts.pop('name')
    if name=='all':
        if opts['dest'] or opts['only'] or opts['flow'] is not None:
            parser.error('Select one film for output, shot or cadence overrides')
        for name in CONFIG:print_film(name,**opts)
    else:print_film(name,**opts)
