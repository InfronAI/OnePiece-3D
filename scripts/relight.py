"""Refine the exposure sheet of a completed print from per-frame meter readings.

For shots with strobing spray the steering signal has two parts. Red/blue balance
and contrast follow the environment slowly. Luminance can also track an abrupt
occlusion. Short isolated *new* pulses are regularized more strongly than those
present in both prints. All fits stop at cut boundaries and skip the impact cels.
"""
import argparse
import csv
from pathlib import Path
import numpy as np

from compare import cache_pair, REFERENCE, MASTERS
from lighting import FACES, LUMA
from produce import BUILD, ROOT, schedule
from trim import LOCKED, smooth, save


def interpolate(x,values,at):
    """Same monotone cubic used for preview and arbitrary-frame Metal seeks."""
    x=np.asarray(x,float)
    values=np.asarray(values,float)
    at=np.asarray(at,float)
    gaps=np.diff(x)[:,None]
    if len(x)<2 or (gaps<=0).any():raise ValueError('Invalid colour knots')
    secant=np.diff(values,axis=0)/gaps
    slope=np.zeros_like(values)
    prev,after=secant[:-1],secant[1:]
    same=prev*after>0
    np.divide(2*prev*after,prev+after,out=slope[1:-1],where=same)
    i=np.searchsorted(x,at,side='right')-1
    i=np.clip(i,0,len(x)-2)
    d=gaps[i]
    u=(at-x[i])[:,None]/d
    return (values[i]+(values[i+1]-values[i])*u**2*(3-2*u)
            +d*u*(1-u)*(slope[i]*(1-u)-slope[i+1]*u))


def read_trim(path):
    with path.open(encoding='utf-8') as f:
        lines=list(csv.DictReader(f))
    data=np.empty((4314,4))
    for cut in schedule('strait')[:-1]:
        a,b=cut['first'],cut['end']
        knots=[row for row in lines if row['scene']==cut['scene']]
        x=[int(k['frame']) for k in knots]
        if x[0]!=a or x[-1]!=b-1:raise ValueError('Incorrect cut in '+cut['scene'])
        y=np.array([[float(r[k]) for k in ['red','green','blue','contrast']] for r in knots])
        data[a:b]=interpolate(x,y,np.arange(a,b))
    return data


def sparse_keys(values,tolerance=.00115):
    """Add the worst residual gradually, keeping the exported sheet editable."""
    chosen={0,len(values)-1}
    while True:
        indices=sorted(chosen)
        approx=interpolate(indices,values[indices],np.arange(len(values)))
        diff=np.max(abs(approx-values),axis=1)
        add=[]
        for start,stop in zip(indices,indices[1:]):
            if stop<=start+1:continue
            best=start+1+int(np.argmax(diff[start+1:stop]))
            if diff[best]>tolerance:add.append(best)
        if not add:return indices
        chosen.update(add)


def exposure(src,ref,valid):
    # At each frame solve for the diffuse fill in display levels. Penalize a
    # change in fill, then a sharp kink in the resulting image's brightness.
    # Real occlusions and hard light changes remain localized to one exposure.
    n=len(src)
    idn=np.eye(n)
    d1=np.diff(idn,axis=0)
    d2=np.diff(idn,n=2,axis=0)
    err=ref-src
    variation=np.abs(d1@err)
    ridge=.003+.116/(1+(variation/3.6)**2)
    ridge*=valid[:-1]&valid[1:]
    curvature=.003+.055/(1+(abs(d2@ref)/6.8)**2)
    curvature*=valid[:-2]&valid[1:-1]&valid[2:]
    # A direction change already present in the reference receives less
    # filtering than an otherwise unmotivated peak in the rendered output.
    m=d2.T*curvature@d2
    lhs=1.027*idn+(d1.T*ridge)@d1+m
    out=np.linalg.solve(lhs,err-m@src)
    return np.where(valid,np.clip(out,-34.,34.),0.)


def refine(measured,reference,old):
    if measured.shape!=reference.shape or len(reference)!=4551:raise ValueError('Duration mismatch')
    keys=[]
    for shot in schedule('strait')[:-1]:
        a,b=shot['first'],shot['end']
        name=shot['scene']
        valid=np.array([t not in LOCKED for t in range(a,b)])
        src=measured[a:b,1:4]/255.
        ref=reference[a:b,1:4]/255.
        y=src@LUMA
        sigma=measured[a:b,4:5]/255.
        delta=exposure(y*255.,(ref@LUMA)*255.,valid)[:,None]/255.
        face=name in FACES
        chroma=ref-src-((ref-src)@LUMA)[:,None]
        # Retain the signature colours of the original actors. Balance a
        # dominant cast at the rate of the bounce light on the set.
        bound=.032 if face else .055
        cast=smooth(np.clip(chroma,-.092,.092),valid,4.1 if face else 3.1,.008)
        cast=np.clip(cast*(.28 if face else .49),-bound,bound)
        cast-=(cast@LUMA)[:,None]
        # Restrained slope correction about the mean. The midtone response
        # curve below is the spatial average of the printer's quadratic mask.
        gap=reference[a:b,4:5]/255.-sigma
        contrast=smooth(gap/np.maximum(.10,sigma),valid,5.,.016)
        contrast=np.clip(contrast*(.26 if face else .43),-.072,.109)
        base=old[a:b]
        # Meter only the slope change the printer can actually apply. Using an
        # unclamped increment here darkens bright shots already at the limit.
        contrast=np.clip(base[:,3:]+contrast,.69,1.34)-base[:,3:]
        bias=base[:,:3]+(base[:,3:]-1)*(y[:,None]-.455)
        center=np.clip(src-bias*.82,.035,.965)
        variance=(sigma/np.maximum(.76,base[:,3:]))**2
        mask=.43+2.28*(center*(1-center)-variance)
        mask=np.clip(mask,.52,.995)
        # A partially clipped colour primary responds less than a midtone.
        edge=np.minimum(src,1-src)
        mask*=np.clip(.71+2.25*edge,.71,1.)
        weight=np.maximum(.54,(mask@LUMA)[:,None])
        change=delta/weight+cast/mask-(y[:,None]-.455)*contrast
        adjusted=base+np.column_stack((change,contrast))
        adjusted[:,:3]=np.clip(adjusted[:,:3],-.275,.275)
        adjusted[:,3]=np.clip(adjusted[:,3],.69,1.34)
        adjusted[~valid]=base[~valid]
        for i in sparse_keys(adjusted):
            keys.append((i+a,name,*adjusted[i]))
    return keys


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind',choices=['render','anime'])
    p.add_argument('--base',type=Path,help='Master used to measure the current light sheet')
    p.add_argument('--trim',type=Path,help='The matching trim CSV used in that master')
    p.add_argument('--reference',type=Path,default=REFERENCE)
    p.add_argument('--output',type=Path)
    opts=p.parse_args()
    trim=opts.trim or ROOT/'film'/('trim-'+opts.kind+'.csv')
    master=opts.base or MASTERS[opts.kind]
    dest=opts.output or BUILD/('relit-'+opts.kind+'.csv')
    if dest.resolve()==trim.resolve():p.error('Use a separate file to keep the baseline')
    dest.parent.mkdir(parents=True,exist_ok=True)
    keys=refine(cache_pair(master)[1],cache_pair(opts.reference)[1],read_trim(trim))
    save(keys,dest)
    print(len(keys),'keys written to',dest)
