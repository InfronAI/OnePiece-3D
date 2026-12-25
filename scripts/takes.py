"""Inspect generated takes by hard-cut candidates and native frame positions."""
import argparse
import json
from pathlib import Path
import subprocess as sp
import numpy as np
from produce import ROOT,BUILD
BASE=BUILD/'infron'
def compact(path,w=112,h=62):
    data=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','4','-i',str(path),'-an','-vf',f'scale={w}:{h}:flags=area',
                             '-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
    return np.frombuffer(data,dtype=np.uint8).reshape(-1,h,w,3).astype(np.float32)

def differences(rgb):
    delta=np.abs(rgb[1:]-rgb[:-1])
    area=(delta.mean(axis=3)>20).mean(axis=(1,2))
    return np.r_[0.,delta.mean(axis=(1,2,3))],np.r_[0.,area]

def detect(rgb):
    diff,area=differences(rgb)
    hist=np.eye(8,dtype=np.float32)
    # A coarse colour histogram and localized differences discriminate a
    # full-scene change from a small, fast object on a stable background.
    down=rgb[:,::2,::2,:]
    colors=hist[np.minimum(7,down.astype(int)//32)].mean(axis=(1,2))
    shift=np.r_[0,np.abs(colors[1:]-colors[:-1]).sum(axis=(1,2))/6]
    score=diff*(1+shift)*(.41+area*.59)
    peaks=(score>np.r_[0.,score[:-1]]) & (score>=np.r_[score[1:],0.])
    candidates=np.where(peaks&(score>10))[0]
    ranked=sorted(candidates,key=lambda i:-score[i])
    return [(int(i),round(float(diff[i]),1),round(float(area[i]),2),round(float(score[i]),1)) for i in ranked[:12]]

def report(name):
    spec=json.loads((BASE/'jobs'/(name+'.json')).read_text())
    path=BASE/'clips'/(name+'.mp4')
    rgb=compact(path)
    print(name,len(rgb),'frames, requested cuts',[(x[0],x[3]) for x in spec.get('markers',[])])
    print('Candidate cuts (frame, MAE, changed fraction, rank score)',detect(rgb))
    return len(rgb)

def tile(name,indices,w=328,cols=4):
    output=BUILD/'inspection'/(name+'.jpg')
    output.parent.mkdir(exist_ok=True)
    frames=sorted(set(indices))
    expression='+'.join(f'eq(n\\,{v})' for v in frames)
    rows=(len(frames)+cols-1)//cols
    graph=f'select={expression},scale={w}:-2,tile={cols}x{rows}'
    sp.run(['ffmpeg','-nostdin','-v','error','-threads','4','-y','-i',str(BASE/'clips'/(name+'.mp4')),
        '-an','-vf',graph,'-frames:v','1','-q:v','2',str(output)],check=True)
    print(output.name,frames)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('names',nargs='+');ap.add_argument('--step',type=int,default=0)
    ap.add_argument('--frames',type=int,nargs='+',default=[]);ap.add_argument('--width',type=int,default=328)
    ap.add_argument('--cols',type=int,default=4)
    args=ap.parse_args()
    for name in args.names:
        count=report(name)
        if args.step or args.frames:tile(name,args.frames or range(0,count,args.step),args.width,args.cols)
