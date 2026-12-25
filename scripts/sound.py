"""Make the local sound mix, independent stereo stems and an editable MIDI file."""
from pathlib import Path
import numpy as np

SR = 48000


class Score:
    def __init__(self, seconds):
        self.rng = np.random.default_rng(787)
        self.n = round(seconds * SR)
        self.bed = np.zeros((self.n, 2), np.float32)
        self.fx = np.zeros_like(self.bed)

    def time(self, seconds):
        return np.arange(round(seconds * SR), dtype=np.float32) / SR

    def noise(self, t, hz):
        count = max(2, int(len(t)*hz/SR)+2)
        return np.interp(t * hz, np.arange(count), self.rng.standard_normal(count)).astype(np.float32)

    def play(self, when, signal, pan=0., ambient=False):
        buf = self.bed if ambient else self.fx
        j = round(SR * when)
        a, b = max(0, j), min(self.n, j+len(signal))
        if b <= a:
            return
        k = np.clip(pan, -.99, .99)*.5+.5
        if np.ndim(k):
            k = np.asarray(k)[a-j:b-j]
        y = signal[a-j:b-j]
        buf[a:b, 0] += y * np.sqrt(1-k)
        buf[a:b, 1] += y * np.sqrt(k)

    def wind(self):
        t = self.time(self.n / SR)
        for side in (-1, 1):
            gust = .72+.19*np.sin(t*1.87+side)+.18*np.cos(t*.76-side)
            surf = (.052*self.noise(t, 119)+.015*self.noise(t, 880)+.006*self.noise(t, 6400))
            self.play(0, surf*gust, side*.79, True)
        self.play(0,.041*self.noise(t, 64),0,True)

    def sweep(self, end, duration=.6, power=1, side=1, ice=False):
        t = self.time(duration)
        u = t/duration
        envelope = np.maximum(0, np.sin(np.pi*u))**2 * (.26+u)
        rush = self.noise(t, 640)*.13+self.noise(t, 5500)*.028
        pulse = np.sin(2*np.pi*((255 if ice else 102)*t-(84 if ice else 38)*t*u))
        self.play(end-duration*.77, (rush+.054*pulse)*envelope*power, side*(1-2*u))

    def shiver(self, at, seconds, gain, pan=-.47):
        for offset in self.rng.uniform(0, seconds, int(17*seconds)+4):
            t = self.time(.27)
            pitch = self.rng.uniform(926, 3900)
            chip = sum(np.sin(2*np.pi*t*pitch*f) for f in (1.,1.46,2.1))*.019
            env = (1-np.exp(-t*3000))*np.exp(-t*self.rng.uniform(17,51))
            self.play(at+offset, gain*env*(chip+self.noise(t,11200)*.045),pan+self.rng.uniform(-.4,.4))
        t = self.time(seconds+.5)
        self.play(at, gain*.036*np.sin(np.pi*t/(seconds+.5))**2 *
                  np.sin(2*np.pi*(480*t+217*t*t/(seconds+.5)) +
                         .44*np.sin(t*29)),pan)

    def furnace(self, at, seconds, power, side=.48, roar=False):
        t = self.time(seconds)
        env = np.minimum(1,np.minimum(t/.12,(seconds-t)/.23))*(.84+.15*np.sin(17*t))
        flame = .092*self.noise(t,157)+.041*self.noise(t,910)+.017*self.noise(t,7100)
        if roar:
            f = 60+41*np.sin(t*3.1)+7*np.cos(t*57)+self.noise(t,140)*7
            phase = 2*np.pi*np.cumsum(f, dtype=np.float64)/SR
            flame += .128*np.tanh(2*np.sin(phase)+.95*np.sin(phase*2.09)+.73*np.sin(phase*3.05))
        self.play(at, power*env*flame,side)
        for offset in self.rng.uniform(0, seconds, int(seconds*15)):
            t = self.time(.047)
            self.play(at+offset, self.noise(t,9000)*.05*power*np.exp(-145*t),side+self.rng.uniform(-.5,.5))

    def blow(self, when, power=1., pan=0., heavy=False):
        if heavy:
            # Duck the preceding sound field, then place the sub hit 83 ms late.
            start = max(0,round((when-.125)*SR))
            stop = min(self.n,round(when*SR))
            if stop > start:
                d = np.linspace(1,.04,stop-start)[:,None]**1.8
                self.bed[start:stop] *= d
                self.fx[start:stop] *= d
        t = self.time(.35)
        crack = .32*self.noise(t,2700)+.16*self.noise(t,16700)
        self.play(when, power*crack*np.exp(-33*t),pan)
        t = self.time(2.8 if heavy else 1.15)
        f = 41 if heavy else 67
        phase = 2*np.pi*(f*t+6.8*(1-np.exp(-32*t)))
        wave = .38*np.sin(phase)*np.exp(-t*7.4)+.123*self.noise(t,125)*np.exp(-t*2.85)
        wave += .135*self.noise(t,680)*np.exp(-t*9.)
        self.play(when+(.083 if heavy else .017),power*wave*(1-np.exp(-t*530)),pan*.31)
        if heavy:
            for dt in self.rng.uniform(.24,1.25,24):
                t = self.time(.21)
                self.play(when+dt,power*.094*np.exp(-46*t)*self.noise(t,1100),self.rng.uniform(-.85,.85))

    def mix(self):
        out = self.bed+self.fx
        # Cross reflections in the two cliffs.
        for delay,gain in ((.081,.13),(.153,.084),(.249,.056),(.48,.038),(.724,.031)):
            n = int(delay*SR)
            out[n:] += self.fx[:-n,::-1]*gain
        tail = min(self.n, int((3.97 if self.n>10*SR else .57)*SR))
        out[-tail:] *= np.linspace(1,0,tail)[:,None]**1.4
        out[:144] *= np.linspace(0,1,144)[:,None]
        return (.85*np.tanh(out*1.29)).astype(np.float32)


def base(name, seconds):
    s = Score(seconds)
    s.wind()
    if name=='clash':
        s.sweep(1.98,1.52,.68,-1)
        s.shiver(1.93,1.51,1.25)
        s.furnace(3.21,2.77,1.1)
        s.sweep(4.64,.89,.91,1)
        s.sweep(6,1.04,1.51,-1,True)
        s.sweep(6,.61,1.32,1)
        s.blow(6,1.43,heavy=True)
        s.shiver(6.21,1.14,1.1)
        s.furnace(6.26,1.45,.91)
    else:
        for start, dur in ((.54,.97),(2.63,1.37),(5.11,1.68),(8,1.2),(17.1,2.8),(21,2.27),
                           (25.43,2.38),(31.54,2.32),(35.75,1.2),(37.63,1.38),(41.78,1.6),
                           (43.57,1.53),(47.26,1.21),(51.35,2.72),(54.38,2.03),(60.23,1.5),
                           (62.36,1.39),(68.77,2.21)):
            s.shiver(start,dur,.74)
        for start,dur in ((1.26,2.5),(7.16,1.),(10.94,2.43),(14.,2.8),(19.67,1.2),
                          (23.29,1.68),(28.83,2.87),(34.73,1.29),(39.94,1.68),(44.61,2.28),
                          (48.12,3.03),(57.0,2.4),(60.61,1.2),(63,5.72),(69.86,2.24)):
            s.furnace(start,dur,.88,roar=start in (28.83,57.,63))
        for i,hit in enumerate((.41,2.39,3.14,4.9,5.93,6.53,7.21,8.36,9.41,10.36,11.76,12.6,14.3,
                                15.47,16.1,17.19,18.26,20.57,22.64,23.52,24.7,25.44,26.37,27.63,29.2,
                                31.65,32.75,33.97,34.65,35.63,36.98,37.65,38.65,39.53,40.17,41.43,
                                42.86,44.32,45.35,46.67,47.72,48.53,49.4,50.4,51.12,52.83,54.39,55.43,
                                56.7,57.88,59.47,60.57,61.37,62.51,63.57,64.9,65.88,67.11,68.56,69.5,71.73)):
            s.sweep(hit,.37+.17*(i%4),.74+.1*(i%3),(-1)**i,i%3==1)
        for i,when in enumerate((.42,1.74,2.36,4.27,6.23,7.18,7.72,8.89,10.07,10.53,11.41,12.39,14.45,
                                 15.2,17.08,18.17,19.47,22.65,23.59,24.8,26.28,28.13,30.19,31.84,33.26,
                                 34.62,36.58,37.19,38.52,39.84,40.46,43.13,44.56,46.28,47.88,48.78,
                                 50.3,52.64,54.79,56.79,58.29,59.94,60.61,61.97,62.52,65.06,66.68,68.3,70.61)):
            s.blow(when,.38+.061*(i%4),.42*(-1)**i)
        for start, count in ((10.99,4),(46.04,6),(67.47,11)):
            for i in range(count):
                s.blow(start+i*.194,.31,.16*(-1)**i)
        for frame in (2,177,557,940,1239,1764,2141,2485,2730,3066,3667,3813,4032,4305):
            s.blow(frame/60,.87 if frame in (2485,4305) else .79,heavy=True)
    return s.mix()


def compose(name,seconds,dest: Path):
    import mix
    dest=Path(dest)
    bed=base(name,seconds)
    if name=='clash':
        mix.write(dest,mix.master(bed))
    elif name=='strait':
        from rhythm import music
        from ocean import Passage
        folder=dest.parent/'audio'
        folder.mkdir(exist_ok=True,parents=True)
        score=music(len(bed),folder/'Strait.mid')
        fx=Passage(len(bed)).plan().mix(bed)
        mix.write(folder/'Strait_score.wav',score)
        mix.write(folder/'Strait_foley.wav',fx)
        # Bounce from the delivered wave files so editors can rebuild the
        # exact master even without the local General MIDI instrument bank.
        del bed,score,fx
        mix.write(dest,mix.remix(folder))
    else:raise ValueError(name)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'out')
    parser.add_argument('--film',choices=['both','strait','clash'],default='both')
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    for key,duration in [('clash',8.),('strait',4551/60)]:
        if args.film in ('both',key):
            compose(key,duration,args.out/(key+'.wav'))
