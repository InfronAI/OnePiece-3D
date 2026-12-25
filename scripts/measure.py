"""Coarse motion and staging diagnostics. These statistics cannot establish identity."""
from pathlib import Path
import argparse
import csv
import json
import subprocess as sp
import numpy as np

from produce import ROOT, OUT, schedule, inspect

FIELDS = 'frame r g b contrast highlights shadows delta dx dy hot hx hy cool cx cy detail'.split()


def analyse(rgb, stride=4):
    """96 x 54 display RGB. Coordinates are screen fractions, origin at top left."""
    n, h, w, _ = rgb.shape
    x = (np.arange(w, dtype=np.float32) + .5)/w
    y = (np.arange(h, dtype=np.float32) + .5)/h
    rows = np.zeros((n,len(FIELDS)), dtype=np.float64)
    rows[:,0]=np.arange(n)*stride
    for i in range(0,n,48):
        s=slice(i,min(i+48,n))
        a=rgb[s].astype(np.float32)
        r,g,b=a.transpose((3,0,1,2))
        l=.2126*r+.7152*g+.0722*b
        prev=np.maximum(0,np.arange(s.start,s.stop)-1)
        diff=np.abs(a-rgb[prev]).mean(axis=-1)
        def avg(value):
            return value.mean(axis=(1,2))
        def moments(v):
            total=v.sum(axis=(1,2))
            den=np.where(total==0,1.,total)
            return (avg(v), (v*x).sum(axis=(1,2))/den, (v*y[None,:,None]).sum(axis=(1,2))/den)
        rows[s,1:]=np.column_stack([
            avg(r),avg(g),avg(b),l.std(axis=(1,2)),avg(l>212),avg(l<44),
            *moments(diff),
            *moments(np.maximum(0,r-(b+g)*.5-38)/217),
            *moments(np.maximum(0,b*.52+g*.48-r-41)/214),
            avg(np.abs(np.diff(l,axis=2)))*(w-1)/w])
    return rows


def sample(file):
    video=next(t for t in inspect(file) if t['codec_type']=='video')
    # Some 60 Hz MP4s use 267, 266, 267 ticks on a 16 kHz timebase.
    # An fps filter with round=up would count a tick twice near some cuts.
    convert="" if video['r_frame_rate']=='60/1' else "fps=60:round=near,"
    raw=sp.check_output(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(file),
                         "-an","-vf",convert+"select=not(mod(n\\,4)),scale=96:54:flags=area,format=rgb24",
                         "-fps_mode","passthrough","-f","rawvideo","pipe:1"])
    return analyse(np.frombuffer(raw,dtype='uint8').reshape(-1,54,96,3))


def aggregate(data):
    result={}
    for s in schedule('strait'):
        if s['scene']=='black':continue
        win=data[(data[:,0]>=s['first'])&(data[:,0]<s['end'])]
        if not len(win):raise ValueError(f"No samples for {s['scene']}")
        row=win.mean(axis=0)
        row[7]=win[1:,7].mean()
        for ci in [7,10,13]:
            sub=win[1:] if ci==7 else win
            w=sub[:,ci]
            row[ci+1:ci+3]=np.average(sub[:,ci+1:ci+3],axis=0,weights=w) if w.sum()>0.001 else .5
        result[s['scene']]=row[1:]
    return result


def save(path,data):
    with path.open('w',encoding='utf-8',newline='') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(['scene',*FIELDS[1:]])
        for scene,v in data.items():
            writer.writerow([scene,*(round(float(x),4) for x in v)])


def load(path):
    with path.open(encoding='utf-8') as stream:
        rows=list(csv.reader(stream))
    if rows[0]!=['scene',*FIELDS[1:]]:
        raise ValueError(f"Unexpected header in {path}")
    return {row[0]:np.array(row[1:],dtype='float64') for row in rows[1:]}


def report(variant, ref):
    names=list(ref)
    ids={s["scene"]:s for s in schedule('strait')}
    def stat(a,b):
        d=np.abs(a-b)
        return [d[:3].mean(),d[3],(d[4]+d[5])*50,d[6],
                np.abs(d[7:9]).mean()*100,d[9]*100,d[12]*100,
                np.linalg.norm(d[10:12])*100 if min(a[9],b[9])>.02 else np.nan,
                np.linalg.norm(d[13:15])*100 if min(a[12],b[12])>.02 else np.nan,d[15]]
    stats=np.array([stat(ref[n],variant[n]) for n in names])
    w=np.array([ids[n]['end']-ids[n]['first'] for n in names])
    def mean(a):
        valid=np.isfinite(a)
        return round(float(np.average(a[valid],weights=w[valid])),3) if valid.any() else None
    metrics='rgb contrast tails_pp motion motion_center_pp heat_area_pp cold_area_pp heat_center_pp cold_center_pp detail'.split()
    return {name:mean(stats[:,i]) for i,name in enumerate(metrics)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("video",type=Path,nargs="?",default=OUT/"Strait.mp4")
    p.add_argument("--save",type=Path,default=OUT/"staging.csv")
    args=p.parse_args()
    stats=aggregate(sample(args.video))
    save(args.save,stats)
    reference=ROOT/'film'/'timing.csv'
    if reference.exists():
        print(json.dumps(report(stats,load(reference)),indent=2))
