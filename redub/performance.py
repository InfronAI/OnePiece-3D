"""Edit our two new Japanese performances to the frames of the original film Strait."""
import csv,hashlib,json,subprocess as sp,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).parent.resolve()
ROOT=HERE.parent
OUT=ROOT/'out'
WORK=ROOT/'build'/'revoice'
sys.path[:0]=[str(HERE),str(ROOT/'scripts'),str(ROOT/'punk-hazard'/'studio')]
import cast, mix
from desk import SR,N,pcm,gain,Stage,db,norm,rms,band_eq,filter_,wavfile,fades,encode,window_level,vocal
from coloration import grit
from master import limit,loudness
LENGTH=cast.N
FPS=60
SPF=SR//FPS
assert SPF==800 and LENGTH==4551*SPF
NAME='Strait_JP_v2'
MIX=NAME+'.wav'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def entries():
    with (HERE/'session.csv').open(encoding='utf-8') as f:rr=list(csv.DictReader(f))
    known=sorted(cast.sheet()+cast.sheet(efforts=True),key=lambda x:x['first'])
    for r,orig in zip(rr,known,strict=True):
        for k in ('first','end','role','ja','zh'):
            if r[k]!=str(orig.get(k,'')):raise ValueError((r['id'],k))
        for k in ['rate','pan','grit','db']:r[k]=float(r[k])
        for k in ['first','end']:r[k]=int(r[k])
    assert len(rr)==24 and sum(bool(q['ja']) for q in rr)==17
    assert all(a['end']<=b['first'] for a,b in zip(rr,rr[1:]))
    return rr
def takes():
    result={}
    data=json.loads((HERE/'takes.json').read_text())['recordings']
    for name,item in data.items():
        p=HERE/'takes'/(name+'.wav')
        x=cast.recording(p)
        if sha(p)!=item['sha256'] or len(x)!=item['sample_count']:raise ValueError('Inconsistent take '+name)
        result[name]=x
    return result
def match(r,tape):
    intervals=[]
    for pair in r['ranges'].split():
        i,j=(round(24000*float(q)) for q in pair.split('-'))
        if not 0<=i<j<=len(tape):raise ValueError('Cut outside recording '+r['id'])
        intervals.append(cast.fade(tape[i:j],110,300))
    actor='K' if r['role']=='ice' else 'S'
    x=vocal(np.concatenate(intervals),24000,r['rate'],actor,-18,.52 if actor=='S' else 0.)
    if r['ja']:x=.76*x+.24*np.tanh(x*2.2)*.62
    if r['grit']:x=grit(x,r['grit'])
    # Extra consonant definition to carry over surf and a full string section.
    if r['ja']:
        x=band_eq(x,1830,.87,2.9 if actor=='K' else 2.0)
        x=band_eq(x,3530,1.1,1.2 if actor=='K' else .55)
        x=band_eq(x,178,1.1,-.53 if actor=='S' else -.72)
    # Keep consonants intact. Leave a natural rest when a short attack needs no stretching.
    n=SPF*(r['end']-r['first'])
    ratio=len(x)/n
    speed=max(ratio,.931)
    if not .75<=ratio<=1.4:raise ValueError((r['id'],ratio))
    if speed>1.012 or speed<.975:
        z=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-f','f32le','-ar',str(SR),'-ac','1',
           '-i','pipe:0','-af',f'atempo={speed:.9f}','-f','f32le','pipe:1'],input=x.astype('<f4').tobytes())
        x=np.frombuffer(z,'<f4')
    if len(x)>n+N(.037):raise ValueError('Overshot timing '+r['id'])
    lead=min(max(0,(n-len(x))//3),N(.058))
    x=fades(x[:n-lead],.004,.018)
    x=np.pad(x,(lead,n-lead-len(x)))
    power=window_level(x)
    active=power[power>.17*power.max()]
    s=float(gain(r['db']))/max(.0001,float(np.sqrt(np.mean(active**2))))
    x*=s
    if r.get('ride'):
        t,g=zip(*(tuple(map(float,e.split(':'))) for e in r['ride'].split()))
        x*=gain(np.interp(np.arange(n)/n,t,g)).astype('f')
    return x.astype('f')
def stems(rows):
    raw=takes()
    buses={who:Stage(LENGTH/SR) for who in ['ice','fire']}
    close=np.zeros((LENGTH,2),'f')
    scratch=[]
    for r in rows:
        x=match(r,raw[r['recording']])
        who,pan,key=r['role'],r['pan'],r['id']
        quiet=not r['ja']
        at=r['first']/60
        bus=buses[who]
        # Walls are wider around the two long-range exchanges, near-dry on reaction closeups.
        wide=key in ('L02','L03','L07','L08','L13','L14','L15','L17')
        slap,rt=((-14.7,1.69) if wide else (-19.8,.87)) if not quiet else (-20.6,.61)
        if key in ('L09','L16'):slap,rt=-23.5,.55
        bus.put(at,x,p=pan,reflections=(slap,rt),seed=411 if who=='ice' else 519)
        if wide:
            across=filter_(x,170,3430)
            bus.put(at+.156,across*.064,p=-pan*2)
            bus.put(at+.246,across*-.033,p=pan*2)
        mix.add(close,at,x,pan)
        if r['ja']:scratch.extend([x,np.zeros(N(.245),'f')])
        print(key,r['role'],'%.3f'%at,'%.3f'%(len(x)/SR),'%.2f'%db(rms(x)),r['ja'],flush=True)
    wavfile.write(WORK/'close.wav',SR,close)
    wavfile.write(WORK/'lines.wav',SR,np.concatenate(scratch))
    return {k:v.arr for k,v in buses.items()}
def master(rows):
    WORK.mkdir(parents=True,exist_ok=True)
    tracks=stems(rows)
    v=tracks['ice']+tracks['fire']
    # Use the same attenuation on both character stems so they still add to the cast bus.
    peaks=np.maximum(np.maximum(np.max(abs(tracks['ice']),axis=1),np.max(abs(tracks['fire']),axis=1)),
                     np.max(abs(v),axis=1))
    peak_pair=np.column_stack((peaks,np.ones(len(peaks),'f')*.25))
    safety=mix.limiter(peak_pair,.788)[:,1:2]*4.
    tracks={k:x*safety for k,x in tracks.items()}
    stem=tracks['ice']+tracks['fire']
    music=mix.read(OUT/'strait.wav')
    # Temper the central effects bus during a line, preserving the original frame-indexed rides.
    y=cast.dub(music,stem,gain_db=.62)
    for label,array in [('Ice',tracks['ice']),('Fire',tracks['fire']),('Cast',stem),('Master',y)]:
        name=WORK/(label+'.wav')
        wavfile.write(name,SR,array)
        if label=='Master':
            final=WORK/MIX
            encode(name,final,['-metadata','title=裂海 · 新版日语混音'])
            print(label,loudness(final),flush=True)
        else:
            if np.max(np.abs(array))>=1:raise ValueError('Loud stem '+label)
            encode(name,WORK/('Strait_v2_'+label+'.flac'))
    print('Peak before / after gain control',*[round(float(db(np.max(abs(x)))),2) for x in (v,stem)],flush=True)
    return y
if __name__=='__main__':master(entries())
