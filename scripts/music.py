"""Original score for Strait. Timing is musical, production cues are in video frames."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import math
import struct
import subprocess as sp
import tempfile
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
RATE=48000
PPQ=960
# The bright tutti arrives at frame 557. A half-bar turn and a pickup
# carry the next tutti into the anticipation of the large fist impact.
BEAT=(2483-557)/(60*58.5)
FIRST=557/60-16*BEAT
DURATION=4551/60
PARTS=[
    ('Celli',42,84,42),
    ('Horns',60,94,46),
    ('Violins',48,82,91),
    ('Violas',49,76,32),
    ('Concert harp',46,84,84),
    ('Trombones',57,77,76),
    ('Wordless choir',52,55,62),
    ('Bells',14,63,96),
    ('Pizzicato',45,92,68),
    ('Percussion',0,82,64),
    ('Timpani',47,81,40),
    ('Oboe',68,61,74),
    ('Bass pulse',38,75,64),
    ('Taiko',116,85,57),
    ('Violin answer',40,64,39),
    ('Contrabass',43,78,67)]
# MIDI programs are zero-based. The union of these parts and the separately
# synthesised bass and drum layers is also available as an editable MIDI score.
CHORDS={
    'Dm':(38,45,50,53,57,62,64,69,74),'D5':(38,45,50,57,62,64,69,74,81),
    'Bb':(34,41,46,50,53,57,62,65,69),'F':(41,48,53,57,60,65,67,72,77),
    'C':(36,43,48,52,55,60,62,67,72),'Gm':(31,38,43,46,50,55,57,62,67),
    'A':(33,40,45,49,52,57,61,64,69),'Eb':(39,46,51,55,58,63,65,70,75),
    'Am':(33,40,45,48,52,57,60,64,69),
}
SECTIONS=[
    (0,'Overture','Dm Bb Gm A'),
    (16,'Firefall','Dm Bb C Gm Dm F Bb A'),
    (48,'Under the shelf','Gm Bb Dm C Bb A'),
    (74.5,'Countercurrent','Dm C Bb Gm Dm F Gm A Dm Eb'),
    (114.5,'Surge','Bb C Dm A')]
# Attacks are in quarter-note beats. The main call is repeated with
# changed register, rhythm, cadence and instrumentation across the film.
CALL=[
 [(0,.64,69),(.75,.23,67),(1,1.1,74),(2.25,.31,76),(2.75,.73,77),(3.5,.4,76)],
 [(0,1.42,74),(1.5,.39,69),(2,.72,70),(2.75,.4,69),(3.25,.6,65)],
 [(0,.58,67),(.75,.21,69),(1,1.21,72),(2.5,.41,76),(3,1.03,74)],
 [(0,.77,70),(1,.82,67),(2,1.59,62)]]
RESPONSE=[
 [(0,.77,74),(1,.42,69),(1.5,.37,65),(2,1.25,69),(3.5,.42,72)],
 [(0,1.09,77),(1.25,.43,76),(1.75,.6,72),(2.5,1.28,69)],
 [(0,.84,70),(1,1.19,74),(2.5,.44,77),(3,.62,81)],
 [(0,1.43,76),(1.5,.39,74),(2,1.26,73),(3.5,.35,69)]]
BREATH=[
 [(0,1.64,62),(2,.88,67),(3,.69,69)],
 [(0,2.57,70),(2.75,.83,69)],[(0,1.61,65),(2,1.44,62)],
 [(.5,.44,64),(1,.61,67),(2,1.67,72)],
 [(0,1.39,74),(1.5,.43,72),(2,1.43,70)],[(0,2.38,69),(2.5,1.49,73)]]
END=[
 [(0,1.32,70),(1.5,.46,69),(2,1.52,65)],
 [(0,1.5,67),(2,.75,72),(3,.64,76)],
 [(0,1.33,74),(1.5,.43,69),(2,1.54,65)],
 [(0,.77,64),(.94,.54,61),(1.72,1.02,57)]]


@dataclass(frozen=True)
class Note:
    channel:int
    beat:float
    duration:float
    key:int
    velocity:int


def seconds(beat):
    return FIRST+BEAT*beat


def score():
    rng=np.random.default_rng(6243)
    notes=[]
    def put(channel,b,d,key,v,scatter=.010):
        b+=rng.uniform(-scatter,scatter)
        if key<0 or d<=0 or b>129.18:return
        notes.append(Note(channel,b,min(d,129.25-b),int(key),int(np.clip(round(v+rng.uniform(-3,3)),1,123))))
    def drum(b,key,v,d=.14):
        put(9,b,d,key,v,.003)
    def pattern(start,bar,c,level,stage):
        r,f,octave,third,fifth,top,upper,high,peak=c
        full=stage in (1,3)
        thin=stage==2
        sustained=stage in (0,2,4)
        # Lower strings and horns answer each other on opposite sides.
        if thin:
            for i,k in enumerate((octave,third,fifth)):put(3,start,3.92,k,46+level*8)
            put(0,start,3.76,r,74)
            put(6,start+.09,3.98,top,54)
            put(6,start+.05,3.91,fifth,50)
            for j,v in enumerate([2,4,5,6,5,4,2,3]):
                put(4,start+j*.5,.81,c[v],54+(3-j%4)*5)
            if bar in (0,2,4):
                put(7,start+.05,2.6,high,54)
            if bar in (2,4,5):
                put(10,start,1.13,r+12,71)
                put(1,start+1.5,1.85,fifth,60)
        else:
            put(15,start,3.86,r,71+level*14)
            if not full:
                put(3,start,3.9,third,58)
                put(3,start,3.75,fifth,51)
            # An asymmetric 3+3+2 ostinato. The top line avoids chord
            # inversions crossing the bass, even on the second repeat.
            pitches=[r,f,octave,r,f,octave,third,f] if bar%2==0 else [r,octave,f,r,octave,third,fifth,octave]
            for j,pitch in enumerate(pitches):
                accent=(j in (0,3,6))
                if stage==0 and bar<2 and not accent:continue
                put(0,start+j*.5,.38 if accent else .27,pitch,69+17*accent+10*level)
                put(8,start+j*.5+.02,.31,pitch+12,52+21*accent)
                if full:
                    put(2,start+.5*j+.01,.32,c[[4,5,4,3,5,4,3,4][j]]+12,59+21*accent)
                    if bar%4 in (1,3):put(4,start+.5*j+.22,.42,c[[6,7,6,5][j%4]],57+8*accent)
            for j,b in enumerate((0,1.5,3.)):
                if stage==0 and bar==0 and j>0:continue
                k=(r,octave,f)[j]
                put(5,start+b,.84 if j==0 else .44,k,79+10*level-j*7)
                put(1,start+b+.01,.95 if j==0 else .61,fifth,64+16*level)
                put(10,start+b,.7,k,84+9*level)
                if full or stage==4:
                    put(13,start+b,.5,38+5*(j%2),80+11*level)
            if stage==4 or stage==3 and bar>=4:
                put(6,start,3.95,third+12,58)
                put(6,start,3.89,top,62)
                put(3,start,.96,octave,71)
            if full and bar%4==3:
                put(7,start,1.78,high,69)
                for j in range(6):
                    put(10,start+2.52+.24*j,.29,r+12,71+j*6)
        # Bass and percussion have their own physical models in the mix.
        if full:
            for j,(on,d,interval) in enumerate([(0,.85,0),(1,.31,12),(1.5,.79,0),(2.5,.34,7),(3,.46,0),(3.56,.31,12)]):
                put(12,start+on,d,r+interval,108-j*3,.001)
            regular=[0,.75,1.5,2.5,3.5] if bar%2==0 else [0,1.5,2,2.75,3.5]
            for b in regular:drum(start+b,36,111 if b in (0,2.5) else 91)
            for b in (1,3):drum(start+b,38,107)
            if bar%4==3:
                for i in range(4):
                    drum(start+3+i*.25,[45,47,43,41][i],84+i*7)
            if bar%2==1:drum(start+2.24,40,47)
            for i in range(8):
                drum(start+i*.5,46 if i in (3,7) else 42,66-12*(i%2))
                if i in (1,6) and bar%2==0:drum(start+i*.5+.25,42,37)
            if bar%4==0:drum(start,49,97,1.9)
        elif sustained:
            put(12,start,2.86 if thin else 1.18,r,62 if thin else 84,.002)
            drum(start,36,71 if thin else 99)
            if not thin:
                for b in (1.5,3):drum(start+b,45 if b==1.5 else 43,93)
                drum(start+2,38,74)
                put(12,start+2.56,1.34,f,81)
            elif bar>2:
                drum(start+2,37,58)
                for j in range(4):drum(start+2.+j*.5,42,38+4*j)
    for stage,(start,title,chords) in enumerate(SECTIONS):
        for bar,label in enumerate(chords.split()):
            at=start+bar*4
            c=CHORDS[label]
            energy=[.41+bar*.14,.86,.33,.98,.69][stage]
            pattern(at,bar,c,energy,stage)
            if stage==0:
                line=BREATH[[2,1,0,5][bar]]
                for b,d,k in line:
                    put(1,at+b,d,k-12,62+bar*6)
                    put(11,at+b+.02,d,k,60+bar*3)
                if bar==0:put(7,at+.08,3.5,74,67)
            elif stage==2:
                for b,d,k in BREATH[bar]:
                    put(11,at+b,d,k,76)
                    put(14,at+b+.02,d,k+12,63)
            else:
                line=END[bar] if stage==4 else CALL[bar] if bar<4 else RESPONSE[bar-4] if bar<8 else BREATH[bar-8]
                for b,d,k in line:
                    put(1,at+b,d,k-12,91+5*energy)
                    put(14,at+b+.016,d,k,70+8*energy)
                    if stage==3:put(2,at+b+.017,d,k,74)
                    if stage==4:put(5,at+b,d,k-12,79)
                    if d>=1.:put(3,at+b+.021,d*.96,c[3]+12,66)
    # A suspended pickup leading into silence just before the last hit.
    for t,k in [(72,45),(72.5,52),(73,57),(73.5,61)]:
        put(0,t,.33,k,91)
        put(4,t,.59,k+12,74)
    for j in range(9):drum(72+j*.219,38,44+7*j)
    return sorted(notes,key=lambda v:v.beat)


def events(notes,*,midi=False):
    def clock(b):
        return max(0,round((b+1)*PPQ) if midi else round(seconds(b)*RATE))
    active=[[] for _ in PARTS]
    for ch,(label,program,gain,pan) in enumerate(PARTS):
        track=active[ch]
        if not midi and ch in (9,12):continue
        track.extend([(0,0xc0|ch,program,0),(0,0xb0|ch,7,gain),(0,0xb0|ch,10,pan),
                      (0,0xb0|ch,91,36),(0,0xb0|ch,93,0)])
    # Resolve overlapping attacks on the same pitch before converting to
    # note-offs. This prevents stuck notes and swallowed repeats on a DAW.
    next_on={}
    for n in reversed(notes):
        ch,key=n.channel,n.key
        if not midi and ch in (9,12):continue
        attack=clock(n.beat)
        release=min(clock(n.beat+n.duration),next_on.get((ch,key),10**10)-1)
        if release<=attack:continue
        active[ch].extend([(attack,0x90|ch,key,n.velocity),(release,0x80|ch,key,0)])
        next_on[ch,key]=attack
    return [sorted(t,key=lambda ev:ev[0]) for t in active]


def vlq(n):
    if n<0:raise ValueError('Negative MIDI delta')
    out=[n&127];n>>=7
    while n:
        out.insert(0,128|(n&127));n>>=7
    return bytes(out)


def write_midi(notes,dest):
    def chunk(key,payload):
        return key+struct.pack('>I',len(payload))+payload
    def track(events):
        last=0;data=bytearray()
        for t,ev in sorted(events,key=lambda pair:pair[0]):
            data.extend(vlq(t-last)+ev)
            last=t
        return chunk(b'MTrk',data+b'\x00\xff\x2f\x00')
    def label(s,id=3):
        name=s.encode('utf8');return bytes([255,id])+vlq(len(name))+name
    def tempo(unit):return b'\xff\x51\x03'+round(unit*1e6).to_bytes(3,'big')
    main=[(0,label('Strait / Tide marks')),(0,tempo(FIRST)),(PPQ,tempo(BEAT)),
          (0,bytes([255,88,4,1,2,24,8])),(PPQ,bytes([255,88,4,4,2,24,8]))]
    main.extend((round((at+1)*PPQ),label(title,6)) for at,title,_ in SECTIONS)
    tracks=[track(main)]
    for ch,items in enumerate(events(notes,midi=True)):
        changes=[(0,label(PARTS[ch][0]))]
        for t,cmd,a,b in items:
            changes.append((t,bytes((cmd,a)) if (cmd&240)==192 else bytes((cmd,a,b))))
        tracks.append(track(changes))
    dest.write_bytes(chunk(b'MThd',struct.pack('>HHH',1,len(tracks),PPQ))+b''.join(tracks))


def orchestral(notes,length):
    binary=ROOT/'build/orchestra'
    if not binary.exists():sp.run(['make','build/orchestra'],cwd=ROOT,check=True)
    with tempfile.TemporaryDirectory(dir=ROOT/'build') as tmp:
        path=Path(tmp)/'notes'
        messages=sorted((ev for channel in events(notes) for ev in channel),key=lambda v:v[0])
        path.write_text(''.join('%d %d %d %d\n'%ev for ev in messages))
        data=sp.check_output([str(binary),str(length),str(path)])
    out=np.frombuffer(data,dtype='float32').reshape(-1,2)
    if len(out)!=length or not np.isfinite(out).all() or float(out.std())<.00005:
        raise RuntimeError('Invalid orchestra bounce')
    return out.copy()


if __name__=='__main__':
    n=score()
    print(len(n),'notes  BPM',round(60/BEAT,3))
    folder=ROOT/'build'
    folder.mkdir(exist_ok=True)
    write_midi(n,folder/'theme.mid')
    a=orchestral(n,round(DURATION*RATE))
    print(a.shape,'peak',abs(a).max(),'RMS',a.std())
    a.tofile(folder/'strings.f32')
