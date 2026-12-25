"""Small stereo offline mixer for 'The Tenth Day'. Gain settings are in dBFS RMS.
Works with PCM recordings and generated signals. No online services required.
"""
import math, os, subprocess as sp
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parents[1]
SR=48000
PI=math.pi
TAU=2*PI

def N(seconds):return round(seconds*SR)
def tline(d):return np.arange(N(d),dtype=np.float64)/SR
def gain(db):return np.power(10.,np.asarray(db)*.05)
def db(x):return 20*np.log10(np.maximum(1e-10,x))
def rms(x):return np.sqrt(np.mean(x*x,dtype=np.float64))
def norm(x,level=0):
    x=np.array(x,dtype=np.float32)
    return x*(float(gain(level))/max(rms(x),1.e-8)) if len(x) else x
def smooth(u):
    v=np.clip(u,0.,1.)
    return v*v*(3.-2.*v)
def curve(t,*nodes):
    return np.interp(t,[v[0] for v in nodes],[v[1] for v in nodes])
def fades(x,a=.005,b=.02):
    out=x.copy()
    for y,d in [(out,a),(out[::-1],b)]:
        n=min(N(d),len(x))
        shape=(n,)+(1,)*(out.ndim-1)
        if n>0:y[:n]*=smooth(np.linspace(0,1,n)).reshape(shape)
    return out
def filter_(x,lo,hi=None,order=2):
    if lo and hi:args=([lo,hi],'bandpass')
    elif lo:args=(lo,'highpass')
    elif hi:args=(hi,'lowpass')
    else:return x
    return signal.sosfilt(signal.butter(order,*args,fs=SR,output='sos'),x,axis=0).astype('f')
def band_eq(x,f,q,boost):
    b,a=signal.iirpeak(f,q,fs=SR)
    return x+signal.lfilter(b,a,x,axis=0).astype('f')*float(gain(boost)-1)
def warble(rng,t,step):
    n=max(2,int(t[-1]/step)+2)
    return np.interp(t,np.arange(n)*step,rng.standard_normal(n))
def noise(rng,t,lo,hi):
    return norm(filter_(rng.standard_normal(len(t)).astype('f'),lo,hi))
def osc(freq,phase=0):
    return np.sin(np.cumsum(freq,dtype='d')*(TAU/SR)+phase)
def rand(seed):return np.random.default_rng(seed)
def angle(p):
    a=(np.clip(p,-1,1)+1)*(PI*.25)
    return np.cos(a),np.sin(a)
def pcm(file):
    sr,x=wavfile.read(file)
    if np.issubdtype(x.dtype,np.integer):x=x.astype('f')/(-float(np.iinfo(x.dtype).min))
    return x.astype('f'),sr
def convert(x,sr,rate=1.0):
    r=round(sr*rate)
    if r==SR:return x
    m=math.gcd(r,SR)
    return signal.resample_poly(x,SR//m,r//m,window=('kaiser',7.2)).astype('f')

def window_level(x):
    w=N(.04)
    y=np.asarray(x,dtype='d')
    return np.sqrt(np.maximum(0.,signal.fftconvolve(y*y,np.ones(w)/w,mode='same')))
def vocal(x,sr,rate=1.,role='K',level=-20.6,dark=0.):
    """Close dialogue mic. Light parallel compression, presence, de-essing."""
    y=convert(x,sr,rate)
    y=fades(filter_(y,59 if role=='K' else 49,13800),.009,.035)
    a=window_level(y)
    ref=np.percentile(a[a>a.max()*.13],63)
    y*=float(gain(-18.)/max(1e-7,ref))
    y=band_eq(y,156 if role=='S' else 187,1.35,.85+dark)
    y=band_eq(y,390,.84,-1.85)
    y=band_eq(y,1690 if role=='S' else 2390,.77,2.35-dark*.55)
    y=band_eq(y,4100,1.38,.8)
    high=filter_(y,4900,10000)
    y-=high*(smooth((db(window_level(high))+37)/12.)*.36)
    y*=gain(-.40*np.maximum(0,db(window_level(y))+22))
    y=np.tanh(y*1.25)
    a=window_level(y)
    ref=np.percentile(a[a>a.max()*.12],69)
    return fades(y*(float(gain(level))/max(1e-7,ref)),.006,.018).astype('f')

def early(x,seed,duration=.68,stone=1.):
    """Sparse returns from the water, the concrete wharf and two far walls."""
    rng=rand(seed)
    t=tline(duration)
    ir=np.zeros_like(t)
    for d,g in [(.036,.7),(.061,-.4),(.097,.33),(.143,-.26),(.241,.17)]:
        idx=N((d+rng.uniform(-.004,.005))*stone)
        if idx<len(t):ir[idx]=g
    tail=noise(rng,t,145,5300)*np.exp(-6.6*t/duration)*smooth((t-.041)/.05)
    ir+=tail*(.75/np.linalg.norm(tail))
    ir/=np.linalg.norm(ir)
    return signal.oaconvolve(filter_(x,160,4800),ir.astype('f'))

class Stage:
    def __init__(self,dur):
        self.dur=dur
        self.arr=np.zeros((N(dur),2),dtype='f')
        self.count=0
    def put(self,start,x,amp=None,p=0,*,delay=0,reflections=None,seed=None):
        self.count+=1
        if amp is not None:x=norm(x,amp)
        else:x=np.asarray(x,dtype='f')
        i=N(start)
        if x.ndim==2:
            assert x.shape[1]==2
            a,b=max(0,-i),min(len(x),len(self.arr)-i)
            if b>a:self.arr[i+a:i+b]+=x[a:b]
            return
        if isinstance(p,tuple):p=np.linspace(*p,len(x))
        for k,g in enumerate(angle(p)):
            off=i+(N(delay) if k==1 else 0)
            a,b=max(0,-off),min(len(x),len(self.arr)-off)
            if a<b:
                self.arr[off+a:off+b,k]+=x[a:b]*(g if np.isscalar(g) else g[a:b])
            if reflections is not None:
                dbv,decay=reflections
                refl=early(x,(seed if seed is not None else self.count)*379+k,decay)
                b=min(len(refl),len(self.arr)-i)
                if b>max(0,-i):
                    self.arr[max(i,0):i+b,k]+=refl[max(0,-i):b]*float(gain(dbv-3))
    def speech(self,start,file,a,b,role,rate=1.,level=-20.6,p=None,dark=0.,verb=-22,decay=.72):
        x,sr=pcm(file)
        x=vocal(x[round(a*sr):round(b*sr)],sr,rate,role,level,dark)
        self.put(start,x,p=(-.145 if role=='K' else .145) if p is None else p,
            reflections=(verb,decay),seed=36 if role=='K' else 38)
        return start+len(x)/SR
    def save(self,path,a=.04,b=.18):
        path=Path(path)
        path.parent.mkdir(parents=True,exist_ok=True)
        wavfile.write(path,SR,fades(self.arr,a,b).astype('<f4'))
def encode(src,out,extra=()):
    out=Path(out)
    ext=out.suffix
    codec={'.m4a':['-c:a','aac','-b:a','256k','-movflags','+faststart'],
           '.mp3':['-c:a','libmp3lame','-b:a','256k','-id3v2_version','3'],
           '.wav':['-c:a','pcm_s24le'],'.flac':['-c:a','flac','-sample_fmt','s32']}[ext]
    out.parent.mkdir(exist_ok=True,parents=True)
    sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-i',str(src),'-vn',*extra,
            '-ar',str(SR),*codec,str(out)],check=True)
