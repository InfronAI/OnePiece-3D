"""Practical layers for the harbour fight, generated at 48 kHz for this story."""
from desk import *
from water import ring
from frost import frost

# The sharp contact, chest/body vibration, material response and distant
# low boom are separate. Height changes over the front 60 ms of each hit.
def hit(m,at,level=-26,p=.0,kind='stone',size=1.,seed=105,throw=0.):
    rng=rand(seed)
    v=tline(.56*size)
    u=v/size
    pitch=(47+101*np.exp(-u*34)+57*np.exp(-u*184))/size
    base=osc(pitch)*np.exp(-u*15)+.56*noise(rng,v,55/size,157/size)*np.exp(-u*16)
    base+=.39*noise(rng,v,163/size,540/size)*np.exp(-u*33)
    m.put(at,fades(base,.002,.061),level,p,reflections=(-12+throw,1.48))
    t=tline(.205*size)
    k=t/size
    slap=noise(rng,t,477/size,3892/size)*np.exp(-k*84)
    slap+=noise(rng,t,82/size,946/size)*1.53*np.exp(-k*57)
    slap+=noise(rng,t,6100,11680)*np.exp(-k*139)*.41
    m.put(at-.0032,fades(slap,.00064,.05),level-1.8,p,reflections=(-11+throw,.98))
    if kind=='flesh':
        t=tline(.207)
        x=osc(79+292*np.exp(-46*t))*np.exp(-32*t)
        x+=.68*noise(rng,t,282,1093)*np.exp(-39*t)
        m.put(at+.024,fades(x,.002,.02),level+1.2,p)
        return
    if kind=='iron':
        for i in range(3):
            u=ring(rng,.78,rng.uniform(138,294)/size,.18*size,.97)
            m.put(at+.014*i,u,level-3.7-i*1.65,p,reflections=(-16,1.5))
    if kind=='ice':
        frost(m,at+.004,.67*size,level-5.8,(p,p+.36),seed+7)
    if kind=='stone':
        gravel(m,at+.012,.86*size,p,level-4.65,seed+87)
def weight(m,at,length=2.,level=-30,p=.0,seed=1816):
    rng=rand(seed)
    t=tline(length)
    # A slow subsonic descent with a textured, rather than pure, mid-bass.
    f=38+36*np.exp(-t*6.1)+6*warble(rng,t,.21)
    x=.58*osc(f)+noise(rng,t,32,104)+.35*noise(rng,t,109,254)+.11*noise(rng,t,357,941)
    x*=np.exp(-t*3.35/length)*(.95+.33*warble(rng,t,.069))
    m.put(at,fades(filter_(x,24),.031,.19),level,p,reflections=(-18,1.65))
def boom(m,at,level=-24,p=.0,size=1.,seed=41):
    rng=rand(seed)
    t=tline(1.34*size)
    u=t/size
    blast=(.55*noise(rng,t,40,121)+noise(rng,t,116,570)+.48*noise(rng,t,480,2230)+.27*noise(rng,t,1810,8020))
    x=blast*(np.exp(-u*4.4)+.98*np.exp(-u*32))*(1+.24*warble(rng,t,.023))
    x+=1.42*osc((45+152*np.exp(-u*26))/size)*np.exp(-u*6.2)
    m.put(at,fades(x,.004,.095),level,p,reflections=(-10.7,2.24))
    weight(m,at+.048,2.21*size,level-.4,p*.26,seed+15)
    for j in range(2):
        y=fades(filter_(x,114,1360),.01,.12)
        m.put(at+.228+j*.256,y,level-9.2-j*2.8,(-1.)**j*.79)
def gravel(m,at,d=1.6,p=0.,level=-35,seed=9,density=1.,bright=.42):
    rng=rand(seed)
    # Each piece carries its own primary resonance into two smaller bounces.
    for i in range(int(d*31*density)+6):
        t0=at+d*(rng.random()**1.74)*.76
        step=rng.uniform(.038,.146)
        scale=rng.uniform(.5,1.76)
        freq=rng.uniform(390.,1292.)/scale
        t=tline(.183*scale)
        y=noise(rng,t,freq*.58,freq*2.4)+.44*noise(rng,t,722,6964)
        y+=np.sin(TAU*t*freq)*.67
        x=fades(y*np.exp(-t*65/scale),.00119,.028)
        z=p+rng.normal(0,.3)
        amp=level-rng.uniform(6,21)-7.3*(t0-at)/d
        if rng.random()<bright:
            x=x+.46*ring(rng,len(t)/SR,freq*1.73,.024,.42)
        for j in range(int(rng.integers(1,3))):
            m.put(t0,x,amp-4.2*j,z+j*.046)
            t0+=step
            step*=.665
def cut(m,at,d=.6,level=-28,p=(-.81,.54),size=1.,seed=8,apex=.691):
    rng=rand(seed)
    t=tline(d)
    k=t/d
    u=(k-apex)/(.12+.06*size)
    flare=1/(1+u*u)
    x=noise(rng,t,42/size,271/size)*1.15
    x+=noise(rng,t,310/size,1002/size)*.74
    x+=noise(rng,t,880/size,4500/size)*.445
    x=x*flare+.076*noise(rng,t,4700,10940)*np.sqrt(flare)
    x+=.49*osc((141+312*(1-smooth(k)))/size)*flare
    m.put(at,fades(x,d*.24,d*.17),level,p,reflections=(-20,.58))
def steam(m,at,d=1.5,level=-36,p=.24,seed=12):
    rng=rand(seed)
    t=tline(d)
    u=t/d
    hiss=.66*noise(rng,t,1960,9600)+noise(rng,t,470,2270)+1.01*noise(rng,t,131,524)
    hiss*=np.exp(-2.51*u)*(1+.148*warble(rng,t,.016)+.215*warble(rng,t,.096))
    m.put(at,fades(hiss,.041*d,.21*d),level,p,reflections=(-18,.95))
    m.put(at+.026,fades(noise(rng,t,572,4642)*np.exp(-2.9*u),.09*d,.27*d),level-5.36,-p)
def molten(m,at,d,level=-33,p=.55,seed=43,cold_end=False):
    # Low thermal flux, a rough noise bed and a second spatial layer of
    # individual bubbles, grains of cinder and occasional heavy slops.
    rng=rand(seed)
    t=tline(d)
    u=t/d
    w=(.23+.92*smooth(u/.38))*(1.-.53*smooth((u-.8)/.2)) if not cold_end else (1.-.79*u)
    flame=.75*noise(rng,t,45,190)+noise(rng,t,105,527)*(.94+.32*warble(rng,t,.081))
    flame+=noise(rng,t,533,4400)*.26*(1+.43*warble(rng,t,.014))
    flame+=.11*noise(rng,t,3200,8100)
    m.put(at,fades(flame*w,.134,.185),level,p)
    crust=np.zeros(len(t),'f')
    for _ in range(int(d*69)):
        pos=int(rng.random()*.972*len(t))
        n=min(rng.integers(270,2490),len(t)-pos)
        t0=np.arange(n)/SR
        p0=rng.uniform(0,1)
        freq=84+p0**1.3*3460
        tone=np.sin(TAU*freq*t0*(1.+4.*t0))
        x=(tone*.72+.4*rng.standard_normal(n))*np.exp(-t0*(115+144*p0))
        crust[pos:pos+n]+=fades(x,.00053,.006)*rng.uniform(.09,1.)**2
    m.put(at,fades(filter_(crust,116,8690)*w,.084,.15),level-(15.65 if cold_end else 10.4),p-.12)
def bloom(m,at,d,level=-33,p=(-.7,.61),seed=21):
    # Ice sheet flex: modal tension decays quickly, while the tone of
    # compacting snow and the fine debris hang in the air.
    rng=rand(seed)
    t=tline(d)
    v=t/d
    x=np.zeros_like(t)
    for k in [95.,133.,143.,263.,373.,408.,1013.,1820.]:
        ph=warble(rng,t,.11)
        w=warble(rng,t,.21)
        tone=osc(k*(1+.014*ph+.111*np.exp(-v*8)+.027*np.sin(9*v)),rng.uniform(-PI,PI))
        x+=tone*(.43+.29*w)*min(1.,423/k)
    x+=noise(rng,t,123,662)*.56+noise(rng,t,911,4523)*.22
    m.put(at,fades(x,.24*d,.57*d),level,p,reflections=(-17,1.3))
    frost(m,at+.15,d*.79,level-1.85,p,seed+3)
    for i in range(5):
        x=ring(rng,d*.39,rng.uniform(1760,4970),.084,.27)
        m.put(at+d*rng.uniform(.2,.8),x,level-rng.uniform(18,27),rng.uniform(-.81,.82))
def breaker(m,at,d=1.75,level=-27,p=(-.68,.68),seed=89):
    rng=rand(seed)
    t=tline(d)
    v=t/d
    for j in range(2):
        w=warble(rng,t,.053)
        wave=noise(rng,t,57,193)*np.exp(-v*5.75)+noise(rng,t,112,601)*np.exp(-v*3.18)
        wave+=noise(rng,t,501,3600)*.62*np.exp(-v*2.56)
        wave+=noise(rng,t,2904,9120)*.231*np.exp(-v*1.91)
        env=(1.+.21*w+.24*warble(rng,t,.015))
        m.put(at+j*.027,fades(wave*env,d*(.024+.115*j),d*.32),level-3.4,tuple(y*(1 if j else -.69) for y in p))
    for j in range(round(18*d)):
        t0=rng.uniform(.09,d)
        t=tline(rng.uniform(.04,.17))
        f=rng.uniform(262,1910)
        x=(noise(rng,t,f*.6,min(f*2.41,9900))+.44*osc(f*(1.+3*t)))*np.exp(-t*82)
        m.put(at+t0,fades(x,.001,.009),level-12.1-6.2*t0/d-rng.uniform(0,7),rng.uniform(-.97,.97))
def drop(m,at,level=-35,p=-.1,seed=6):
    rng=rand(seed)
    t=tline(.193)
    f=732+514*(1.-np.exp(-84*t))
    y=.42*osc(f)*np.exp(-38*t)+1.18*noise(rng,t,840,5270)*np.exp(-109*t)
    y+=noise(rng,t,172,530)*1.7*np.exp(-58*t)
    m.put(at,fades(y,.0015,.015),level,p,reflections=(-15,1.11))
def foot(m,at,p,level=-34,ice=False,seed=19):
    rng=rand(seed)
    t=tline(.38)
    f=87+104*np.exp(-34*t)
    x=.93*noise(rng,t,67,267)*np.exp(-22*t)+.74*osc(f)*np.exp(-21*t)
    x+=noise(rng,t,292,928)*.6*np.exp(-35*t)
    x+=noise(rng,t,1090,4290)*.71*np.exp(-129*t)
    x=fades(x,.001,.12)
    m.put(at,x,level,p,reflections=(-13,.67))
    tail=noise(rng,t,439,3735)*np.exp(-34*t)*smooth(t/.013)
    m.put(at+.065,fades(x*.48+tail*.55,.003,.071),level-5.2,p)
    if ice:
        snow=tline(.224)
        skin=noise(rng,snow,761,6420)*.48+noise(rng,snow,317,1745)*.72
        skin*=np.exp(-snow*15.4)*np.clip(1.+warble(rng,snow,.0037)*.69,.18,2.95)
        m.put(at-.006,fades(skin,.001,.036),level-1.9,p,reflections=(-19,.68))
        for i in range(3):
            f=rng.uniform(1308,4167)
            g=ring(rng,.18,f,.018,.12)
            m.put(at+.011+i*rng.uniform(.021,.033),g,level-13.2-rng.uniform(0,7.7),p,reflections=(-17,.54))
        frost(m,at-.135,.35,level-6.41,(p,p+.098),seed+38)
    else:
        t=tline(.25)
        leather=noise(rng,t,288,2600)*smooth(t/.064)*np.exp(-t*8.5)
        m.put(at-.116,fades(leather,.019,.092),level-10.1,p)
def strain(m,at,d,level=-35,p=.1,seed=8):
    rng=rand(seed);t=tline(d);v=t/d
    sig=np.zeros_like(t)
    for k in [91.,146.,214.,301.,415.]:
        shift=1+.031*warble(rng,t,.083)+.18*v
        sig+=osc(k*shift)*(.76+.32*warble(rng,t,.028))
    sig+=noise(rng,t,264,2100)*.715
    m.put(at,fades(sig*(.45+.55*v),.22*d,.24*d),level,p,reflections=(-16,1.4))
def pressure(m,at,level=-31,p=0.):
    t=tline(.24)
    for i,z in enumerate((0,.21)):
        x=filter_(np.sin(TAU*59*t)*np.exp(-t*28)+.46*np.sin(TAU*86*t)*np.exp(-t*43),24,99)
        m.put(at+z,fades(x,.014,.04),level-i*2.2,p)
