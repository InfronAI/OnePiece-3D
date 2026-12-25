"""Assemble a dramatic sound version with existing performances. All in/out boundaries
are hand checked. Do not train, model speakers or synthesize words here.
"""
from castbook import *
from base import HERE, CACHE, OUT
from desk import *
from master import loudness
from voices import adds,splice
from remaster import publish,sum_buses
import json

def read(key,num,a,b,level):
    path=RAW/(f'Ann0{num}.wav')
    if num in ROOMS:
        left=max(t for t in ROOMS[num] if a>=t)
        path=RAW/f'room.{num}-{left}.wav'
        a,b=round(a-left,5),round(b-left,5)
    sr,x=wavfile.read(path,mmap=True)
    assert sr==48000 and x.ndim==1 and len(x)>=N(b)
    raw=x[N(a):N(b)].copy()
    assert len(raw)==N(b-a)
    # A short fade removes cut-edge clicks without touching the consonants.
    take=fades(raw,.011,.035 if key in ('K1','S2','S9') else .052)
    voice=vocal(take,sr,rate=1.,role=key[0],level=level,dark=0.27 if key.startswith('S') else -.036)
    return voice

def give(rows,m):
    for j,(k,num,a,b,t,level,ja,zh) in enumerate(rows):
        v=read(k,num,a,b,level)
        p=(-1 if k[0]=='K' else 1)
        distance=.225
        room=-17.98
        size=1.04
        if 91.7<t<119.7:room,size,distance=-15.75,1.38,.341
        if 144<t<167:room,size,distance=-16.44,1.93,.189
        if 170<t<186:room,size,distance=-21.11,.87,.121
        if 186<t<199:room,size,distance=-16.89,1.84,.342
        if t>207:
            # These are memories of earlier conversations, heard from a different distance.
            room,size,distance=-13.45,1.81,.149
            v=filter_(v,116,6700)
        m.put(t,v,p=distance*p,reflections=(room,size),seed=250+j)
        if level>-19.3:
            m.put(t+.252,filter_(v,210,3700)*float(gain(-22.3)),p=-p*.483)
    return m.arr

def assembled():
    from after import LENGTH,desk_hit
    desk=Stage(LENGTH)
    give(FOREIGN+EFFORTS,desk)
    # Two taps through the common wall, then the same gap at the desk.
    desk_hit(desk,109.334,-.247,-35.01,2)
    desk_hit(desk,109.557,-.275,-35.49,1)
    calls=adds()
    desk.arr[:len(calls)]+=calls
    return desk.arr
def recorded():
    touch=assembled()
    dest=HERE/'dialogue/stems/recorded.flac'
    assert abs(touch).max()<1
    temp=CACHE/'recorded-bus.wav'
    wavfile.write(temp,SR,touch)
    encode(temp,dest,['-map_metadata','-1','-metadata','title=半步 · 原句剪辑 · 人声总轨'])
    return sum_buses()
def print_recording():
    mix=recorded()
    note='Dramatized excerpts from TV sketches, anime and the supplied reference link with new music and foley. Fan recut, not a new recording by the actors.'
    publish(mix,OUT,'HalfStep_Cast','半步 · 原句版',both=True,note=note)
    for name,title,parts in EXCERPTS:
        publish(splice(mix,parts),OUT,'HalfStep_'+name,'半步 · '+title,note=note)
    labels=('JP','Field','After','Action','Ninth','Watch','Cast','Then','Tenth','Port','Cut')
    report={f.name:loudness(f) for f in sorted(OUT.glob('HalfStep_*')) if f.suffix in ('.mp3','.flac') and f.stem.split('_')[1] in labels}
    (HERE/'dialogue/levels.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':print_recording()

