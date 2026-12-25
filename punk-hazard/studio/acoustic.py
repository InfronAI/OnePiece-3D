"""Perform the score with CC0 samples from VSCO 2 CE.
Supply a local directory of hash-named WAVs or pass --fetch to cache missing ones.
No recording, audio device, network service account or other model is involved.
"""
import re,json,sys,warnings,hashlib
from urllib.parse import quote
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from scipy.io.wavfile import WavFileWarning
from desk import *
from lines import TMP,OUT,TOTAL
from overture import compose,midi,meter
warnings.filterwarnings('ignore',category=WavFileWarning)
INFO=json.loads((ROOT/'studio/samples.json').read_text())
LIB=INFO['map']
CACHE=Path(os.environ.get('VSCO_DIR',TMP/'takes'))
CODES=['vc','hn','vn','va','ha','cb','tb','bass','timp','sn','pf','ob','piz',None,'cl','vls']
positions=[-.32,-.22,-.58,.39,.36,.15,.34,-.06,.11,.27,-.04,.016,.47,-.36,.23,.68]
# Transfer levels are RMS at velocity 80, before the submix.
distance=np.array([-34.2,-32.9,-35.0,-36.6,-32.4,-33.4,-34.7,-37.7,-35.3,-39.7,-29.2,
                    -31.4,-36.9,-36.3,-33.7,-37.3])
def asset(it):
    return CACHE/(it['sha']+'.wav')
def verify(it):
    f=asset(it)
    if not f.is_file() or f.stat().st_size!=it['size']:return False
    h=hashlib.sha1(('blob %d\0'%it['size']).encode())
    with f.open('rb') as buf:
        for b in iter(lambda:buf.read(65536),b''):h.update(b)
    return h.hexdigest()==it['sha']
def receive(it):
    if verify(it):return
    url='https://raw.githubusercontent.com/sgossner/VSCO-2-CE/'+INFO['commit']+'/'+quote(it['path'],safe='/')
    out=asset(it);tmp=out.with_suffix('.download')
    sp.run(['curl','-fLsS','--retry','3','--max-time','120','-o',str(tmp),url],check=True)
    h=hashlib.sha1(('blob %d\0'%it['size']).encode()+tmp.read_bytes()).hexdigest()
    if h!=it['sha']:raise ValueError(it['path'])
    tmp.replace(out)
def acquire():
    CACHE.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(receive,[v for x in LIB.values() for v in x]))
def vel(it):
    g=re.search('_v([1-9])',it['path'])
    return int(g[1]) if g else 1
def choose(code,key,v,salt):
    # Both the key and the articulation are represented in the pinned sample map.
    bank=LIB[code]
    def cost(d):
        u=vel(d)
        target=1 if v<=60 else 3 if v>77 else 2
        if code in ['timp','bass','sn']:target=3 if v<68 else 6
        return abs(d['pitch']-key)*2.1+abs(u-target)*.68
    top=min(map(cost,bank))
    choices=[d for d in bank if cost(d)<=top+.01]
    return choices[salt%len(choices)]
@lru_cache(maxsize=30)
def load(sha):
    it=LOOKUP[sha]
    if not verify(it):raise FileNotFoundError('Missing or modified sample '+it['path']+' (use --fetch to restore the sound bank)')
    x,sr=pcm(asset(it))
    x=x[:sr*6]
    if x.ndim==2:x=x.mean(axis=1)
    x=signal.sosfilt(signal.butter(2,24,'highpass',fs=sr,output='sos'),x).astype('f')
    w=round(sr*.005)
    env=np.sqrt((x[:len(x)//w*w].reshape(-1,w)**2).mean(axis=1))
    anchor=np.flatnonzero(env>=.048*env.max())[0]
    lead=max(0,(anchor-2)*w)
    x=x[lead:]
    ref=np.percentile(env[env>=.085*env.max()],78)
    return (x/max(1.e-7,ref)).astype('f'),sr

LOOKUP={z['sha']:z for group in LIB.values() for z in group}
def perform(notes,duration=TOTAL,stem='ensemble'):
    rng=rand(77112)
    m=Stage(duration)
    variation={}
    audit=[]
    for i,(at,ch,d,key,v) in enumerate(notes):
        code=CODES[ch]
        if ch==0 and d<=.28:code='vcs'
        if ch==2 and d<=.26:code='vns' if key>53 else 'vcs'
        if ch==3 and key<49 and d>.5:code='vc'
        if ch==9 and key!=38:code='cym'
        if code in ('sn','bass','cym'):choice=0
        else:choice=key
        rr=variation.get((code,key),0)
        variation[(code,key)]=rr+1
        it=choose(code,choice,v,rr)
        pitch=it['pitch']
        base=choice-pitch
        if code=='bass':base=(key-45)*.5-3.3
        if code=='sn':base=-.5
        if code=='cym':base=-1.31 if key==57 else -.12
        dev=rng.uniform(-.057,.057) if code not in ('pf','ha') else rng.uniform(-.021,.021)
        x,sr=load(it['sha'])
        short=code in ('vcs','vns','sn','timp','cym','piz','bass','ha','pf')
        q=(sr/SR)*2**((base+dev)/12.)
        end={'piz':.44,'timp':1.14,'sn':.42,'bass':.71,'cym':2.48,'ha':1.37,
             'pf':1.51,'vcs':.29,'vns':.25}.get(code,min(.284,.058+d*.26))
        lead={'vc':.072,'hn':.052,'vn':.085,'va':.091,'vcs':.029,'vns':.028,
               'tb':.057,'cb':.062,'cl':.048,'ob':.065,'vls':.094}.get(code,.013)
        n=min(N(d+end+lead),int((len(x)-1)/q))
        if q>1.065:
            x=signal.sosfilt(signal.butter(5,.94/q,output='sos'),x)
        y=np.interp(np.arange(n)*q,np.arange(len(x)),x).astype('f')
        dur=len(y)/SR
        y=fades(y,.002 if short else .022,min(end,dur*(.62 if short else .46)))
        if not short:
            # A bow breathes across sustained notes rather than sustaining
            # the same volume throughout a copied digital envelope.
            u=np.linspace(0,1,len(y),dtype='f')
            y*=.842+.261*np.sin(u*PI*1.034)-.159*u*u
        amp=distance[ch]+np.log2(max(v,1)/80.)*(7.5 if code in ('ob','pf','vls','cl') else 7.1)
        if code=='cym':amp-=2.57
        y*=float(gain(amp))
        m.put(at-lead,y,p=positions[ch]+rng.uniform(-.038,.038))
        audit.append((round(at,4),code,key,it['path'],base,round(dev,4),v))
    print('Articulations',len(audit),'Max transposition',max(abs(row[4]) for row in audit),flush=True)
    (TMP/('perform.json' if stem=='ensemble' else stem+'-perform.json')).write_text(json.dumps(audit))
    load.cache_clear()
    m.save(TMP/(stem+'.wav'),.011,.83)
    meter(m.arr)
def room(x):
    rng=rand(8853)
    w=tline(2.854)
    y=x*.875
    for c in range(2):
        response=np.zeros(len(w),'f')
        for dt,db0 in zip([.018,.031,.038,.053,.084,.123],[-14,-15.75,-18,-16.47,-20,-23]):
            response[N(dt+rng.uniform(-.004,.004))]=gain(db0)*rng.choice([-1,1])
        for lo,hi,dec,db0 in [(61,590,2.49,-12.0),(668,2970,1.99,-12.79),(3100,10300,1.14,-15.93)]:
            h=noise(rng,w,lo,hi)*smooth((w-.023)/.032)*np.exp(-6.908*w/dec)
            response+=h*(gain(db0)/np.linalg.norm(h))
        source=.528*x[:,c]+.472*x[:,1-c]
        y[:,c]+=signal.oaconvolve(source,response,mode='full')[:len(x)]*.89
    return y
def finish():
    x,_=pcm(TMP/'ensemble.wav')
    y=room(x)
    y=band_eq(y,249,.87,-.98)
    y=band_eq(y,2290,.77,-1.41)
    y=band_eq(y,7700,.97,-1.02)
    # Only the heartbeat and masonry are audible after the break.
    y[N(82.53):N(103.38)]=0
    y[N(82.41):N(82.53)]=fades(y[N(82.41):N(82.53)],0,.12)
    faders(y)
    assert np.isfinite(y).all() and .001<rms(y)<.19
    wavfile.write(TMP/'score.wav',SR,fades(y,.24,.98))
    meter(y)
def faders(y):
    targets=[(0,-2.0),(14.4,-1.5),(20,-1.5),(22.5,0),(32,.37),(39,-1.),(44,-.94),
       (46,0.),(50,0.),(54,.4),(59,0.),(63,-.72),(69,-.88),(72,-.89),(80,-.1),
       (103,.0),(112,.41),(119,.05),(126,-.26),(129,-1.)]
    for i in range(0,len(y),SR*2):
        a=y[i:i+2*SR]
        a*=gain(curve((np.arange(len(a))+i)/SR,*targets)).astype('f')[:,None]
if __name__=='__main__':
    if '--fetch' in sys.argv:acquire()
    if '--finish' not in sys.argv:
        notes=compose()
        midi(notes)
        perform(notes)
    finish()
