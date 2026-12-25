"""Fit bounded per-shot display trims to a neutral preview. Uses statistics only."""
import argparse
import csv
from pathlib import Path
import subprocess as sp

import numpy as np

from produce import ROOT, schedule
from measure import load, analyse, aggregate, report
COLUMNS='scene,red,green,blue,contrast,drive'
NEUTRAL=np.array([0.,0.,0.,1.])
LUMA=np.array([.2126,.7152,.0722],dtype='float32')
LOCKED=[(557,568),(2080,2091),(2485,2501),(3741,3754),(4311,4314)]


def adjust(rgb,params):
    """Same curve as engine/color.metal. Values are in display range 0..1."""
    y=(rgb*LUMA).sum(axis=-1,keepdims=True)
    x=np.clip(rgb+(params[3]-1)*(y-.456)*4*rgb*(1-rgb),0,1)
    gain=np.exp2(np.array(params[:3],dtype='float32'))
    return x*gain/(1+x*(gain-1))


def fit(rgb,frame_numbers,target,kind,slug):
    # Coarse deterministic spatial strata retain highlight sparsity while
    # fitting a small number of parameters. No time-varying exposure pumping.
    raw=rgb[:,::2,::2,:].astype(np.float32)/255.
    active=np.ones(len(raw),bool)
    for a,b in LOCKED:
        active&=(frame_numbers<a)|(frame_numbers>=b)
    weight=active.mean()
    locked=raw[~active].reshape(-1,3)
    pts=raw[active].reshape(-1,3)
    neutral=NEUTRAL.astype(np.float32)
    if not len(pts):return neutral
    def score(params):
        x=adjust(pts,params)
        if weight<1:
            x=np.concatenate((x,locked))
        contrast=(x*LUMA).sum(axis=-1).std()
        return np.r_[x.mean(axis=0),contrast]*255
    baseline=score(neutral)
    # Fit exposure and only a portion of the white balance. This maintains
    # the distinct costume hues and avoids tinting skin or neutral snow.
    direction=target[:3]-baseline[:3]
    avg=np.dot(LUMA,direction)
    skin=slug in {'seal','lock','knuckle','visor','summon','wings','breach','retreat','run','grip'}
    colored={'opening','shelf','lances','rise','tunnel','rain','dive','rift','soar','volley','bird','evade','sprint','giant','pressure','beast'}
    chroma=.55 if skin else .89 if slug in colored else .75
    light=.93
    if kind=='anime':
        chroma*=1.03
        light=.915
    desired=baseline.astype(np.float32)
    desired[:3]+=avg*light+(direction-avg)*chroma
    desired[3]+=(target[3]-baseline[3])*(.76 if kind=='render' else .72)
    span=1.16 if kind=='anime' else 1.45
    if skin:span*=.84
    limit=.59 if skin else 1.27 if kind=='anime' else 1.27
    current=neutral.copy()
    for _ in range(4):
        f=score(current)
        derivatives=np.column_stack([(score(current+d)-f)/.045 for d in np.eye(4,dtype='float32')*.045])
        update=np.linalg.lstsq(derivatives,desired-f,rcond=.005)[0]
        current+=np.clip(update,-.71,.71)*.89
        current[3]=np.clip(current[3],.77 if kind=='render' else .83,1.33 if kind=='render' else 1.24)
        c=current[:3]
        if np.ptp(c)>limit:
            mid=np.dot(c,LUMA)
            current[:3]=mid+(c-mid)*limit/np.ptp(c)
        current[:3]=np.clip(c,-span,span)
    return current


def decode(path):
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-an',
        '-vf','fps=60:round=up,select=not(mod(n\\,4)),scale=96:54:flags=area,format=rgb24',
        '-fps_mode','passthrough','-f','rawvideo','pipe:1'])
    return np.frombuffer(raw,dtype='uint8').reshape(-1,54,96,3)


def read(path):
    with path.open(encoding='utf-8') as stream:
        rows=list(csv.reader(stream))
    if ','.join(rows[0])!=COLUMNS:raise ValueError(f'Invalid trim file {path}')
    return {x[0]:[float(y) for y in x[1:]] for x in rows[1:]}


def save(path,trims):
    with path.open('w',encoding='utf-8') as out:
        out.write(COLUMNS+'\n')
        for scene,params in trims.items():
            out.write(scene+','+','.join(f'{v:.6f}' for v in params)+'\n')


def balance(pixels,output,kind,neutral=False):
    cuts=schedule('strait')[:-1]
    stats=load(ROOT/'film/timing.csv')
    ids=np.arange(len(pixels))*4
    if not 4551<=len(pixels)*4<4555:
        raise ValueError('Supply a 75.85 s timing-locked preview')
    camera=read(ROOT/'film/palette.csv')
    graded=np.empty_like(pixels)
    graded[:]=0
    trims={}
    for shot in cuts:
        key=shot['scene']
        inside=np.where((ids>=shot['first'])&(ids<shot['end']))[0]
        src=pixels[inside]
        params=NEUTRAL if neutral else fit(src,ids[inside],stats[key],kind,key)
        drive=camera[key][4] if kind=='render' else 0.
        trims[key]=[*params,drive]
        graded[inside]=np.rint(adjust(src.astype('float32')/255.,params)*255).astype('uint8')
    save(output,trims)
    print('Approximation at proxy size',report(aggregate(analyse(graded)),stats))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('preview',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--kind',choices=['render','anime'],default='render')
    p.add_argument('--neutral',action='store_true')
    a=p.parse_args()
    balance(decode(a.preview),a.output,a.kind,a.neutral)
