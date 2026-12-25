"""Reduce ambient underscore only in short, dialogue-bearing cuts. Input is local mono."""
from castbook import RAW
import isolate as iso
from scipy.signal import resample_poly
from scipy.io import wavfile
from contextlib import redirect_stdout
from io import StringIO
import json,numpy as np,sys,hashlib
N=lambda t:round(t*48000)
WINDOWS={
  # key, source cue window. Audio coordinates are retained exactly.
  7:[(24,32.7)],
  10:[(38,49),(81,88)],
  13:[(.1,17.8)]
}
def at48(k):return RAW/f'Ann0{k}.wav'
def render(k,windows):
    source=at48(k)
    sr,mono=wavfile.read(source,mmap=True)
    assert sr==48000 and mono.ndim==1
    for a,b in windows:
        n=N(b)-N(a)
        lab=f'.{k}-{a}'
        x=resample_poly(mono[N(a):N(b)],147,160,window=('kaiser',8.5))
        x=np.repeat(x[:,None],2,axis=1)
        buf=[]
        for j in [0,1]:
            path=iso.DIRECTORY/(iso.specs[j][0]+lab+'.wav')
            if not path.exists():
                with redirect_stdout(StringIO()):y=iso.model(iso.specs[j],x,passes=2,suffix=lab)
            else:
                _,y=wavfile.read(path)
            assert x.shape==y.shape
            buf.append(y.mean(axis=1))
        mid=.622*buf[0]+.378*buf[1]
        clean=resample_poly(mid,160,147,window=('kaiser',8.5))[:n]
        assert len(clean)==n and np.all(np.isfinite(clean))
        wavfile.write(RAW/('room'+lab+'.wav'),sr,clean.astype('f'))
        print(k,a,b,float(abs(clean).max()),flush=True)
if __name__=='__main__':
    for num in sys.argv[1:] or [10,13,7]:
        k=int(num)
        render(k,WINDOWS[k])
