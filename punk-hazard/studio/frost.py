"""Ice tension, granular snow and crystalline impact trees."""
from desk import *
def frost(m,at,d=1.6,level=-36,p=(-.65,.42),seed=108):
    rng=rand(seed)
    t=tline(d)
    a=t/d
    u=warble(rng,t,.046)
    bulk=(.62+smooth(a*1.25))*(.81+.24*u)
    x=.68*noise(rng,t,47,124)+.41*noise(rng,t,92,303)+.18*noise(rng,t,728,1250)
    x+=.12*noise(rng,t,2300,8700)*(.86+.37*warble(rng,t,.016))
    m.put(at,fades(x*bulk,.16*d,.26*d),level,p)
    crack=np.zeros(len(t),'f')
    delays=sorted(rng.uniform(.006,.856,int(rng.integers(6,12))))
    for j,e in enumerate(delays):
        for i in range(rng.integers(8,21)):
            o=round((e+.117*(rng.random()**1.6))*len(t))
            n=min(rng.integers(910,4900),len(t)-o)
            if n<10:continue
            v=np.arange(n)/SR
            y=noise(rng,v,2670,12900)*.69+noise(rng,v,1010,4590)*.68
            for f in rng.uniform(1460,6510,4):
                y+=.89*np.sin(TAU*v*f+rng.uniform(0,TAU))
            z=(.58 if i else .93)*rng.uniform(.39,1.72)
            crack[o:o+n]+=z*fades(np.exp(-v*rng.uniform(63,241))*y,.00092,.009)
    m.put(at,fades(crack,.008,.064),level-5.7,p,reflections=(-12.4,1.17))
    for i in (0,4):
        a=delays[i]*d
        v=tline(.45)
        x=noise(rng,v,427,2941)*np.exp(-v*26)
        x+=noise(rng,v,194,492)*np.exp(-v*21)
        x+=.6*noise(rng,v,1670,6900)*np.exp(-v*101)
        x+=.55*osc(rng.uniform(690,1690)*(1.+.48*np.exp(-v*146)))*np.exp(-v*38)
        m.put(at+a,fades(x,.00093,.012),level-7-.62*i,p[0]+delays[i]*(p[1]-p[0]),reflections=(-16,.92))
