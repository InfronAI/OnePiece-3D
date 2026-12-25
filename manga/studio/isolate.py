"""Offline reference speech isolation at the original 44.1 kHz sample rate.
Use the locally cached, explicitly pinned ONNX files only. No audio uploads.
"""
from pathlib import Path
import sys,os,hashlib,subprocess as sp,time,math
import numpy as np
from scipy.fft import rfft,irfft
from scipy.io import wavfile
from scipy.signal.windows import hann
ROOT=Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT/'build/duel/.print-env/lib/python3.11/site-packages'))
import onnxruntime as rt
DIRECTORY=ROOT/'build/retake'
MODELS=DIRECTORY/'models'
SRC=ROOT/'reference/BV1MBmdzrEgv.mp4'
specs=[
    ('Voc','UVR-MDX-NET-Voc_FT.onnx',7680,1.021,'534b2070fcc7df514b13ef660dc8cbb328679c2374d04354a5c42bb14ecce111'),
    ('Kim','Kim_Vocal_2.onnx',7680,1.009,'ce74ef3b6a6024ce44211a07be9cf8bc6d87728cc852a68ab34eb8e58cde9c8b'),
    ('Inst','UVR-MDX-NET-Inst_HQ_3.onnx',6144,1.022,'317554b07fe1ea5279a77f2b1520a41ea4b93432560c4ffd08792c30fddf9adc')]
SR=44100
H=1024
FRAMES=256
BLOCK=H*(FRAMES-1)
def sound():
    data=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(SRC),'-vn','-ar',str(SR),'-ac','2','-f','f32le','-'])
    return np.frombuffer(data,'<f4').reshape(-1,2).copy()
def model(spec,x,stride=148,passes=1,suffix=''):
    who,net,nfft,scale,digest=spec
    f=MODELS/net
    assert hashlib.sha256(f.read_bytes()).hexdigest()==digest
    job=rt.SessionOptions();job.intra_op_num_threads=5;job.inter_op_num_threads=1
    job.graph_optimization_level=rt.GraphOptimizationLevel.ORT_ENABLE_ALL
    ins=rt.InferenceSession(str(f),sess_options=job,providers=['CPUExecutionProvider'])
    node=ins.get_inputs()[0]
    assert node.shape[1:]==[4,3072,256]
    win=hann(nfft,sym=False).astype('f')
    def masks(q):
        mix=np.pad(q.T,((0,0),(nfft//2,nfft//2)),mode='reflect')
        windows=np.lib.stride_tricks.sliding_window_view(mix,nfft,axis=-1)[:,::H]
        ft=rfft(windows*win,axis=-1)
        spec=ft[:,:,:3072].view('f').reshape(2,FRAMES,3072,2).transpose(0,3,2,1).reshape(1,4,3072,FRAMES).copy()
        spec[:,:,:3,:]=0
        def run(inp):
            return ins.run(None,{node.name:inp})[0]
        out=run(spec)
        if passes>1:out=(out-run(-spec))*.5
        z=out.reshape(2,2,3072,FRAMES).transpose(0,3,2,1).copy().view('complex64')[...,0]
        ft[:,:,:3072]=z
        ft[:,:,3072:]=0.
        frames=irfft(ft,n=nfft,axis=-1)*win
        total=np.zeros_like(mix)
        den=np.zeros(total.shape[1],'f')
        for i in range(FRAMES):
            loc=slice(i*H,i*H+nfft)
            total[:,loc]+=frames[:,i,:]
            den[loc]+=win**2
        keep=slice(nfft//2,nfft//2+BLOCK)
        return (total[:,keep]/den[keep]).T
    # Surround every source sample with a long context. Crossfade overlapping estimates.
    step=H*stride
    pad=(BLOCK-step)//2
    src=np.pad(x,((pad,BLOCK+pad),(0,0)),mode='reflect')
    result=np.zeros_like(src);den=np.zeros((len(src),1),'f')
    weight=hann(BLOCK,sym=False).astype('f')[:,None]**1.5
    start=time.monotonic()
    for j,a in enumerate(range(0,len(x),step)):
        b=a+BLOCK
        result[a:b]+=masks(src[a:b])*weight
        den[a:b]+=weight
        if j%5==0:print(who,j+1,'of',math.ceil(len(x)/step),round(time.monotonic()-start,1),flush=True)
    y=result[pad:pad+len(x)]/den[pad:pad+len(x)]
    y=x-y*scale if who=='Inst' else y*scale
    assert x.shape==y.shape and np.isfinite(y).all()
    wavfile.write(DIRECTORY/(who+suffix+'.wav'),SR,y)
    print('done',who,'max',np.max(abs(y)),flush=True)
    return y
if __name__=='__main__':
    x=sound()
    for spec in specs:
        if not sys.argv[1:] or spec[0] in sys.argv[1:]:
            model(spec,x)
