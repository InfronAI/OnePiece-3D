"""A pitched, wordless vowel layer and a low analogue double for the brass."""
import numpy as np

from mix import clock,add,eq,space,level,RATE
from music import seconds,BEAT

TAU=np.pi*2


def vowel(f,duration,shape,detune,vibrato,rng):
    # A sparse additive glottal source. Shifting the resonances and beating
    # the partials independently avoids comb-filtered mono doubling.
    t=clock(duration+.37)
    delay=.046+.027*rng.random()
    lfo=np.sin(TAU*vibrato*t)
    freq=f*2**(detune/1200)
    phase=TAU*(freq*t-.24*(1.-np.exp(-23*t)))+.319*lfo*np.minimum(1,t/.28)
    formants=([786,1188,2640,3281] if shape else [456,901,2460,3100])
    weight=[1.,.76,.29,.17]
    sound=np.zeros_like(t)
    for i in range(1,min(27,round(4600./f)+1)):
        hz=i*freq
        g=sum(w*np.exp(-.5*((hz-res*1.01)/(res*.135))**2) for res,w in zip(formants,weight))
        if g<.021 and i>3:continue
        a=(.13+g)/i**.61
        sound+=a*np.sin(i*phase+rng.random()*.49)
    body=(1-np.exp(-t/delay))*np.exp(-np.maximum(0.,t-duration)*11.6)
    body*=np.clip((duration+.37-t)*21,0,1)
    return sound*body*(.81+.137*lfo)


def brass(f,duration,rng,side):
    t=clock(duration+.193)
    pitch=f*(1.+.0028*side)
    phase=TAU*(pitch*t-.091*(1.-np.exp(-t*75)))+.038*np.sin(24*t+side)
    s=np.zeros_like(t)
    for i in range(1,12):
        h=np.sin(phase*i+i*.068)+.59*np.sin((.9928*phase+.36)*i)
        s+=h*(i**(-.87))*(1 if i<4 else np.exp(-t*(.93+.35*i)))
    drive=(1-np.exp(-t*34.))*np.exp(-.62*t)*np.exp(-20*np.maximum(0.,t-duration))
    return np.tanh((s+.15*np.sin(3.*phase))*1.09)*drive*np.clip((duration+.193-t)*35.,0,1)


def ensemble(notes,length):
    voices=np.zeros((length,2),np.float32)
    lead=np.zeros_like(voices)
    rng=np.random.default_rng(168264)
    for i,n in enumerate(notes):
        if n.channel==14 or n.channel==11 and n.beat<16:
            f=440.*2**((n.key-69)/12)
            st=seconds(n.beat)
            sustain=n.duration*BEAT
            for j,pan in enumerate([-.64,-.15,.37,.73]):
                if sustain>.27:
                    double=vowel(f*(.5 if j in (0,2) else 1.),sustain,round(n.beat)%3,
                                 rng.uniform(-10,11),rng.uniform(4.87,5.82),rng)
                    add(voices,st+rng.uniform(.001,.016),double*(.79 if j%2 else 1.06),pan)
            if 16<=n.beat<48 or n.beat>=74.4:
                for side in (-1,1):
                    add(lead,st-.006+.004*side,brass(.5*f,sustain,rng,side),side*.57)
        if n.channel==5 and n.duration>.4:
            f=440.*2**((n.key-69)/12)
            for side in (-1,1):
                add(lead,seconds(n.beat),brass(f,n.duration*BEAT,rng,side)*.86,side*.29)
    chorus=eq(voices,[(35,-31),(125,-8),(350,-1),(660,1.8),(1050,-.7),(2900,1),(4900,-3),(14900,-9)])
    chorus+=space(chorus,2.8,.041,366)*.88
    lead=eq(lead,[(35,-21),(71,-9),(131,2),(226,1),(615,-2),(2300,1.9),(5200,-2),(7900,-9),(12800,-37)])
    lead+=space(lead,1.73,.026,169)*.34
    return level(chorus,-25.8),level(lead,-25.6)
