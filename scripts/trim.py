"""Fit the last timing pass to whole-frame exposure and contrast readings.

The input is a conform made with STRAIT_BASE_PRINT=1. The reference supplies
only its RGB averages and the standard deviation of its luminance per frame.
No shapes, pixels or camera coordinates are transferred between movies.
"""
from pathlib import Path
import argparse
import csv
import numpy as np

from compare import REFERENCE, cache_pair
from produce import BUILD, schedule
from edit import HITS
from lighting import FACES, RAPID, LUMA

LOCKED=set(HITS)|{4311,4312,4313}


def smooth(values,valid,sigma,rate):
    """Weighted local linear regression, with a slew limit in both directions."""
    frames=len(values)
    i=np.arange(frames,dtype=float)
    dx=i[None,:]-i[:,None]
    w=np.exp(-.5*(dx/sigma)**2)*valid[None,:]
    w/=np.maximum(w.sum(1,keepdims=True),1e-20)
    m=(w*dx).sum(1,keepdims=True)
    centered=dx-m
    factor=w*(1-m*centered/(.46*sigma*sigma+(w*centered**2).sum(1,keepdims=True)))
    result=factor@values
    for direction in (1,-1):
        rows=result[::direction]
        for j in range(1,len(rows)):
            rows[j]=rows[j-1]+np.clip(rows[j]-rows[j-1],-rate,rate)
    return result


def fit(measured,reference,kind):
    if measured.shape!=reference.shape or len(reference)!=4551:raise ValueError('Unexpected duration')
    keys=[]
    for shot in schedule('strait')[:-1]:
        name=shot['scene']
        a,b=shot['first'],shot['end']
        ok=np.array([t not in LOCKED for t in range(a,b)])
        src=measured[a:b,1:5]/255.
        ref=reference[a:b,1:5]/255.
        mean=src[:,:3]
        sigma=src[:,3:4]
        target=ref[:,:3]-mean
        delta=(target@LUMA)[:,None]
        chroma=target-delta
        face=name in FACES
        fast=name in RAPID or name in {'meet','pressure','bite','sprint','orb','rise'}
        # In the shader W(t) = .43 + 2.28t(1-t). Bound the inverse response
        # on saturated primaries and keep natural skin hues stable.
        response=np.clip(.43+2.28*(mean*(1-mean)-sigma*sigma),.51,1.)
        brightness=np.clip(delta*(.84 if face else .94),-.119,.119)
        rgb=np.clip(chroma*(.225 if face else .44),-.048,.048)
        if name in {'giant','fall','pressure','blast','howl','beak'}:rgb*=.62
        difference=ref[:,3:4]-sigma
        contrast=np.clip(.8*difference/np.maximum(.11,sigma),-.172,.22)
        if name=='rain':contrast=np.clip(contrast*1.37,-.245,.22)
        if face:contrast*=.76
        amount=smooth(contrast,ok,5.7 if fast else 7.7,.011)
        tone=smooth(brightness/response,ok,1.8 if fast else 2.6,.022 if fast else .015)
        balance=smooth(rgb/response,ok,4.4 if fast else 6.8,.009)
        pivot=smooth((mean@LUMA)[:,None]-.455,ok,2.7,.031)
        bias=tone+balance-amount*pivot
        values=np.column_stack((np.clip(bias,-.176,.176),1+amount))
        # Endpoints keep shots independent. C1 interpolation is evaluated at
        # display rate, even when the source frame was deliberately held.
        grid=sorted({0,b-a-1,*range(0,b-a,3 if fast else 5)})
        for j in grid:
            keys.append((a+j,name,*values[j]))
    return keys


def save(keys,destination):
    with destination.open('w',encoding='utf-8',newline='') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(['frame','scene','red','green','blue','contrast'])
        for frame,slug,*p in keys:
            writer.writerow([frame,slug,*(f'{v:.6f}' for v in p)])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind',choices=['anime','render'])
    p.add_argument('base',type=Path)
    p.add_argument('--reference',type=Path,default=REFERENCE)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    keys=fit(cache_pair(args.base)[1],cache_pair(args.reference)[1],args.kind)
    dest=args.output or BUILD/('trim-'+args.kind+'.csv')
    save(keys,dest)
    print(len(keys),'keys in',dest)
