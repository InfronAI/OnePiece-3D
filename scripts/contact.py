"""View a few chosen frames after compositing without printing intermediate frames."""
import argparse
from pathlib import Path
import os
import subprocess as sp
import tempfile

import edit
from finish import decoder
from inspect_shots import select
from produce import ROOT, CONFIG, BUILD


def show(name, params, out, width, cols, full=False, neutral=False):
    os.chdir(ROOT)
    frames=select(name,params)
    w,h=CONFIG[name][1:3]
    iw,ih=1920,1080
    if not full:
        iw,ih=768,432
        w,h=(760,432) if name=='strait' else (768,432)
    ticks=edit.timeline(name)
    rows=[ticks[f] for f in frames]
    reels,indices=edit.flatten(rows)
    sp.run(['make','build/finish']+(['build/film'] if name=='clash' else []),check=True)
    out=Path(out)
    out.parent.mkdir(parents=True,exist_ok=True)
    cols=min(cols,len(frames))
    with tempfile.TemporaryDirectory(dir=BUILD) as folder:
        cue=Path(folder)/'cue.tsv'
        edit.write_map(name,rows,indices,cue,neutral)
        renderer=['build/finish',str(iw),str(ih),str(w),str(h),str(cue)]
        plates=edit.underpaintings(rows)
        if plates:renderer+=['--plates',str(len(plates))]
        command=['ffmpeg','-nostdin','-v','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{w}x{h}',
                 '-i','pipe:0','-vf',f'scale={width}:-2:flags=lanczos,tile={cols}x{(len(frames)+cols-1)//cols}',
                 '-frames:v','1','-q:v','2','-y',str(out)]
        with sp.Popen(renderer,stdin=sp.PIPE,stdout=sp.PIPE) as painter:
            with sp.Popen(command,stdin=painter.stdout) as encode:
                painter.stdout.close()
                try:
                    for plate in plates:
                        sp.run(decoder(plate,edit.PLATES,iw,ih),stdout=painter.stdin,check=True)
                    for reel in reels:
                        sp.run(decoder(reel,edit.PLATES,iw,ih),stdout=painter.stdin,check=True)
                finally:
                    painter.stdin.close()
                if painter.wait() or encode.wait():raise RuntimeError('Proof failed')
    print(out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('params',nargs='+',help='List of frame numbers, start:end:step ranges, scene keys or all')
    p.add_argument('--name',choices=list(CONFIG),default='strait')
    p.add_argument('--out',type=Path,default=BUILD/'anime.jpg')
    p.add_argument('--cols',type=int,default=4)
    p.add_argument('--width',type=int,default=320)
    p.add_argument('--full',action='store_true')
    p.add_argument('--neutral',action='store_true')
    show(**vars(p.parse_args()))
