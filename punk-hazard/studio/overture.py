"""Original chamber-orchestra cues for The Tenth Day.
All placement is in seconds. A 960 PPQ MIDI type 1 carries a tempo map and
named cue markers. Run acoustic.py to perform a new edit.
"""
from desk import *
from lines import TMP,TOTAL,OUT
import struct
from pathlib import Path

# name, GM program (zero based), gain and pan
parts=[
    ('Cellos',42,93,44),('Horns',60,82,54),('Violins',48,83,37),
    ('Violas',49,78,88),('Harp',46,82,74),('Bass',43,96,59),
    ('Trombones',57,67,82),('Tenor drum',116,97,57),('Timpani',47,83,64),
    ('Kit',0,76,65),('Piano',0,84,64),('Cor anglais',69,74,70),
    ('Pizzicato',45,85,94),('Flute',73,64,37),('Clarinet',71,72,53),('Second violins',40,61,94)
]
# The three pitches in the harbour whistle recur as a question.
harm={
 'a':(33,40,45,48,52,57,59,60,64,69),
 'a5':(33,40,45,52,57,59,64,69,71,76),
 'f':(29,36,41,45,48,52,57,60,64,69),
 'd':(38,45,50,53,57,60,64,65,69,72),
 'b':(34,41,46,50,53,57,62,65,69,74),
 'c':(36,43,48,52,55,57,60,62,67,72),
 'g':(31,38,43,47,50,55,57,59,62,67),
 'e':(28,35,40,47,52,56,59,62,64,68),
 'es':(28,35,40,45,47,52,57,59,64,69),
 'h':(35,41,47,50,53,57,62,65,69,74),
 'l':(30,37,42,45,50,54,57,62,64,69),
}
marks=[(0,'Wharf'),(14.5,'The question'),(22.5,'Iron'),(32.,'A frozen bay'),
       (39.5,'Mortars'),(45.5,'Seawall'),(55.71875,'Across the water'),
       (63.21875,'Flight'),(70.71875,'Return'),(82.52,'Break'),(103.8,'All aboard'),
       (118.2,'Two kinds of step')]
tempo=[(0.,500000),(55.71875,468750),(70.71875,750000),(103.71875,900000)]
def compose():
    rng=rand(121914)
    n=[]
    def add(i,t,d,k,v,air=.0078):
        if k<=0:return
        t=round(t+rng.uniform(-air,air),6)
        v=int(np.clip(round(v+rng.uniform(-2.2,2.2)),1,121))
        if t<0 or t+d>=TOTAL:raise ValueError((t,d))
        n.append((t,i,d,k,v))
    def chord(i,t,d,keys,v,strum=.009):
        for j,k in enumerate(keys):add(i,t+j*strum,d,k,v-1.3*j)
    def phrase(i,t,sp,pitches,v):
        for ev in pitches:
            p,d,k=ev[:3]
            add(i,t+p*sp,d*sp,k,v+(ev[3] if len(ev)>3 else 0))
    # Incomplete memory of the coda. Stays far behind the exchange on shore.
    chord(3,14.504,3.55,[45,52,59],37)
    add(0,15.84,2.309,45,42)
    phrase(4,15.24,.52,[(0,2.9,64),(.78,2.58,59),(2,2.12,62)],35)
    chord(3,17.933,3.67,[41,48,52,59],45)
    add(5,18.244,3.331,33,53)
    phrase(0,18.26,.5,[(0,1.27,45),(1.5,1.9,48),(3.5,1.46,47),(5,1.76,40)],55)
    for k,v in enumerate([22,35,46,58,74,83]):
        add(8,21.437+.16*k,.122,45,v)
    # 120 BPM. The alternating 3+3+2 stroke is passed from cello to
    # plucked string. There is a full beat missing just before the reply.
    blocks=['a','f','d','e','a','a5','g','f','d','b','es']
    for bar,key in enumerate(blocks):
        t=22.5+2*bar
        h=harm[key]
        v=[87,69,101,86,83,90,61,68,77,95,82][bar]
        if bar in (0,1,2,3,4,6,7,8,9):
            for j in range(8):
                if (bar,j) in [(3,6),(3,7),(6,1),(6,5),(6,7),(8,2),(8,3)]:continue
                idx=[2,3,4,1,2,4,3,1][j]
                add(0,t+.25*j,.19 if j not in (0,3) else .218,h[idx],v*(1 if j in [0,3,6] else .67))
                if j in (0,3,6):add(12,t+.25*j+.025,.203,h[2]+12,v*.84)
                if bar>=7 and j not in (0,3,6):
                    add(2,t+.25*j,.162,h[4+j%3],v*.67)
        add(5,t,1.386 if bar!=10 else 1.12,h[0],v*.9)
        if bar in (0,2,5,8,9):
            add(5,t+1.482,.357,h[1],v*.85)
            chord(6,t,.546,[h[2],h[1]],v*.83)
            chord(1,t,.679,[h[3],h[4]],v*.79)
            add(8,t,.531,h[2],v*.89)
        if bar<10:
            for j in (0,3,6):
                if not (bar==6 and j):add(7,t+j*.25,.386,42+(j//3)*3,v*(.87 if not j else .64))
            if bar not in (1,6,7):add(9,t+1.5,.171,38,v*.52)
        if bar in (0,3,5,6,7,8,9,10):
            chord(3,t,1.836 if bar<10 else 1.09,h[4:7],v*.62)
        if bar in (4,8,9):
            for j in range(8):
                add(4,t+.86+j*.129,.981,h[2+j],46+j*3.1)
    # The island opens up on beat 19. Low horns articulate the question.
    phrase(1,31.936,.5,[(0,1.26,52),(1.5,.49,57),(2,1.46,59),(3.5,1.82,60),
            (5.36,1.1,55),(7.04,.818,52)],83)
    phrase(2,32.109,.5,[(0,2.614,69),(2.72,1.565,71),(4.37,2.75,72),(7.28,.64,67)],62)
    phrase(0,33.06,.5,[(0,1.92,45),(2.1,2.81,52)],66)
    phrase(14,35.83,.5,[(0,1.55,64),(1.58,.663,59),(2.4,1.57,62),(4.,1.12,60)],61)
    phrase(1,39.75,.5,[(0,1.,57),(1,1.,60),(2,1.375,62),(3.5,.5,65),(4,1.9,64),(6,1.66,59)],86)
    add(9,39.2,1.,49,56)
    for i in range(12):add(9,41.861+.14*i,.13,38,34+i*3.6)
    chord(2,42.46,1.038,[71,76],67)
    # 1.9 seconds of air across the initial flash of frost.
    for i,key in enumerate(['a','g','f']):
        t=45.5+2*i
        h=harm[key]
        for ch,idx,v in [(3,3,71),(2,7,83),(5,0,94),(0,2,79),(1,4,68)]:
            add(ch,t,1.928 if i!=2 else 2.33,h[idx],v-6*i)
        if i!=2:add(8,t,.522,h[2],93-8*i)
    add(9,45.551,.23,49,74)
    phrase(1,45.5,.5,[(0,1.75,64),(1.75,.75,62),(2.5,1.56,69),(4,1.42,67),(5.5,2.2,62),(8,2.33,60)],83)
    phrase(2,45.565,.5,[(0,3.95,76),(4,2.71,74),(6.83,1.22,71),(8,4.335,69)],61)
    chord(4,49.733,2.536,[53,57,60,64,69,76],54,.105)
    phrase(15,51.47,.76,[(0,1.51,71),(1.57,1.35,69),(3.,1.67,64)],45)
    # The tighter 128 BPM grid lands the fourth bar on the collision.
    pulse=.46875
    start=55.71875
    for i,key in enumerate(['d','f','a','e','a','b','es','e']):
        t=start+4*pulse*i
        h=harm[key]
        v=[72,81,88,95,105,97,89,69][i]
        add(5,t,3.794*pulse,h[0],v)
        for j in range(8):
            if i==7 and j>3:break
            b=t+j*pulse*.5
            key=h[[2,3,4,2,1,2,3,4][j]]
            add(0,b,.165,key,v*(.96 if j in [0,3,4,6] else .65))
            if i in (1,2,3,4,5,6):add(2,b,.184,key+12,v*.66)
            if i in (1,3,4,5) and j in (0,3,4,6):add(3,b,.201,h[6],v*.616)
            if j in (0,3,6):add(7,b,.228,42+2*(j//3),v*(.85 if j==0 else .63))
            if i in (2,3,4,5) and j in (2,6):add(9,b,.2,38,v*.68)
        if i>=3:
            add(8,t,.427,h[2],v)
            chord(6,t,1.04,h[1:3],v*.84)
        if i in (0,1,2):chord(3,t,pulse*3.74,h[4:7],v*.59)
        if i in (1,3,5):chord(1,t,pulse*2.4,h[2:5],v*.75)
    phrase(2,start,pulse,[(0,2.,69),(2.,1.5,72),(3.5,.45,74),(4.,1.43,76),(5.51,.71,72),
         (6.5,1.55,77),(8,1.75,76),(10,1.94,71),(12,2.85,74),(15,.85,68),(16,4.1,69),
         (20.12,1.49,70),(21.61,2.11,65),(24,2.91,64),(27.02,1.22,62)],74)
    phrase(1,start+8*pulse,pulse,[(0,1.22,57),(1.5,.47,59),(2,1.65,60),(4,1.51,64),
         (5.5,.474,62),(6,1.52,59),(8.,3.55,57),(12,3.87,53),(16,2.44,52)],92)
    for i in range(13):add(8,61.47+i*.127,.116,47,38+i*4)
    add(9,63.235,.24,49,93);add(9,66.961,.48,57,67)
    # Iron tightens in the same few pitches, now with a minor second.
    for i,key in enumerate(['a','f','h','es']):
        t=70.71875+3*i
        h=harm[key]
        chord(3,t,2.969,[h[3],h[5]],47+i*4)
        add(5,t,2.96,h[0],65+i*4)
        for j in range(4):
            a=t+.75*j
            if a>=82.24:break
            add(12,a,.29,h[2],59+i*3)
            add(0,a,.51,h[1],61+i*3)
            add(7,a,.33,39,46+i*4.2)
    phrase(2,74.87,.75,[(0,2.18,64),(2.21,2.1,65),(4.32,2.5,66),(6.83,2.99,67)],51)
    phrase(15,78.31,.75,[(0,2.3,67),(2.38,2.95,68)],45)
    for i in range(7):add(8,81.32+i*.166,.119,47,46+i*6.3)
    # Long music rest. The melody returns in an unhurried 4/4. Leave a
    # hole before every answer. The last cadence is a bare open fifth.
    coda=103.71875
    for i,key in enumerate(['a5','f','c','g','d','f','a5']):
        t=coda+3.6*i
        h=harm[key]
        v=[37,42,44,48,51,42,34][i]
        chord(10,t,3.17,[h[1],h[2],h[4]],v,.047)
        if i>0:chord(3,t,3.44,[h[2],h[4],h[6]],v*.94)
        if i>2:add(0,t,3.272,h[2],v+6)
        if i in (4,5):chord(4,t+.089,2.628,h[3:7],v,.226)
    phrase(10,coda+.46,.9,[(0,1.02,64),(1.25,.481,59),(2.,1.6,62),(3.72,1.4,60),(5.48,1.32,57),
       (7.83,1.951,64),(10,.85,62),(11.3,1.45,59),(13.2,2.18,55),
       (15.8,1.25,57),(17.35,.55,60),(18.,1.796,64),(20.,1.42,62),(21.6,1.29,60),
       (23.92,2.8,57)],46)
    phrase(11,117.977,.9,[(0,1.239,69),(1.375,.74,64),(2.156,1.674,67),(4.,2.1,65),
               (6.2,1.49,64),(8,2.203,57)],44)
    phrase(2,118.187,.9,[(0,3.38,69),(3.55,1.151,72),(4.89,2.48,69),(7.83,2.37,64)],38)
    return sorted(n)

PPQ=960
def tick(t,tempo=tempo,total=TOTAL):
    ticks=0.
    for j,(u,mpq) in enumerate(tempo):
        if t<=u:break
        b=min(t,tempo[j+1][0] if j+1<len(tempo) else total)
        ticks+=(b-u)*1.e6*PPQ/mpq
    return round(ticks)
def events(notes,convert,total=TOTAL):
    voices=[[] for part in parts]
    for i,(label,prg,v,p) in enumerate(parts):
        voices[i]+=[(0,192+i,prg,0),(0,176+i,7,v),(0,176+i,10,p),(0,176+i,91,0),(0,176+i,93,0)]
    later={}
    for t,i,d,key,v in reversed(notes):
        on=convert(t)
        off=min(convert(t+d),later.get((i,key),convert(total))-1)
        if off<=on:continue
        voices[i]+=[(on,144+i,key,v),(off,128+i,key,0)]
        later[i,key]=on
    return [sorted(ch,key=lambda e:e[0]) for ch in voices]
def delta(n):
    assert 0<=n<1<<28
    a=[n&127]
    while n>127:
        n>>=7
        a.insert(0,128|(n&127))
    return bytes(a)
def label(k,s):
    v=s.encode('utf-8')
    return bytes([255,k])+delta(len(v))+v
def midi(notes,path=OUT/'Undertow.mid',tempo=tempo,marks=marks,total=TOTAL,name='UNDERTOW / The Tenth Day'):
    def clock(t):return tick(t,tempo,total)
    tracks=[[(0,label(3,name)),(0,b'\xff\x58\x04\x04\x02\x18\x08')]]
    tracks[0].extend((clock(t),bytes([255,81,3])+mpq.to_bytes(3,'big')) for t,mpq in tempo)
    tracks[0].extend((clock(a),label(6,k)) for a,k in marks)
    for i,entry in enumerate(events(notes,clock,total)):
        tr=[(0,label(3,parts[i][0]))]
        for a,s,x,y in entry:tr.append((a,bytes([s,x]) if s>>4==12 else bytes([s,x,y])))
        tracks.append(tr)
    with open(path,'wb') as f:
        f.write(b'MThd'+struct.pack('>IHHH',6,1,len(tracks),PPQ))
        for tr in tracks:
            raw=b''
            prev=0
            for now,msg in sorted(tr,key=lambda e:e[0]):
                raw+=delta(now-prev)+msg;prev=now
            raw+=delta(clock(total)-prev)+b'\xff\x2f\x00'
            f.write(b'MTrk'+len(raw).to_bytes(4,'big')+raw)
def meter(y):
    print('Two-second RMS')
    for i in range(0,math.ceil(len(y)/SR),2):
        a=y[N(i):N(i+2)]
        if np.max(abs(a))<.0000001:continue
        print('%3d:%3d'%(i,round(db(rms(a)))),end=' ')
    print('',flush=True)
if __name__=='__main__':
    cues=compose()
    print('Note count',len(cues),flush=True)
    midi(cues)
