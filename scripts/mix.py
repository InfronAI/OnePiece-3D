"""Stereo post production on a floating-point 48 kHz sample clock."""
from pathlib import Path
import wave
import numpy as np

RATE=48000


def clock(sec):
    return np.arange(round(sec*RATE),dtype=np.float32)/RATE


def rms(audio):
    return float(np.sqrt(np.mean(audio**2)))


def level(audio,db):
    return audio*(10**(db/20)/max(1e-7,rms(audio)))


def write(path,audio):
    if audio.ndim!=2 or audio.shape[1]!=2 or not np.isfinite(audio).all():
        raise ValueError('Need finite stereo data')
    path=Path(path)
    path.parent.mkdir(exist_ok=True,parents=True)
    peak=np.max(abs(audio))
    if peak>=1:raise ValueError(f'{path} peak {peak:.3f} is clipping')
    with wave.open(str(path),'wb') as wav:
        wav.setparams((2,2,RATE,len(audio),'NONE',''))
        wav.writeframes(np.rint(32767*audio).astype('<i2').tobytes())


def read(path):
    with wave.open(str(path),'rb') as wav:
        if (wav.getframerate(),wav.getnchannels(),wav.getsampwidth())!=(RATE,2,2):
            raise ValueError('Use a 48 kHz stereo 16-bit WAV for each stem')
        data=wav.readframes(wav.getnframes())
    return np.frombuffer(data,dtype='<i2').reshape(-1,2).astype('float32')/32767.


def remix(folder,score_db=0.,foley_db=0.):
    score=read(folder/'Strait_score.wav')
    fx=read(folder/'Strait_foley.wav')
    if len(score)!=4551*800 or score.shape!=fx.shape:
        raise ValueError('Each stem must span the full 4551-frame sequence')
    return master(fx*10**(foley_db/20),score*10**(score_db/20))


def add(dest,start,signal,pan=0):
    i=round(RATE*start)
    lo=max(0,i);hi=min(len(dest),i+len(signal))
    if hi<=lo:return
    s=signal[lo-i:hi-i]
    if s.ndim==1:
        k=np.clip((pan+1)*.5,.001,.999)
        if np.ndim(k):k=k[lo-i:hi-i]
        dest[lo:hi,0]+=s*np.sqrt(1.-k)
        dest[lo:hi,1]+=s*np.sqrt(k)
    else:
        dest[lo:hi]+=s


def filter_bank(audio,impulse):
    """Overlap-add convolution. No tail wraps back to the first frame."""
    length=1<<(max(13,int(len(impulse)*2-1).bit_length()))
    block=length-len(impulse)+1
    wet=np.zeros_like(audio)
    transfer=np.fft.rfft(impulse,n=length,axis=0)
    if impulse.ndim==1:transfer=transfer[:,None]
    for n in range(0,len(audio),block):
        source=np.fft.rfft(audio[n:n+block],n=length,axis=0)
        chunk=np.fft.irfft(source*transfer,n=length,axis=0)
        count=min(length,len(audio)-n)
        wet[n:n+count]+=chunk[:count]
    return wet


def eq(audio,points,order=2048):
    """Broad shelves and bells as one compensated linear-phase FIR."""
    freq=np.fft.rfftfreq(order,1/RATE)
    f,db=zip(*points)
    curve=np.interp(np.log2(freq+.01),np.log2(np.array(f)+.01),db)
    h=np.fft.fftshift(np.fft.irfft(10**(curve/20.),n=order))*np.hanning(order)
    return filter_bank(np.pad(audio,((0,order//2),(0,0))),h)[order//2:]


def space(stereo,decay=1.9,early=.027,seed=40):
    rng=np.random.default_rng(seed)
    ir=clock(decay*.94+early)
    # A decorrelated late field, with earlier extinction of high frequencies.
    noise=rng.standard_normal((len(ir),2),dtype=np.float32)
    env=np.exp(-6.89*ir/decay)*(1.-np.exp(-110*np.maximum(0,ir-early)))
    damped=(noise+np.roll(noise,1,axis=0)+np.roll(noise,2,axis=0)+np.roll(noise,3,axis=0))*.5
    response=(noise*np.exp(-11*ir[:,None])*.49+damped)*env[:,None]
    response/=np.sqrt(np.sum(response**2,axis=0))
    for dt,pan,v in [(.004,.71,.21),(.018,-.51,.19),(.039,.25,-.15),(.052,-.61,.124)]:
        response[round((early+dt)*RATE)]+=np.array([1-pan,1+pan])*v
    field=filter_bank(stereo*.86+stereo[:,::-1]*.14,response)
    return eq(field,[(10,-28),(90,-13),(260,-2),(1900,0),(4600,-4),(12500,-17),(20000,-34)])


def line(n,cues):
    t,value=zip(*cues)
    return np.interp(np.arange(n)/RATE,t,value).astype('float32')


def envelope(stereo,window=.012,mode='rms'):
    step=round(window*RATE)
    n=len(stereo)
    k=(-n)%step
    blocks=np.pad(stereo,((0,k),(0,0))).reshape(-1,step*2)
    values=abs(blocks).max(axis=1) if mode=='peak' else np.sqrt((blocks**2).mean(axis=1))
    return step,values


def smooth_gain(n,step,controls):
    return np.interp(np.arange(n),step*(np.arange(len(controls))+.5),controls).astype('float32')


def compressor(audio,threshold=-18,ratio=2.4,attack=.012,release=.21):
    step,power=envelope(audio,.005)
    over=np.maximum(0,20*np.log10(power+1e-6)-threshold)
    gain=10**(-over*(1-1/ratio)/20)
    a,b=np.exp(-step/(RATE*np.array([attack,release])))
    w=1.
    for i,g in enumerate(gain):
        speed=a if g<w else b
        w=w*speed+g*(1-speed)
        gain[i]=w
    return audio*smooth_gain(len(audio),step,gain)[:,None]


def limiter(x,ceiling=.867):
    # Two 4 ms blocks of lookahead and a linked release. Control is
    # flat on the block containing each large peak, including its edges.
    step,p=envelope(x,.004,'peak')
    peaks=np.pad(p,(1,2),mode='edge')
    near=np.maximum.reduce([peaks[i:i+len(p)] for i in range(4)])
    target=np.minimum(1.,ceiling/np.maximum(near,1e-7))
    coef=1-np.exp(-.004/.087)
    hold=1.
    for i,v in enumerate(target):
        hold=min(v,hold+coef*(1-hold))
        target[i]=hold
    return x*smooth_gain(len(x),step,target)[:,None]


def master(foley,music=None):
    if music is None:
        dry=eq(foley,[(5,-40),(25,-7),(54,1.8),(230,-.7),(1600,.2),(3600,.8),(8800,2),(20000,-3)])
        return limiter(level(compressor(dry,-19),-18.35),.849)
    # A short, local reduction of the score when a transient hits the FX bus.
    step,power=envelope(foley,.008)
    duck=np.clip((power-.105)*1.48,0.,.45)
    running=0.
    for i,a in enumerate(duck):
        running=max(float(a),running*.924)
        duck[i]=running
    score=music*(1-smooth_gain(len(foley),step,duck)[:,None])
    out=score+foley
    out=eq(out,[(5,-48),(19,-15),(30,-1.3),(48,5.1),(74,4.5),(95,-3.34),(139,-4.55),(244,-3.81),
                (450,-1.64),(750,-1.15),(1610,.85),(3100,.63),(4890,-1.69),(8970,-1.6),
                (14800,-2.6),(19800,-4.31),(21700,-9)])
    out=compressor(out,-17.4,2.05,.013,.161)
    t=clock(len(out)/RATE)
    macro=line(len(out),[(0,1.08),(3,1.02),(7.6,.85),(8.95,.83),(9.31,1.16),(13,1.22),
                       (19.8,1.125),(24,1.11),(26.14,1.06),(27.5,.95),(30,.935),(36,.90),(38.44,.86),
                       (40,1.02),(41.42,1.03),(42.5,1.02),(45.1,1.12),(55.3,1.13),(59.8,1.055),
                       (62.1,.91),(63.51,.74),(65,.77),(69.5,.82),(71.5,.80),(71.90,.46),(72.3,.425),
                       (73.,.49),(74.3,.685),(75.48,1.01),(75.85,.93)])
    out*=macro[:,None]
    # An air pocket as the lens enters the ice tunnel. Close the upper
    # frequencies before the level drops, reopen them as the wall curves.
    lo,hi=round(42.6*RATE),round(44.55*RATE)
    dry=out[lo:hi]
    filtered=eq(dry,[(80,0),(490,-.3),(1500,-3),(4200,-9),(9100,-16),(20000,-22)])
    wall=line(hi-lo,[(0,0),(.32,0),(.49,.83),(.66,.94),(.92,.7),(1.46,.39),(1.63,0)])
    dry+=(filtered-dry)*wall[:,None]
    # Ride the phrase endings in dB. The two channels share one envelope.
    cues=[(0,0),(4.4,0),(5.4,.65),(6.5,.05),(9.44,.13),(10.6,-.75),(11.5,-.62),
          (12.4,.18),(13.98,-.33),(15.47,-.61),(16.74,.33),(18.83,-.45),
          (20.56,.97),(22.4,.56),(24.3,0),(26.6,0),(27.6,.68),(29.7,-.34),
          (31.8,.19),(33.42,-.52),(34.75,0),(37.9,-.18),(39.7,.78),(40.71,.66),
          (41.24,-.46),(41.64,-1.02),(42.3,.3),(42.88,.07),(43.05,-3.85),
          (43.17,-8.9),(43.27,-8.4),(43.46,-3.95),(43.69,-2.82),(44.05,-1.81),
          (44.26,.65),(45.2,0),(47.1,-.45),(49.05,-.08),(51.7,-.45),
          (53.66,.19),(54.77,-.35),(57.4,.19),(59.23,-.5),(61.28,-.1),
          (62.37,.4),(63.61,-.1),(65.22,-.49),(66.34,.31),(67.53,-.79),
          (69.24,-.18),(70.78,-.32),(71.25,1.62),(71.62,2.79),(71.86,1.25),
          (72.04,-1.47),(72.23,-.25),(72.6,-1.09),(73.15,-.63),(73.72,.63),
          (74.56,.35),(75.37,.73),(75.85,0.)]
    out*=np.exp2(line(len(out),cues)/6.0206)[:,None]
    out*=np.minimum(1,t/.008)[:,None]
    out*=np.clip((len(t)/RATE-t)/.31,0,1)[:,None]
    # Very soft analogue saturation before the final linked limiter.
    out=1.19*np.tanh(level(out,-15.62)/1.19)
    return limiter(out,.798)
