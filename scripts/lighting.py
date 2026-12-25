"""Fit sparse light cues from aggregate colour readings, never reference images.

The camera, blocking, characters and effects are fixed. A separately rendered
flat-light pass is the input. Use STRAIT_FLAT_LIGHT=1 when making that pass.
"""
import argparse
from pathlib import Path
import csv
import subprocess as sp
import numpy as np

from produce import ROOT, BUILD, schedule
from measure import analyse

LUMA=np.array([.2126,.7152,.0722])
DEFAULT=ROOT/'reference'/'BV1MBmdzrEgv.mp4'
FACES={'seal','dive','lock','meet','knuckle','visor','summon','wings','breach','retreat','run','grip','evade','sink'}
ENVIRONMENT={'rain','meteor','fall','splash','under','shelf','bastion','wake','tunnel','melt','rift','canyon'}
RAPID={'kick','maw','dive','howl','volley','knuckle','breach','fall','under','melt','lock','spray','blast','canyon','seal','volley','ram','charge'}
# Key placement for rays, exposure pulses and the chase.
KEYS={'maw':[2048,2062,2073,2079],'blast':[2458,2460,2484],
      'canyon':[4214,4246,4268,4283,4292,4303,4310],
      'tunnel':[2652,2678,2688,2698],'under':[1204,1219,1225,1237],
      'seal':[39,51,62,85],'opening':[2,12,19],'launch':[637,652,685],
      'kick':[568,579,590,596,603,621],'knuckle':[2291,2316,2334,2338,2342],'howl':[3419,3425],
      'breach':[1419,1425,1432],'dive':[312,318,326],'spray':[3609,3615,3622]}


def pixels(path):
    data=sp.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-threads','4','-i',str(path),
                          '-an','-vf','scale=96:54:flags=area,format=rgb24','-fps_mode','passthrough',
                          '-f','rawvideo','pipe:1'])
    rgb=np.frombuffer(data,dtype='uint8').reshape(-1,54,96,3)
    if len(rgb)!=4551:raise ValueError(f'Expected 4551 frames in {path}')
    return rgb


def curve(pts,exposure,sat):
    k=np.exp2(exposure)
    x=pts*k/(1.+pts*(k-1.))
    y=(x@LUMA)[...,None]
    dist=np.max(np.abs(x-y),axis=-1,keepdims=True)
    h=np.clip((dist-.32)/.3,0,1)
    mask=1.-.65*h*h*(3.-2.*h)
    return np.clip(x+(x-y)*mask*(sat-1),0,1)


def frame_fit(pts,reference,original,slug,kind):
    # Match light timing more closely on ice, water and rock than on skin.
    skin=slug in FACES
    natural=slug in ENVIRONMENT
    light=.74 if skin else .913 if natural else .825
    temperature=.39 if skin else .66 if natural else .54
    span=.70 if skin else 1.08 if natural else .94
    if slug in {'opening','chase','volley','wings','spray','shatter','bird'}:temperature=.77
    if slug in {'giant','pressure','fall','blast'}:temperature=.41
    if kind=='render':
        light=min(.905,light+.018)
        temperature*=.97
    err=reference[:3]-original[:3]
    y=err@LUMA
    # Keep the artwork's key colours rather than whitening bright magic.
    goals=(original[:3]+np.clip(y*light,-44.,44.)+np.clip((err-y)*temperature,-21.,21.))/255.
    warm=original[9]+original[12]
    gap=(reference[9]+reference[12])-warm
    sat=np.clip(1.+.77*gap/(.142+warm),.844,1.178 if skin else 1.36)
    if slug=='giant':sat=min(1.11,sat)
    if slug=='shadow':sat=min(1.17,sat)
    x=np.zeros(3)
    for _ in range(3):
        mid=curve(pts,x,sat)
        slope=np.mean(mid*(1.-mid),axis=0)*np.log(2.)
        x+=np.clip((goals-mid.mean(axis=0))/np.maximum(slope,.047),-.62,.62)*.89
        x=np.clip(x,-span,span)
        width=.24 if skin else .54 if natural else .396
        av=x@LUMA
        x=av+np.clip(x-av,-width,width)
    return np.r_[x,sat]


def fit(src,reference,kind):
    observed=analyse(src,stride=1)
    with (ROOT/'film'/'impacts.csv').open() as file:
        locked={int(row['frame']) for row in csv.DictReader(file)}
    locked.update(range(4311,4314))
    result=[]
    identity=np.array([0.,0.,0.,1.])
    for shot in schedule('strait')[:-1]:
        a,b=shot['first'],shot['end']
        slug=shot['scene']
        inside=np.asarray([i for i in range(a,b) if i not in locked])
        step=8 if slug in RAPID else 12
        grid=sorted({a,b-1,*KEYS.get(slug,[]),*range(a+step,b-4,step)})
        if not len(inside):
            result.extend((f,slug,*identity) for f in (a,b-1))
            continue
        val=[]
        for f in grid:
            radius=4.47 if slug in RAPID else 6.42
            if f in (2079,4310):radius=2.37
            ids=inside[np.abs(inside-f)<=2.3*radius]
            if not len(ids):
                ids=inside[np.argsort(np.abs(inside-f))[:4]]
            weights=np.exp(-.5*((ids-f)/radius)**2)
            original=np.average(observed[ids,1:],weights=weights,axis=0)
            target=np.average(reference[ids,1:],weights=weights,axis=0)
            subset=src[ids[::3],1::4,1::4].reshape(-1,3).astype(float)/255.
            # Centre the coarse spatial sample to avoid any checkerboard bias.
            original[:3]=255*subset.mean(axis=0)+(original[:3]-255*subset.mean(axis=0))*.18
            val.append(frame_fit(subset,target,original,slug,kind))
        curves=np.asarray(val)
        # Relax neighbours and suppress high-frequency gain changes. No smoothing
        # across shot boundaries or between the two ends of the film.
        for _ in range(2):
            d=np.diff(grid)
            xp=curves.copy()
            for j in range(1,len(grid)-1):
                blend=(curves[j-1]*d[j]+curves[j+1]*d[j-1])/(d[j-1]+d[j])
                xp[j]+=((.16 if slug in RAPID else .236)*(blend-curves[j]))
            curves=xp
        rate=(.099 if slug in RAPID else .054)*np.array([1.,1.,1.,.45])
        for order in [range(1,len(grid)),range(len(grid)-2,-1,-1)]:
            direction=order.step
            for j in order:
                prev=j-direction
                limit=abs(grid[j]-grid[prev])*rate
                curves[j]=curves[prev]+np.clip(curves[j]-curves[prev],-limit,limit)
        result.extend((n,slug,*q) for n,q in zip(grid,curves))
    return result


def write(keys,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8') as out:
        out.write('frame,scene,red,green,blue,saturation\n')
        for n,name,*values in keys:
            out.write(f"{n},{name},"+','.join(f'{v:.6f}' for v in values)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind',choices=['render','anime'])
    p.add_argument('flat',type=Path,help='A matching 60 fps render made with STRAIT_FLAT_LIGHT=1')
    p.add_argument('--reference',type=Path,default=DEFAULT)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    data=analyse(pixels(args.reference),stride=1)
    result=fit(pixels(args.flat),data,args.kind)
    path=args.output or BUILD/('light-'+args.kind+'.csv')
    write(result,path)
    print(len(result),'keys in',path)
