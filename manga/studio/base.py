"""Assemble an open dialogue edit from the local Ten Days mix, without synthetic attack calls."""
from pathlib import Path
import sys,os
HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parent
CACHE=ROOT/'build/retake'
OUT=ROOT/'out'
sys.path.insert(0,str(ROOT/'punk-hazard/studio'))
from desk import wavfile, SR, N
from extended import mix
def base():
    loc=CACHE/'base'
    loc.mkdir(exist_ok=True,parents=True)
    paths=[loc/(name+'.wav') for name in ['voices','sound','score']]
    if not all(p.is_file() for p in paths):
        tracks=mix(lambda k,t,x: (t,None if k in ('S4','S5','K5','K6') else x))
        for path,x in zip(paths,tracks,strict=True):
            wavfile.write(path,SR,x)
    result=[]
    for p in paths:
        rate,x=wavfile.read(p,mmap=True)
        assert rate==SR and x.shape==(N(211),2)
        result.append(x)
    return result
if __name__=='__main__':print([x.shape for x in base()])
