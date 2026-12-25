"""Time samples for native 60 Hz motion conversion, isolated to each selected take.

A hold lists the *second* source picture of a protected transition. There is
no interpolation across a cut, a held transition or the timed exposure cels.
Only timing and differences of our own 24 fps takes enter this calculation.
"""
import argparse
import csv
from dataclasses import dataclass
import math
from pathlib import Path
import numpy as np

from edit import FILM, PLATES, HITS, Reel, timeline

HOLDS=FILM/'holds.csv'
# Hand contact and fracture edges read better as held drawings. The small
# pauses in the fist wind-up and the giant wave carry the weight of the hit.
DRAWN={'seal','charge','rift','wings','giant'}


@dataclass(frozen=True)
class Sample:
    index: int
    source: int
    phase: float


def changes(path):
    from verify import decode, analyse
    rgb=decode(path)
    data=analyse(rgb,1)
    # Two spatial scales distinguish camera/texture noise from a new image.
    small=rgb[:,2:52,3:93].astype(float).reshape(len(rgb),5,10,9,10,3).mean(axis=(2,4))
    coarse=abs(small[1:]-small[:-1]).mean(axis=(1,2,3))
    exposure=np.abs(np.diff(data[:,1:4],axis=0)).mean(1)
    return np.round(np.column_stack([data[1:,7],coarse,exposure]),3)


def classify(table):
    out=[]
    for tag,metrics in sorted(table.items()):
        for i,(delta,coarse,exposure) in enumerate(metrics,1):
            if delta>=32 or coarse>=21 or exposure>=14:
                reason='abrupt'
            elif delta<1.35:
                reason='static'
            else:
                continue
            out.append([tag,i,reason])
    return out


def export_holds(rows,path):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['take','second_frame','reason'])
        w.writerows(rows)


def read_holds(path=HOLDS):
    import os
    sakuga = os.environ.get('STRAIT_RETAKE') == '5'
    custom_holds = Path('build/v5/holds_sakuga.csv')
    if sakuga and custom_holds.is_file():
        path = custom_holds
    with path.open(encoding='utf-8') as f:
        return {
            (r['take'],int(r['second_frame']))
            for r in csv.DictReader(f)
            if (not sakuga or r.get('reason') == 'abrupt')
        }


def samples(rows,holds=None):
    import os
    sakuga = os.environ.get('STRAIT_RETAKE') == '5'
    if holds is None:holds=read_holds()
    reels=[]
    decisions=[]
    last=None
    end=0
    for row in rows:
        if row.take=='-':continue
        if row.take=='geometry' or row.position<0:raise ValueError('Conversion needs a video take')
        p=row.position
        low=math.floor(p)
        phase=round(p-low,7)
        # Neighbouring source positions can have different cuts or flashes.
        # In SAKUGA_2D_PASS (STRAIT_RETAKE=5), interpolate smoothly across all non-cut frames!
        if sakuga:
            if (row.number in HITS or row.number>=4311
                or (row.take,low+1) in holds or phase<.035 or phase>.965):
                phase=float(row.local-low)
        else:
            if (row.scene in DRAWN or row.number in HITS or row.number>=4311 or row.number in (622,623)
                or (row.take,low+1) in holds or phase<.065 or phase>.935):
                phase=float(row.local-low)
        if last is None or row.take!=last.take or p<last.position or row.scene!=last.scene:
            reels.append(Reel(row.take,low,low+1,end))
        reel=reels[-1]
        reel.stop=max(reel.stop,low+1+int(phase>0))
        end=reel.base+reel.stop-reel.first
        decisions.append(Sample(reel.base+low-reel.first,low,phase))
        last=row
    return reels,decisions


def flatten_flow(rows,path):
    reels,decisions=samples(rows)
    # Black is synthesized in the final shader and consumes no video input.
    indices=[]
    n=0
    for row in rows:
        if row.take=='-':
            indices.append(-1)
        else:
            indices.append(n)
            n+=1
    if n!=len(decisions):raise ValueError('Mismatch in visible frame count')
    with path.open('w',encoding='ascii') as f:
        for d in decisions:
            f.write(f'{d.index} {d.phase:.7f}\n')
    print('Original drawings',n-sum(0<d.phase<1 for d in decisions),
          'intermediate samples',sum(0<d.phase<1 for d in decisions),flush=True)
    return reels,indices


def sample_map(rows):
    """Return the input endpoints and phase of each delivered display frame."""
    if any(r.take=='geometry' for r in rows):
        return [(r.local,r.local,0.) for r in rows]
    _,sequence=samples(rows)
    it=iter(sequence)
    mapping=[]
    for row in rows:
        if row.take=='-':
            mapping.append((-1,-1,0.))
            continue
        d=next(it)
        if d.phase==0 or d.phase==1:
            mapping.append((row.local,row.local,0.))
        else:
            mapping.append((d.source,d.source+1,d.phase))
    return mapping


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scan',type=Path,help='Recompute automatic holds from the selected 24 Hz takes')
    options=p.parse_args()
    rows=timeline('strait')
    if options.scan:
        all_takes=sorted({r.take for r in rows if r.take!='-'})
        table={tag:changes(PLATES/(tag+'.mp4')) for tag in all_takes}
        export_holds(classify(table),options.scan)
    _,plan=samples(rows,read_holds(options.scan or HOLDS))
    print(len(plan),'visible,',sum(0<d.phase<1 for d in plan),'interpolated')
