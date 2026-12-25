"""Fit each native impact exposure offline, against the luma targets in the shot sheet."""
import argparse
import csv
import os
from pathlib import Path
import subprocess as sp
import tempfile

import numpy as np

import edit
import finish
from produce import BUILD, ROOT

SHEET=ROOT/'film'/'impacts.csv'


def save(table, path):
    with path.open('w',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(table)


def measure(cmd, source, env, count, w, h, stride):
    values=[]
    with sp.Popen(cmd,stdin=source,stdout=sp.PIPE,env=env) as p:
        for _ in range(count):
            data=p.stdout.read(w*h*4)
            if len(data)!=w*h*4:
                raise RuntimeError(f'Incomplete render ({p.wait()})')
            bgra=np.frombuffer(data,np.uint8).reshape(h,w,4)
            means=bgra[::stride,::stride,:3].mean(axis=(0,1))
            values.append(means @ [.0722,.7152,.2126])
        if p.stdout.read() or p.wait():
            raise RuntimeError('Unexpected frame count or render failure')
    return np.array(values)


def fit(table, key, work, quick=False):
    frames=[int(r['frame']) for r in table]
    # Measured through the limited-range BT.709 MP4 and RGB decoder. Compensate
    # the display conversion's approximately 1.7-code mean downward offset.
    target=np.array([float(r['target_luma']) for r in table])+1.70
    iw,w,h=(768,760,432) if quick else (1920,1902,1080)
    env=dict(os.environ)
    temp=work/'impacts.csv'
    cues=work/'cue.tsv'
    rows=[r for r in edit.timeline('strait') if r.number in frames]
    if frames!=[r.number for r in rows]:
        raise ValueError('Missing, unsorted or duplicate flash exposures')
    reels,indices=edit.flatten(rows)
    if key=='render':
        command=['build/film','film/strait.csv','60',str(w),str(h),'0','4551','1','0',
                 ','.join(map(str,frames))]
        env['STRAIT_EXPOSURE']=str(temp)
        limits=(.003,1.046)
    else:
        command=['build/finish',str(iw),str(h),str(w),str(h),str(cues)]
        limits=(-.60,1.60)
    lo,hi=[np.full(len(rows),v) for v in limits]
    value=np.array([float(r[key]) for r in table])
    error=np.full(len(rows),np.inf)
    best=value.copy()
    with tempfile.TemporaryFile(dir=work) as cels:
        if key=='anime':
            for reel in reels:
                sp.run(finish.decoder(reel,edit.PLATES,iw,h),stdout=cels,check=True)
        for step in range(13):
            for r,v in zip(table,value):
                r[key]=f'{v:.6f}'
            if key=='render':
                save(table,temp)
            else:
                edit.HITS={int(r['frame']):tuple(float(r[k]) for k in ('polarity','anime','tint','weight'))
                           for r in table}
                edit.write_map('strait',rows,indices,cues)
            cels.seek(0)
            result=measure(command,cels,env,len(rows),w,h,2 if quick else 4)
            diff=np.abs(result-target)
            best=np.where(diff<error,value,best)
            error=np.minimum(error,diff)
            print(f'{key} {step:2d}    mean |Y| error {error.mean():.2f}, max {error.max():.2f}',flush=True)
            if step:
                hi=np.where(result>=target,value,hi)
                lo=np.where(result<target,value,lo)
            value=(lo+hi)*.5
    for r,v,e in zip(table,best,error):
        r[key]=f'{v:.6f}'
        if e>2:
            print(f"Check frame {r['frame']}    error {e:.2f}")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--write',action='store_true',help='Update film/impacts.csv. Default is a separate proposal.')
    opts=parser.parse_args()
    os.chdir(ROOT)
    sp.run(['make','build/film','build/finish'],check=True)
    with SHEET.open(encoding='utf-8') as f:
        table=list(csv.DictReader(f))
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        for key in ('render','anime'):
            fit(table,key,Path(tmp),opts.quick)
    proposed=BUILD/'impacts.csv'
    save(table,proposed)
    if opts.write:
        proposed.replace(SHEET)
    print('Saved',SHEET if opts.write else proposed)


if __name__=='__main__':
    main()
