"""Show actual cut frames to the reviewer. Luma changes are inspection clues, not quality scores."""
from pathlib import Path
import json,subprocess as sp,numpy as np
d=Path(__file__).resolve().parent.parent/'compare'
for file in sorted(d.glob('*-?.mp4')):
 v=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-i',str(file),'-vf','scale=96:54,format=gray','-f','rawvideo','-']),np.uint8).reshape(-1,54,96)
 delta=np.mean(np.abs(np.diff(v.astype(float),axis=0)),axis=(1,2))
 print(file.stem,'changes',[(int(n+1),float(round(delta[n],1)))for n in delta.argsort()[::-1][:6]],'joins',[(n,float(round(delta[n-1],1)))for n in [34,72,96]])
