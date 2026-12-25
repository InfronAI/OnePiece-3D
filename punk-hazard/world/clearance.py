"""Sample the actual Metal depth pass along the camera tracks. Report near-plane hazards."""
import argparse,os,subprocess,sys
from pathlib import Path
from itertools import groupby
D=Path(__file__).resolve().parent
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('--fps',type=int,default=6)
cli.add_argument('--quality',type=int,default=0)
cli.add_argument('--start',type=float,default=0.)
cli.add_argument('--end',type=float,default=72.)
a=cli.parse_args()
tmp=D.parent/'.work'
times=[(j+.5)/a.fps for j in range(round(a.start*a.fps),round(a.end*a.fps))]
with open(tmp/'clearance.log','wb') as log:
    out=subprocess.check_output([str(tmp/'drift'),'288','162',str(a.quality),*map(str,times)],
               stderr=log,cwd=D,env=dict(os.environ,DRIFT_SURVEY='1'))
(tmp/'aperture.txt').write_bytes(out)
samples=[[float(x) for x in row.split()]for row in out.decode().splitlines()]
assert len(samples)==len(times)
print('Cut      Closest        Near 3%         Centre third   Min. range / focus')
for k,rows in groupby(samples,lambda v:int(v[1])):
    arr=list(rows)
    table=[]
    for fun in (lambda v:v[2],lambda v:v[3],lambda v:v[5],lambda v:v[6]/v[7]):
        m=min(arr,key=fun)
        table.append(f'{fun(m):7.2f}@{m[0]:05.2f}')
    print(f'{k+1:02}   '+'  '.join(table))
