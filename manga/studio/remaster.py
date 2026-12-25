"""Offline stereo edition builder. Inputs are three aligned 24-bit FLAC files.
The archived stems are sufficient, without edits, actors, ML models or network access.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,subprocess as sp, json,re
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy import signal
BASE=Path(__file__).resolve().parents[1]
STEMS=BASE/'dialogue/stems'
SR=48000
def db(v):return 20.*np.log10(np.maximum(v,1e-10))
def ratio(v):return np.power(10.,v*.05)
def decode(file):
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(file),'-map','0:a:0','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2)
def measure(file):
    cmd=['ffmpeg','-hide_banner','-nostdin','-v','info','-i',str(file),'-map','0:a:0','-af','ebur128=peak=true','-f','null','-']
    r=sp.run(cmd,stderr=sp.PIPE,check=True,text=True)
    tail=r.stderr.split('Summary:')[-1]
    return {key:float(re.search(word+r'\s*(-?[\d.]+)',tail)[1]) for key,word in
             [('LUFS','I:'),('LRA','LRA:'),('dBTP','Peak:')]}
def detector(y):
    """Oversample the bus, with real neighbouring samples at all block boundaries."""
    assert len(y)%48==0 and y.shape[1]==2
    peaks=np.empty(len(y)//48,'f')
    for i in range(0,len(y),SR):
        j=min(len(y),i+SR)
        # Quiet blocks cannot reach the ceiling at the expected gain.
        if abs(y[i:j]).max()<.115:
            peaks[i//48:j//48]=np.abs(y[i:j]).reshape(-1,96).max(axis=1)
            continue
        l,r=max(0,i-96),min(j+96,len(y))
        w=signal.resample_poly(y[l:r],4,1,axis=0,window=('kaiser',7.6))
        up=w[(i-l)*4:(j-l)*4]
        peaks[i//48:j//48]=np.abs(up).reshape(-1,384).max(axis=1)
    return db(peaks)
def limit(x,peaks,boost,ceiling):
    excess=np.maximum(0.,peaks+boost-ceiling)
    fast=uniform_filter1d(maximum_filter1d(excess,19),9)
    recovery=.88*uniform_filter1d(maximum_filter1d(excess,67,origin=21),49,origin=18)
    env=np.maximum(fast,recovery)
    y=np.empty_like(x)
    for i in range(0,len(y),SR):
        j=min(i+SR,len(y));l=max(0,i//48-1);r=min(len(env),j//48+2)
        ride=np.interp((np.arange(i,j)+.5)/48,np.arange(l,r)+.5,env[l:r])
        y[i:j]=x[i:j]*ratio(boost-ride).astype('f')[:,None]
    return y
def master(mix,file,aim=-16.6,ceiling=-2.06):
    assert np.isfinite(mix).all() and abs(mix).max()>1e-6
    y=signal.sosfilt(signal.butter(2,25.,'highpass',fs=SR,output='sos'),mix,axis=0).astype('f')
    wavfile.write(file,SR,y)
    base=measure(file);boost=aim-base['LUFS']
    peaks=detector(y)
    for _ in range(4):
        z=limit(y,peaks,boost,ceiling)
        assert abs(z).max()<1
        wavfile.write(file,SR,z);del z
        final=measure(file)
        if final['dBTP']> -1.55:
            ceiling+=-1.88-final['dBTP']
        elif abs(aim-final['LUFS'])<=.21:break
        boost+=aim-final['LUFS']
    if final['dBTP']> -1.35:raise RuntimeError('True-peak ceiling exceeded')
    return final
def publish(mix,dst,name,title,*,both=False,note='Fan audio edit with a new score and foley.'):
    dst=Path(dst);dst.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=dst,prefix='.mix-') as safe:
        src=Path(safe)/'Print.wav'
        result=master(mix,src)
        for ext,args in [('mp3',['-c:a','libmp3lame','-b:a','256k','-id3v2_version','3']),
                         ('flac',['-c:a','flac','-sample_fmt','s32'])]:
            if ext=='flac' and not both:continue
            file=dst/(name+'.'+ext);temp=Path(safe)/file.name
            sp.run(['ffmpeg','-v','error','-y','-nostdin','-xerror','-i',src,'-map_metadata','-1',
               '-metadata','title='+title,'-metadata','artist=庞克哈萨德 · 同人广播剧','-metadata','album=半步',
               '-metadata','comment='+note,'-map','0:a',*args,temp],check=True)
            result=measure(temp)
            assert result['dBTP']<=-1.0 and -17.2<=result['LUFS']<=-16.25,result
            temp.replace(file);print(file.name,result,len(mix)/SR,flush=True)
def sum_buses(track='recorded',voice=0.,effects=0.,music=0.):
    out=np.zeros((SR*236,2),'f')
    for stem,trim in [('effects',effects),('music',music),(track,voice)]:
        if stem=='none':continue
        x=decode(STEMS/(stem+'.flac'))
        if x.shape!=out.shape:raise ValueError('Bus length mismatch: '+stem)
        if not np.isfinite(trim) or trim>24:raise ValueError('Invalid gain in dB')
        out+=x*float(ratio(trim))
    return out
if __name__=='__main__':
    a=argparse.ArgumentParser(description='Reprint Half a Step from the archived stereo buses. Fader trims in dB.')
    a.add_argument('--track',choices=['recorded','dialogue','none'],default='recorded')
    for ctrl in ['voice','effects','music']:a.add_argument('--'+ctrl,type=float,default=0.)
    a.add_argument('--out',type=Path,default=BASE/'remix')
    args=a.parse_args()
    mix=sum_buses(args.track,args.voice,args.effects,args.music)
    publish(mix,args.out,'HalfStep_Remix','半步 · 分轨重混',both=True)
