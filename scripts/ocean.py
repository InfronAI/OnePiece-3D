"""Synthesis of the moving water, wind, ice and creature foley."""
import numpy as np
from mix import RATE, clock, add, line, eq, space, compressor, level, limiter
TAU=2*np.pi


class Passage:
    def __init__(self,n):
        self.rng=np.random.default_rng(48851)
        self.n=n
        self.sea=np.zeros((n,2),np.float32)
        self.wind=np.zeros_like(self.sea)
        self.solids=np.zeros_like(self.sea)
        self.calls=np.zeros_like(self.sea)

    def noise(self,t,hz):
        step=hz/RATE
        n=max(2,round(len(t)*step)+2)
        return np.interp(t*hz,np.arange(n),self.rng.standard_normal(n)).astype(np.float32)

    def spray(self,at,sec,v,pan=0):
        # Separated low-impact sheet, boiling mid-band, airborne spray.
        t=clock(sec)
        for side in [-1,1]:
            r=self.noise(t,97)*.31+self.noise(t,573)*.15+self.noise(t,7400)*.06
            field=(1-np.exp(-89*t))*np.exp(-t*5/sec)
            slow=np.clip((t/self.rng.uniform(.06,.17)),0,1)
            top=self.noise(t,2100)*.093+self.noise(t,13200)*.064
            spray=top*slow*np.exp(-t*3.9/sec)*(.87+.16*self.noise(t,52))
            add(self.sea,at+self.rng.uniform(-.02,.02),v*(field*r+spray),pan+side*.37)
        self.bubbles(at+.043,sec*.79,v*.16,pan)

    def bubbles(self,at,sec,amount,pan=0):
        # Air cavities ring faster as they collapse. Stagger the bursts and
        # vary the fluid coupling with radius to avoid pitched glissandi.
        for i in range(round(sec*123)):
            start=sec*self.rng.random()
            radius=.00068*np.exp(self.rng.uniform(0.,3.3))
            f=3.24/radius
            decay=.014+radius*2.
            t=clock(decay*4.8)
            phase=TAU*f*t*(1+.105*t/decay)
            env=(1-np.exp(-t*3000))*np.exp(-t/decay)
            v=amount*self.rng.uniform(.034,.25)*(1-.61*start/sec)
            add(self.sea,at+start,np.sin(phase)*env*v,pan+self.rng.uniform(-.87,.87))

    def fly(self,end,duration,loud,direction,bright=False):
        t=clock(duration)
        offset=t-.59*duration
        distance=.015+.069*duration
        relative=offset/np.sqrt(offset**2+distance**2)
        # Doppler shift around the closest pass.
        f=(730 if bright else 247)*self.rng.uniform(.8,1.38)
        phase=TAU*f*(offset-.38*np.sqrt(offset**2+distance**2))
        whistle=.067*np.sin(phase+1.4*self.noise(t,147))+.04*np.sin(2.35*phase)
        edge=(self.noise(t,3870)*.18+self.noise(t,16200)*.084)
        body=self.noise(t,740)*.3+self.noise(t,150)*.193
        fade=np.sin(np.pi*t/duration)
        env=fade**1.38*(.18+.82/np.sqrt(1+((offset/distance)**2)))
        add(self.wind,end-duration*.59,loud*(body+edge+whistle)*env,relative*.86*direction)

    def fracture(self,at,size,v,pan=0):
        # Brittle crack is followed by lower and less damped flexural modes.
        rng=self.rng
        for i in range(round(16+size*9)):
            offset=rng.random()**2*size*.49
            sec=rng.uniform(.075,.27)*(.7+size*.42)
            t=clock(sec)
            hz=rng.uniform(168,6800)/(1+.57*size)
            vib=np.zeros_like(t)
            for j,k in enumerate((1.,1.68,2.4,3.48)):
                if hz*k<15000:
                    vib+=.096/(j+1)*np.sin(TAU*hz*k*t)*np.exp(-(13+5.8*j)*t/sec)
            snap=.13*self.noise(t,11027)*np.exp(-380*t)
            body=vib+.081*self.noise(t,2147)*np.exp(-62*t)+snap
            add(self.solids,at+offset,v*body*(1-np.exp(-t*4600))*np.exp(-offset/size*2.5),
                pan+rng.uniform(-.53,.53))
        t=clock(.92*size)
        sweep=TAU*(202./size*t+2.3*np.sin(t*14/size)+31*t**2)
        crack=(np.sin(sweep)+np.sin(sweep*1.91)*.41)*self.noise(t,43)*.065
        add(self.solids,at+.023,v*crack*np.maximum(0,np.sin(t*np.pi/(size*.92)))**1.7,-.37*pan)

    def call(self,at,duration,v,animal):
        # No human recordings. The two familiars have separate sound sources.
        t=clock(duration)
        u=t/duration
        if animal=='falcon':
            hz=1100+780*np.sin(u*np.pi+.057)+119*np.sin(52*t)+33*self.noise(t,73)
            phase=np.cumsum(hz,dtype='float64')*TAU/RATE
            vocal=np.sin(phase+1.1*np.sin(.442*phase))+.23*np.sin(2.02*phase)
            signal=.10*vocal+.057*self.noise(t,6800)
            pan=.72*(2*u-1)
        else:
            hz=64+48*np.sin(u*3.58+.31)+14*np.sin(59*t)+13*self.noise(t,136)
            phase=np.cumsum(hz,dtype='float64')*TAU/RATE
            glottal=np.tanh(1.91*np.sin(phase)+1.09*np.sin(1.52*phase)+.96*np.cos(.497*phase))
            edges=np.sin(phase*4+.39*glottal)*.16+np.sin(phase*6.13)*.05
            signal=.29*glottal+edges+.117*self.noise(t,1044)*(.52+.68*glottal)
            pan=.46*(1-u*2)
        env=np.sin(np.pi*np.clip(u,0,1))**.77*(1+.16*np.sin(t*36)+.06*self.noise(t,23))
        add(self.calls,at,v*env*signal,pan)

    def slam(self,at,v,pan=0):
        t=clock(2.41)
        offset=self.rng.uniform(.011,.036)
        k=1-np.exp(-36*t)
        sine=np.sin(TAU*(35.3*t+5*k))+.22*np.sin(TAU*(71.8*t+11*k))
        rumble=self.noise(t,83)*.22+self.noise(t,289)*.144+self.noise(t,3147)*.066
        envelope=(1-np.exp(-180*t))
        thud=envelope*(sine*.51*np.exp(-t*4.2)+rumble*np.exp(-t*1.98))
        add(self.solids,at+offset,thud*v,.17*pan)
        for delay,side in [(0.,-.42),(.011,.041),(.024,.33)]:
            crack=self.noise(t,17400)*.28+self.noise(t,1760)*.36
            add(self.solids,at+delay,crack*v*np.exp(-92*t),pan+side)

    def plan(self):
        # Wave crests and under-water cavity beds.
        for t,d,g,p in [(0,1.19,.66,-.31),(1.98,.97,.46,.21),(3.27,.82,.29,-.3),(7.23,.84,.36,.46),
             (14.91,1.43,.55,.46),(15.659,2.47,1.57,-.31),(17.07,1.95,.72,.32),(18.13,1.48,.94,.01),
             (20.81,2.12,.97,.14),(21.68,1.44,.71,-.47),(24.87,1.36,.66,.18),(28.07,1.13,.65,.37),
             (29.39,1.37,.84,.27),(36.08,.93,.54,.31),(41.76,2.39,.89,-.37),(43.09,2.3,.77,.14),
             (51.51,2.57,.73,.23),(52.68,2.07,1.,-.43),(55.37,.83,.41,-.27),(59.89,1.43,.81,.24),
             (60.26,1.07,1.32,-.43),(64.47,2.4,1.12,.31),(66.56,1.36,.61,-.33),(69.43,.89,.94,.5),
             (70.48,1.2,.63,-.23),(71.51,1.68,.82,.1)]:self.spray(t,d,g,p)
        self.bubbles(16.85,4.14,.49,-.03)
        # A single large source and several secondary closing fractures.
        for i,f in enumerate([50,99,174,224,335,426,469,584,618,1094,1178,1249,1338,1429,1568,1602,
                1664,1764,1926,2106,2141,2227,2311,2442,2467,2614,2730,2878,3009,3086,3149,3275,
                3657,3759,4009,4170,4267]):
            self.fracture(f/60,.48+(i%4)*.29,.73+.085*(i%4),.39*(-1)**i)
        for i,f in enumerate([7,114,166,261,348,405,428,452,483,515,544,621,755,869,935,987,1078,
                1366,1390,1447,1525,1639,1829,1950,1996,2078,2172,2214,2227,2308,2368,2430,2456,
                2599,2636,2675,2695,2782,2849,2874,2998,3244,3313,3372,3539,3591,3636,3662,3712,
                3811,3892,3989,4046,4106,4128,4179,4262,4294]):
            self.fly(f/60,.25+.18*((i*3)%5),.42+.26*((i*7)%4),(-1)**i,not(i%3))
        for i,f in enumerate([0,102,560,622,941,1094,1427,1764,2082,2146,2227,2459,2486,2730,3010,3106,3743,3810,3917,4009,4306]):
            self.slam(f/60,1.49 if f in [560,2082,2486,3743,4306] else .83,.29*(-1)**i)
        for a,d,g in [(29.33,1.74,1.04),(33.6,.86,.81),(57.46,1.31,.97),(60.72,1.13,.72),(62.39,1.4,.68)]:
            self.call(a,d,g,'wolf')
        for a,d,g in [(32.19,1.04,.57),(55.33,1.38,.61),(59.2,.69,.55),(61.68,.64,.55)]:
            self.call(a,d,g,'falcon')
        # Pressure falloff, an aftershock and a reflecting tail in the canyon.
        t=clock(4.06)
        for side in (-1,1):
            wave=.19*self.noise(t,113)+.064*self.noise(t,880)+.021*self.noise(t,10200)
            add(self.sea,71.735,wave*np.exp(-.75*t),side*.8)
        t=clock(3.96)
        add(self.solids,71.84,.159*np.sin(TAU*(38*t-1.15*t*t))*np.exp(-t*.68),0)
        return self

    def mix(self,bed):
        sea,wind,solid,call=self.sea,self.wind,self.solids,self.calls
        composite=level(sea,-28.2)+level(wind,-30.1)+level(solid,-24.55)+level(call,-28.4)+level(bed,-25.2)
        composite=eq(composite,[(3,-52),(18,-16),(31,-1),(62,-.2),(123,1),(335,-.3),(816,-1.5),
                      (1850,-1.8),(3100,.4),(4270,1.1),(8160,2.25),(15000,1.47),(20500,-6)])
        ocean=line(self.n,[(0,0),(16.79,0),(17.08,.79),(17.9,.72),(18.22,.36),(18.85,.76),
                     (20.47,.89),(20.77,0),(42.91,0),(43.6,.46),(44.79,.61),(45.27,0),(75.85,0)])
        dark=eq(composite,[(25,-1),(91,2.1),(437,1.6),(1320,-8),(3980,-28),(10000,-44)])
        dry=(1.-ocean[:,None])*composite+ocean[:,None]*dark
        dry+=space(dry,1.99,.036,635)*.276
        dry=compressor(dry,-20.96,2.39,.012,.194)
        duck=[(0,.12),(.008,1)]
        for f in [557,2080,2485,3741,4305]:
            t=f/60
            duck.extend([(t-.163,1.),(t-.043,.24),(t-.008,1.07),(t+.064,1.09),(t+.33,1.)])
        duck.extend([(72.24,1.),(74.92,.95),(75.55,.81),(75.850,0)])
        dry*=line(self.n,duck)[:,None]
        return limiter(level(dry,-18.31),.84)
