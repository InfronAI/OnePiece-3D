"""Dock, air and ice. Original synthesized foley for the audio drama."""
from desk import *

def ship(m,at,length=1.8,level=-31,p=-.34,base=113.5,seed=102):
    # Two offset steam pipes share a wandering pressure envelope.
    rng=rand(seed)
    for k,ratio in enumerate([1.,1.196,1.5035]):
        d=length-rng.uniform(0,.16)
        t=tline(d)
        u=smooth(t/(.19+.036*k))*smooth((d-t)/(.27+.067*k))
        e=warble(rng,t,.18)
        f=base*ratio*(1.-.039*(1.-u)+.0022*np.sin(t*9)+.0025*e-.007*t/d)
        ph=np.cumsum(f)*(TAU/SR)
        energy=(.85+.038*e)*(u**1.34)
        x=np.zeros_like(t)
        for j,a in enumerate((1,.62,.38,.158,.11,.079,.051,.025,.017,.012),1):
            x+=a*np.sin(ph*j+rng.random()*TAU)*energy**(1.+.09*j)
        x=filter_(x,58,1550)
        x+=.047*noise(rng,t,320,1700)*u
        src=fades(x,.02,.05)
        lev=level-(0,6.1,2.9)[k]
        m.put(at+.024*k,src,lev,p+.04*k,reflections=(-12,2.55),seed=seed*3+k)
        for dt,g,xpos in [(.385,-12,.52),(.635,-14,-.69),(1.21,-20,.24)]:
            m.put(at+dt+.016*k,filter_(src,None,620),lev+g,xpos,reflections=(-6,2.25))
def air(m,at,d,level=-43,wind=1.,seed=2):
    rng=rand(seed)
    t=tline(d)
    gust=.77+.48*np.tanh(warble(rng,t,1.73))+.11*np.sin(2.66*t)
    for i,p in enumerate([-.89,.89,0.]):
        u=.93+.38*np.tanh(warble(rng,t,.48))
        x=noise(rng,t,57,202)*.6+noise(rng,t,106,467)+noise(rng,t,586,2450)*.19*wind
        x+=noise(rng,t,1500,5500)*.069*wind
        x+=noise(rng,t,362+41*i,408+42*i)*(.11*wind)*gust
        m.put(at,fades(filter_(x*gust*u,39),min(.48,d/6),min(.63,d/6)),level-(0 if i<2 else 3.1),p)
def shore(m,at,d,level=-36,period=4.82,seed=1):
    rng=rand(seed)
    t=tline(d)
    swell=.8+.28*np.sin(t*TAU/period)+.16*warble(rng,t,.5)
    m.put(at,fades(noise(rng,t,51,153)*swell,.31,.58),level-2,.02)
    for i,p in enumerate([-.85,.85]):
        a=t*(TAU/period)-i*.75+.21*warble(rng,t,.6)
        surf=(.5+.5*np.sin(a))**1.8
        chop=.7+.21*warble(rng,t,.175)
        foam=(.3+surf)*chop*(.74+.09*warble(rng,t,.037))
        x=(noise(rng,t,200,850)+.48*noise(rng,t,470,1490))*foam
        x+=noise(rng,t,940,6900)*.41*(.24+surf**2)*chop
        x+=noise(rng,t,121,392)*(.36+.2*np.sin(.91*a-.56))
        m.put(at,fades(x,.24,.47),level-1.8,p)
    # Water striking the underside of the landing, with short cavity glugs.
    for _ in range(round(d*3)):
        pos=rng.uniform(.14,d-.23)
        width=rng.uniform(.055,.235)
        t=tline(width)
        f=rng.uniform(225,1170)
        pulse=osc(f*(.81+1.5*t/width)**.72)*np.exp(-6.9*t/width)
        pulse+=.73*noise(rng,t,f*.45,f*2.2)*np.exp(-5.1*t/width)
        m.put(at+pos,fades(pulse,.003,.025),level-rng.uniform(12,22),rng.uniform(-.93,.93))
def ring(rng,d,f,decay,metal=.6):
    t=tline(d)
    src=np.zeros(len(t))
    for i,mul in enumerate([1.,1.62,2.27,2.92,3.46,4.61,5.84,7.04,8.58]):
        freq=f*mul*rng.uniform(.987,1.014)
        if freq>13600:continue
        a=1/(1.+i*(.74-.52*metal))
        src+=np.sin(TAU*freq*t+rng.uniform(0,TAU))*a*np.exp(-t*(1+.31*i)/decay)
    src+=noise(rng,t,460,10300)*.77*np.exp(-t*193)
    return fades(src,.0008,.019)
def chain(m,at,level=-38,p=-.51,seed=33,pattern=(0,.113,.168,.312),size=1.):
    rng=rand(seed)
    for i,dt in enumerate(pattern):
        d=rng.uniform(.39,.58)*size
        f=rng.uniform(269,403)/size
        x=ring(rng,d,f,.080*size,.78)
        x+=ring(rng,d,f*2.75,.068*size)*.41
        t=tline(d)
        x+=osc(56+156*np.exp(-36*t/size))*np.exp(-27*t/size)*1.35
        x+=noise(rng,t,246,897)*np.exp(-t*38/size)*1.6
        m.put(at+dt*size,fades(x,.001,.024),level-(0 if i==0 else rng.uniform(1.,9.)),p+rng.uniform(-.06,.06),reflections=(-19,.88))
def cloth(m,at,d=.63,p=.23,level=-41,seed=14):
    rng=rand(seed)
    t=tline(d)
    env=(.68+.22*warble(rng,t,.029))*(.29+.86*np.sin(PI*t/d)**1.7)
    src=(noise(rng,t,155,1110)+.29*noise(rng,t,1200,5980))*env
    m.put(at,fades(src,d*.19,d*.45),level,p)
