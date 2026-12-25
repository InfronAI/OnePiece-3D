"""Percussion, bass, side rhythm and spatial mix of the original score."""
import numpy as np

import mix
from mix import RATE, clock, add, eq, space, level, limiter, compressor, line
from music import seconds, BEAT, score, orchestral, write_midi
from choir import ensemble

TAU=2*np.pi


def tone(t,hz):
    return np.sin(TAU*t*hz)


def attack(t,rate):
    return 1-np.exp(-t*rate)


class DrumKit:
    def __init__(self):
        self.rng=np.random.default_rng(91038)
        self.samples={}

    def noise(self,t):
        return self.rng.standard_normal(len(t),dtype=np.float32)

    def sound(self,key,alt=0):
        if (key,alt) in self.samples:return self.samples[key,alt]
        tint=1.+.005*alt
        if key==36:
            t=clock(.65)
            phase=TAU*(52*t+3.14*attack(t,59)+1.03*attack(t,300))
            pulse=np.sin(phase)*np.exp(-t*9.5)+.14*np.sin(phase*2.01)*np.exp(-t*21)
            snap=.21*self.noise(t)*np.exp(-t*285)+.29*np.sin(phase*4)*np.exp(-t*90)
            hit=.63*np.tanh((pulse+snap)*1.64)*attack(t,3400)
        elif key in (38,40,37):
            t=clock(.75)
            hz={38:188,40:218,37:372}[key]*tint
            body=(.41*tone(t,hz)+.18*tone(t,hz*1.74))*.97*np.exp(-t*19)
            transient=.36*np.sin(TAU*(1270*t+.35*attack(t,336)))*np.exp(-t*146)
            n=self.noise(t)
            crack=n*.26 + (n-np.roll(n,1))*.041+np.roll(n,2)*.117
            env=(.73*np.exp(-t*22)+.34*np.exp(-t*11))*attack(t,7200)
            hit=.65*np.tanh(1.55*(env*crack+body+transient))*attack(t,5300)
            if key==37:hit*=np.exp(-t*32)
        elif key in (41,43,45,47):
            t=clock(.96)
            f={41:71,43:85,45:106,47:131}[key]*tint
            phase=TAU*(f*t+1.08*attack(t,35))
            hit=(np.sin(phase)*.49+.13*np.sin(phase*1.54)+.065*np.cos(phase*2.43))*np.exp(-t*8)
            hit+=.174*self.noise(t)*np.exp(-t*48)
            hit*=attack(t,2900)
        else:
            crash=key==49
            t=clock(2.74 if crash else .43 if key==46 else .16)
            n=self.noise(t)
            # Inharmonic plates have a short, pitched attack over broad metal noise.
            metal=sum(np.sin(TAU*t*f*tint+np.sin(TAU*t*(f*.0481))*4.2)
                      for f in [2487,3261,5612,7028,8930,10472,13612])*.066
            hiss=(n-.64*np.roll(n,1)-.31*np.roll(n,2))*.23
            if crash:
                hit=(metal+hiss)*(.42*np.exp(-3.8*t)+.15*np.exp(-1.6*t))*attack(t,490)
            else:
                hit=(.56*metal+hiss)*.40*np.exp(-t*(19 if key==46 else 47))*attack(t,2700)
        self.samples[key,alt]=hit
        return hit


def bass(t,f,sec,accent,stage):
    # Wide upper harmonics, mono fundamental. The kick transient opens
    # a small gap in the envelope at each strong bass onset.
    phase=TAU*(f*t+.047*attack(t,78))
    fundamental=np.sin(phase)
    env=attack(t,155)*np.clip((sec+.048-t)/.074,0,1)*(.67+.33*np.exp(-t*8.1))
    for_low=np.tanh(1.41*(fundamental+.21*np.sin(2*phase+.31)))
    mid=np.sin(2*phase+.37*np.sin(3*phase))+.33*np.sin(4*phase)
    rasp=np.tanh((mid+fundamental*.45+.28*np.sin(phase*5))*2.1)-.42*fundamental
    return (for_low*.47+rasp*.159*stage)*env*accent


def ridges(out,at,hz,duration,energy,side,rng):
    t=clock(duration+.078)
    # Two independently struck courses a fifth apart through a soft drive.
    base=hz*2*(1+side*.0029+.0015*rng.standard_normal())
    phase=TAU*(base*t+.084*attack(t,32)+.006*np.sin(31*t))
    fifth=phase*1.499
    strings=(np.sin(phase)+.58*np.sin(2.001*phase)+.19*np.sin(4.006*phase)+
             .74*np.sin(fifth)+.31*np.cos(fifth*2)+.16*np.sin(6.007*phase))
    body=attack(t,365)*np.exp(-t*1.8)*np.minimum(1,np.maximum(0,(duration+.064-t)/.067))
    pick=.19*rng.standard_normal(len(t),dtype=np.float32)*np.exp(-t*38.)
    signal=np.tanh((strings*.91+pick)*2.21)*body
    add(out,at+.0035*side+.004*rng.uniform(),signal*energy,.71*side)


def rhythm(notes,n):
    kit=DrumKit();rng=np.random.default_rng(6868)
    drums=np.zeros((n,2),dtype='float32')
    low=np.zeros_like(drums);guitar=np.zeros_like(low)
    for j,note in enumerate(notes):
        b=note.beat;at=seconds(b)
        if note.channel==9:
            key=note.key
            hit=kit.sound(key,j%3)
            pan={36:0,38:-.053,40:.11,37:.19,41:.44,43:.22,45:-.08,47:-.31,42:.38,46:.31,49:-.41}.get(key,0)
            volume=(note.velocity/100.)**1.38
            add(drums,at,hit*volume,pan)
        if note.channel==12:
            dur=note.duration*BEAT
            stage=1. if 16<=b<48 or 74.49<=b<114.5 else .23
            t=clock(dur+.063)
            f=440.*2**((note.key-69)/12.)
            add(low,at,bass(t,f,dur,(note.velocity/100)**1.32,stage))
            if stage>.5:
                for side in [-1,1]:
                    ridges(guitar,at,f,min(.382,dur),1.,side,rng)
    for b in [16,32,48,74.5,90.5,106.5,114.5,129.5]:
        at=seconds(b)
        crash=kit.sound(49,2)
        duration=1.36 if b not in (48,114.5) else .77
        noise=crash[round(.041*RATE):round((duration+.041)*RATE)][::-1]
        add(drums,at-duration-.052,noise*.68,-.15)
    return drums,low,guitar


def music(n,mid=None):
    notes=score()
    if mid:write_midi(notes,mid)
    orchestra=orchestral(notes,n)
    drums,low,guitar=rhythm(notes,n)
    # Tame the mid-register of the concert instruments before the score
    # meets the unusually dense foley bus.
    orchestra=eq(orchestra,[(8,-28),(49,-10),(135,-1),(295,.6),(630,-1.3),(1750,-1.8),
                            (3250,.95),(6800,1.96),(12600,1.33),(19000,-6)])
    drum_room=space(drums,1.02,.013,482)
    hall=space(orchestra,2.31,.032,617)
    stage=orchestra+.46*hall
    stage=compressor(stage,-31,1.88,.023,.29)
    # Follow quiet dialogue spaces with the woodwind melody.
    stage*=line(n,[(0,1.13),(8.6,1.16),(9.28,.89),(24,.94),(26.76,1.38),(39.6,1.23),
                   (41.27,.904),(61.7,.94),(63.4,.91),(70.4,1.07),(71.9,.75),(75.85,.75)])[:,None]
    low=eq(low,[(6,-41),(26,-9),(56,1.38),(117,.1),(230,-1.6),(800,-1),(1730,-4),(5600,-27)])
    guitar=eq(guitar,[(0,-48),(65,-41),(162,-8),(255,1.1),(471,-1.8),(1537,-1.6),
                      (3496,3),(4513,.6),(6590,-11),(9000,-33),(20000,-51)])
    drumset=drums+.23*drum_room
    drumset=eq(drumset,[(12,-9),(43,.7),(156,-1.1),(370,-.9),(1820,1.1),(5320,2.5),(14000,1.3),(19900,-2)])
    drumset=compressor(drumset,-19,2.5,.012,.23)
    chorus,lead=ensemble(notes,n)
    mixdown=level(stage,-22.65)+level(low,-23.05)+level(guitar,-27.7)+level(drumset,-22.35)+chorus+lead
    mixdown*=line(n,[(0,0),(.47,.91),(8.96,.87),(9.19,.12),(9.27,1.),(26.49,1.03),
                     (27.,.93),(33.9,.94),(34.55,.76),(34.9,1.),(40.84,1.05),(41.27,.16),
                     (41.39,1.09),(61.94,1.),(62.39,.47),(62.67,.97),(69.94,1.),(71.41,.76),
                     (71.82,.21),(74.7,.08),(75.85,0)])[:,None]
    return limiter(level(compressor(mixdown,-16.9,2.15),-18.37),.806)


if __name__=='__main__':
    from music import ROOT,DURATION
    path=ROOT/'build/instrumental.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    track=music(round(RATE*DURATION),ROOT/'build/theme.mid')
    print('Music RMS',mix.rms(track),'peak',np.max(abs(track)))
    mix.write(path,track)
