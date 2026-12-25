"""A small close-mic layer shaped from the animation, at 800 samples per frame.
Sources are only the two Strait stems on disk. No network access or TTS.
"""
from pathlib import Path
from dataclasses import dataclass
import csv, json, math, re, subprocess as sp, sys
import numpy as np
from scipy import signal, ndimage

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from mix import limiter
OUT=ROOT/'out'
W=ROOT/'build/v3'
RATE,STEP=48000,800
N=4551*STEP
FF=['ffmpeg','-nostdin','-v','error','-xerror','-y']
def read(path):
    x=sp.check_output([*FF,'-i',path,'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-'])
    assert len(x)==8*N
    return np.frombuffer(x,'<f4').reshape(N,2)

def write(path,x,title):
    assert np.max(abs(x))<1 and x.shape==(N,2)
    temp=W/('work'+path.suffix)
    enc=['-c:a','pcm_s24le'] if path.suffix=='.wav' else ['-c:a','flac','-sample_fmt','s32','-compression_level','8']
    sp.run([*FF,'-f','f32le','-ar','48000','-ac','2','-i','-',
            '-metadata','title=裂海 · '+title,*enc,temp],input=x.astype('<f4').tobytes(),check=True)
    temp.replace(path)
def meter(path):
    data=sp.run(['ffmpeg','-hide_banner','-nostdin','-i',path,'-map','0:a:0',
         '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode().split('Summary:')[-1]
    return {k:float(re.search(r'\b'+label+r':\s+([-0-9.]+)',data)[1])
            for k,label in [('LUFS','I'),('LRA','LRA'),('dBTP','Peak')]}
def a(db):return 10**(db/20)
def db(x):return 20*np.log10(max(float(x),1e-9))
def time(s):return np.arange(int(round(s*RATE)))/RATE
def unit(y):return y/(np.max(np.abs(y))+1e-9)
def band(y,lo,hi,order=2):
    return signal.sosfilt(signal.butter(order,(lo,hi),btype='bandpass',fs=RATE,output='sos'),y,axis=0)
@dataclass
class Mark:
    key:str
    id:int
    f:float
    pan:float
    size:float
    speed:float
def sheet():
    with (ROOT/'action/contacts.csv').open(newline='') as f:
        return [Mark(d['material'],int(d['id']),*[float(d[n]) for n in ('frame','pan','size','speed')])
            for d in csv.DictReader(f)]
def envelope(t,rise,decay):
    return -np.expm1(-t/rise)*np.exp(-t/decay)
def thump(pitch,drop,decay,attack=.0011):
    t=time(decay*6.1)
    tau=.012
    phase=pitch*t+drop*tau*(-np.expm1(-t/tau))
    return unit((np.sin(6.283185*phase)+.291*np.sin(6.283185*(1.767*phase+.08)))*envelope(t,attack,decay))
class Stage:
    def __init__(self):
        self.rng=np.random.default_rng(755103)
        self.x=np.zeros((N,2),'f')
        self.m=sheet()
        assert len(self.m)==138
        self.events=0
    def mark(self,name,i=0):return next(m for m in self.m if m.key==name and m.id==i)
    def put(self,f,y,gain,p=0,move=None):
        # Positive pan is image right. Delay the far ear by up to 0.34 ms.
        k=int(round(f*STEP))
        y=unit(y)*a(gain)
        if move is None:balance=np.clip(p,-.94,.94)
        else:balance=np.linspace(p,move,len(y)).clip(-.94,.94)
        for i,side in enumerate((-1,1)):
            s=k+round(.00034*RATE*max(0,-p*side))
            self.x[s:s+len(y),i]+=y*np.sqrt(.5+.47*balance*side)
        self.events+=1
    def noise(self,t,lo,hi):return band(self.rng.normal(size=len(t)),lo,hi)
    def snap(self,f,p,gain,lo=910,hi=6100,d=.014):
        t=time(d*6.4)
        noise=self.noise(t,lo,hi)
        self.put(f,noise*envelope(t,.00031,d),gain,p)
    def whip(self,from_,to,left,right,gain,centre=1060):
        # Doppler shift, with a dry fabric twist on the late side.
        t=time((to-from_)/60)
        u=t/(t[-1]+1./RATE)
        amp=np.sin(np.pi*u)**1.38*np.exp(-6.5*(u-.745)**2)
        high=unit(self.noise(t,centre*1.02,centre*3.04))
        mid=unit(self.noise(t,centre*.41,centre*1.26))
        low=unit(self.noise(t,centre*.09,centre*.495))
        wet=(.69*(1-u)*high+.45*mid+.89*low*u)*amp
        self.put(from_,wet,gain,left,right)
        self.snap(from_+(to-from_)*.774,.3*left+.7*right,gain-5,1740,7060,.009)
    def grain(self,f,p,gain,base=1240,d=.023):
        # Inharmonic flexural modes of a piece striking on an edge.
        t=time(6.5*d)
        y=np.zeros(len(t))
        for ratio,w in [(1.,1.),(1.58,.53),(2.46,.37),(3.79,.21),(5.561,.115)]:
            pitch=base*ratio*self.rng.uniform(.978,1.028)
            if pitch>13800:continue
            phi=2*np.pi*pitch*(t+.000211*np.exp(-t/.012))
            y+=w*np.sin(phi)*envelope(t,.00021,d/math.sqrt(ratio))
        y+=.247*unit(self.noise(t,2340,11500))*np.exp(-t/.005)
        self.put(f,y,gain,p)
    def crack(self,m,gain,low=71,material='stone'):
        f,p=m.f,m.pan
        self.put(f,thump(low,159,.059),gain,p)
        self.snap(f,p,gain+.3,290,2270,.013)
        self.snap(f+.063,p,gain-1.6,2140,7770,.006)
        wet=material=='ice'
        if material=='body':
            self.snap(f+.36,p,gain-2.3,114,1301,.029)
            self.grain(f+.277,p,gain-8,633,.016)
            return
        self.grain(f+.2,p,gain-4.4,731 if wet else 421,.031 if wet else .016)
        for i in range(8 if wet else 14):
            dist=self.rng.uniform(0,1)
            pos=np.clip(p+self.rng.uniform(-.63,.63)*dist,-.96,.96)
            when=f+.39+16.3*dist**1.61
            if wet or i%3==2:
                self.grain(when,pos,gain-10.1-dist*9.8,self.rng.uniform(1303,4261)*(1 if wet else .5),.008+.011*dist)
            self.snap(when,pos,gain-11.-7.2*dist,1210,7210,.0036+.0083*dist)
    def cloth(self,f,p,gain,scale=1.):
        t=time(.161*scale)
        u=t/t[-1]
        twist=np.cumsum(152.-73.*u+23*np.sin(13*u))/RATE
        noise=self.noise(t,616,5130)
        y=np.sin(np.pi*u)**1.82*(.53+.47*np.sin(2*np.pi*twist)**4)
        self.put(f,y*noise,gain,p)
        self.put(f+.18,y*np.sin(2*np.pi*twist*2.4),gain-7,p)
    def shards(self):
        for name,lev in [('firstIce',-35.6),('secondIce',-35.2)]:
            cells=[m for m in self.m if m.key==name]
            assert len(cells)==58
            for m in cells:
                # The release is not quantised to a whole frame. Larger chunks
                # ring lower for longer. Size is a volume-equivalent edge length.
                pitch=np.clip(262./m.size,690,4630)
                weight=(m.size/.17)**.58*(m.speed/4.)**.45
                self.grain(m.f,m.pan,lev+db(weight),pitch,.016+.257*m.size)
                if m.id%3!=2:continue
                p=np.clip(m.pan*2.9,-.96,.96)
                delay=self.rng.uniform(3.,22.)+10*m.size
                self.grain(m.f+delay,p,lev-.3+db(weight),pitch*.768,.024)
                self.snap(m.f+delay+.36,p,lev-1,2470,7890,.0049)

    def build(self):
        # The quiet first squeeze, a brittle reply, and the second pull.
        self.cloth(26.7,-.15,-17.5,.95)
        self.crack(self.mark('clasp'),-17.9,112,'body')
        for f,sign in [(38,1),(76,-1)]:
            self.cloth(f,sign*.27,-20.0,1.49)
            for i in range(11):
                u=i/10
                p=sign*(.53-1.17*u)
                self.snap(f+u*12,p,-29-1.3*u,971,7230,.008)
                self.grain(f+u*12,p,-33+5*u,1230+1574*u,.042)
        self.whip(117,132,-.37,.27,-20.6,821)
        self.snap(128,.12,-17.7,1040,8240,.037)
        self.whip(530,546,-.84,.32,-23.1,671)
        self.cloth(592,-.34,-21.3,1.3)
        self.whip(603,625,-.86,.33,-15.5,1160)
        self.crack(self.mark('collar'),-11.7,69,'body')
        self.whip(624,643,-.01,.93,-20,771)
        self.cloth(644,.73,-20.2)
        self.crack(self.mark('ledge',0),-15.7,91)
        self.crack(self.mark('ledge',1),-17.8,134)
        self.crack(self.mark('brace'),-12.6,78)
        self.cloth(673,.33,-20.5,1.71)
        self.whip(1486,1499,.78,-.09,-17.3)
        self.crack(self.mark('catch'),-14.2,96,'body')
        self.snap(1499,.23,-20.1,2480,10930,.072)
        self.cloth(1506,-.16,-21.7,1.481)
        self.whip(1523.3,1539,-.88,.36,-16.1,901)
        self.crack(self.mark('belt'),-11.7,61,'body')
        self.grain(1537.1,.23,-17.9,1147,.046)
        self.crack(self.mark('freeze'),-18.1,123,'ice')
        self.whip(2189,2206,.62,-.01,-20,844)
        for i in [0,1]:
            m=self.mark('break',i)
            self.crack(m,-15.6+i,111-i*24,'ice')
            self.whip(m.f-.27,m.f+15,.37,-.76,-20.8,1471)
        self.shards()
        self.crack(self.mark('shelf'),-16.5,121,'ice')
        self.whip(2356,2372,-.49,.86,-22,798)
        self.crack(self.mark('set'),-18.6,97)
        self.cloth(2383,.45,-22.8,1.6)
        self.whip(2415,2436,.81,-.55,-18.9,628)
        for i in range(6):
            m=self.mark('run',i)
            self.cloth(m.f-5.3,m.pan,-28.8+i*.69,.56)
            self.put(m.f,thump(112-i*4,129,.032),-18.2+i*.51,m.pan)
            self.snap(m.f,m.pan,-19.7+i*.57,631,4540,.022)
            self.grain(m.f+.33,m.pan,-26.8+i*.73,1314+i*36,.014)
        m=self.mark('cast')
        self.whip(m.f-11,m.f+3,-.72,.48,-19.7,1431)
        self.whip(2850,2874,-.83,.36,-22.6,2390)
        self.crack(self.mark('spear'),-15.2,97,'ice')
        self.whip(2893,2918,.03,.56,-18.7,781)
        self.cloth(2930,.23,-21.7,1.16)
        self.whip(2952,2970,.79,-.22,-20.5,801)
        self.crack(self.mark('glove'),-14.3,97,'ice')
        self.crack(self.mark('wall'),-14.1,57)
        self.snap(3017,-.31,-19.4,381,4420,.094)
        self.whip(3316,3346,-.39,.78,-20.8,693)
        self.whip(3406,3429,-.88,.85,-18.9,477)
        self.whip(4087,4108,.69,-.42,-23.5,370)
        # Short, asymmetric first reflections from either bank of the pass.
        dry=band(self.x,47,13100).astype('f')
        wet=dry.copy()
        taps=band(dry,216,5230).astype('f')
        for offset,g,lr in [(.0334,-17,0),(.0568,-19,1),(.0961,-22,1),(.1321,-26,0),(.185,-30,1)]:
            k=int(offset*RATE)
            wet[k:]+=a(g)*taps[:-k,::-1 if lr else 1]
        return limiter(wet,.733)
def master(level=0):
    W.mkdir(parents=True,exist_ok=True)
    (OUT/'audio').mkdir(parents=True,exist_ok=True)
    stage=Stage()
    skin=stage.build()*a(level)
    # Keep the voice isolated when shaping transients. Use a common gain
    # envelope for left and right. Preserve all time outside the changes.
    jp=read(OUT/'Strait_JP_v2.wav')
    actions=read(OUT/'strait.wav')
    speaking=read(OUT/'audio/Strait_v2_Cast.flac')
    env=lambda x:np.sqrt(np.mean(x.reshape(-1,400,2)**2,axis=(1,2)))
    ride=lambda x:np.interp(np.arange(N)/400-.5,np.arange(len(x)),x).astype('f')[:,None]
    voice=ndimage.gaussian_filter1d(ndimage.maximum_filter1d(env(speaking),8),2.9)
    automation=ride(np.minimum(1,voice*8.6))
    pulse=ndimage.gaussian_filter1d(ndimage.maximum_filter1d(env(skin),7),2.8)
    room=ride(np.minimum(1,pulse*15.7))
    # Make up to 1.6 dB of room for the detail layer. Existing speech
    # receives a much smaller adjustment, at most .43 dB.
    dub=jp*(1-.169*room*(1-.73*automation))+skin*(1-.189*automation)
    score=actions*(1-.173*room)+skin
    dub=limiter(dub,.816)
    score=limiter(score,.817)
    outputs=[('accent','audio/Strait_v3_Foley.flac',skin,'近景拟音'),
             ('score','audio/Strait_v3_ME.flac',score,'音乐与音效'),
             ('jp','Strait_JP_v3.wav',dub,'动作版日语混音')]
    data={'rate':RATE,'frames':4551,'samples':N,'per_frame':STEP,'gain_db':level,
          'mechanical_marks':len(stage.m),'layers':stage.events}
    for name,path,x,title in outputs:
        dest=OUT/path
        write(dest,x,title)
        data[name]=meter(dest)
        print(name,data[name],flush=True)
    stats={}
    for start,stop,key in [(25,101,'grasp'),(604,686,'collar'),(1488,1576,'counter'),
                           (2190,2281,'ice'),(2762,2825,'chase'),(2871,3009,'wall')]:
        window=slice(start*STEP,stop*STEP)
        rms=lambda x:db(np.sqrt(np.mean(x[window]**2)))
        stats[key]={'v2':round(rms(jp),2),'v3':round(rms(dub),2),'foley':round(rms(skin),2)}
    print(stage.events,stats,flush=True)
    data['dBFS']=stats
    (W/'accent.json').write_text(json.dumps(data,indent=2)+'\n')
    assert data['jp']['dBTP']<=-1.1 and -15<data['jp']['LUFS']<-13
if __name__=='__main__':master()

