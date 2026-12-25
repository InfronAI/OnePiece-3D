"""New stereo scenes for the long audio edition. Small sounds tell the action between the original cuts."""
from desk import *
from foley import *
from lines import actors,selected
from water import air,shore,chain,cloth
from listening_extra import SPAN

def drizzle(m):
    """Rain travels from the street to a corrugated metal roof."""
    rng=rand(7545)
    t=tline(9.18)
    for j,p in enumerate([-.91,.81]):
        gusts=1.+.18*warble(rng,t,.47)+.06*warble(rng,t,.019)
        tone=noise(rng,t,346,1930)*.82+noise(rng,t,1755,7960)*.46
        m.put(0,fades(tone*gusts,.36,1.3),-43.92,p)
        x=np.zeros_like(t)
        for i in range(638):
            a=N(rng.uniform(.02,9.03))
            f=rng.uniform(807,4498)
            d=tline(.074)
            k=(.38*osc(f*(1.+.22*smooth(d/.021)))+rng.normal(size=len(d)))*np.exp(-d*139)
            x[a:a+len(k)]+=fades(k,.0006,.014)*rng.random()**1.8
        m.put(0,fades(filter_(x,921,10674)*gusts,.14,1.5),-49.73,p)

def pin(m,at,z,i):
    cut(m,at-.315,.371,-30.5,(.93*z,-.8*z),.56,13+i,.6)
    hit(m,at,-32.32-1.*i,-.62*z,'iron',.76+.094*i,92+i)
    frost(m,at+.007,.48,-34.2,(-.58*z,-.171*z),291+i)

def boot(m,at,p,seed,dbfs):
    rng=rand(seed)
    t=tline(.412)
    u=.63*noise(rng,t,61,247)*np.exp(-t*14)
    for t0,f,speed,amp in [(0.,891,60,.25),(.069,1046,25,.29),(.13,1308,32,.22)]:
        v=noise(rng,t,.41*f,3.2*f)*np.exp(-t*speed)
        h=np.maximum(0,.63+warble(rng,t,.006))
        u+=np.roll(v*h*amp,N(t0))
    m.put(at,fades(u,.006,.085),dbfs,p,reflections=(-18,.78))

def alley(m):
    drizzle(m)
    air(m,-.25,9.33,-42.8,1.39,218)
    weight(m,-.02,2.43,-34.05,.22,109)
    bloom(m,.34,1.12,-34.7,(-.58,.115),422)
    for i,t in enumerate([1.534,1.869,2.071]):pin(m,t,-.65+.23*i,i)
    chain(m,2.187,-41,.37,512,(0,.071,.241),.754)
    # The wet sleeve hits the steel twice.
    for j,t in enumerate([3.23,3.673]):
        cloth(m,t,.33,.29,-37.41-j,128+j)
        hit(m,t+.195,-44.84-j*.8,.36,'flesh',.462,218+j)
    strain(m,4.034,1.27,-39.13,.204,904)
    molten(m,4.186,3.727,-32.63,.619,733)
    foot(m,5.387,.569,-33.36,seed=951)
    cut(m,5.532,1.341,-26.14,(.86,-.83),1.76,177,.431)
    steam(m,6.025,1.742,-33.45,-.467,419)
    hit(m,6.357,-30.53,-.68,'stone',1.2,487)
    weight(m,6.431,2.387,-29.71,.09,644)
    gravel(m,6.44,2.6,-.63,-36.93,661,1.3,.5)
    # Snow absorbs the street abruptly. One escape route, two directions.
    air(m,8.321,9.95,-42.98,1.4,7872)
    for j,at in enumerate([9.484,9.932,10.322,10.69,11.045,11.49,12.063]):
        boot(m,at,.61-.216*j,1254+j,-34.5-.472*j)
    cloth(m,11.969,.521,-.45,-40,927)
    hit(m,12.918,-36.25,.644,'ice',.571,314)
    cloth(m,13.604,.48,-.39,-41.5,866)
    frost(m,14.415,1.97,-35.41,(.92,-.277),63)
    bloom(m,14.993,2.715,-32.691,(.74,-.82),265)
    strain(m,15.97,1.984,-36.06,-.432,227)
    weight(m,16.156,2.214,-35.16,.31,837)

def skylight(m):
    shore(m,-.8,11.5,-37.93,3.268,4421)
    air(m,-.1,10.82,-42.9,1.21,2332)
    molten(m,-.08,3.984,-33.33,.62,140)
    # Superheated crust forms just ahead of each boot and disintegrates after it.
    for j,(at,p) in enumerate([(1.06,.876),(2.226,.68),(3.374,.51),(4.202,.30),(4.954,.14),(5.529,-.064),(6.014,-.25)]):
        g=-39.2+j*.911
        d=.75+.084*j
        steam(m,at-.441,d,g-.76,p-.095,2387+j)
        foot(m,at,p,g+2.16,seed=3271+j)
        hit(m,at+.085,g-1.2,p,'stone',.54+.076*j,3281+j)
        if j%2==0:breaker(m,at+.31,d,g-.22,(p-.11,p+.325),720+j)
    cut(m,6.119,1.273,-29.906,(.839,-.39),1.18,911)
    frost(m,6.322,.84,-35.13,(-.82,-.21),544)
    hit(m,6.977,-24.73,-.174,'ice',1.371,3332)
    boom(m,7.025,-27.14,.21,1.033,4263)
    breaker(m,7.336,2.68,-29.71,(-.69,.574),4791)
    steam(m,7.69,2.79,-33.24,.481,663)
    # Breath crystallises; the blade rings against the forearm. Momentary lull.
    air(m,9.71,12.37,-44.03,1.27,4891)
    bloom(m,11.017,1.561,-35.84,(-.56,.24),2242)
    frost(m,11.243,1.182,-35.36,(-.26,-.63),549)
    cut(m,12.652,.957,-30.092,(-.68,.543),.81,2427,.47)
    hit(m,13.239,-29.21,.27,'ice',.746,4371)
    m.put(13.255,ring(rand(561),1.657,749,.414,.71),-39.57,.401,reflections=(-13.4,1.85))
    t=tline(1.462)
    flake=np.sin(TAU*(1064*t+245*np.sin(t*1.42)))+.38*np.sin(TAU*(1292*t+242*t*t))
    m.put(13.498,fades(flake,.215,.882),-48.41,(.326,-.55),reflections=(-15.1,1.28))
    air(m,14.131,1.74,-47.69,.829,3353)
    cut(m,15.336,.684,-28.24,(-.583,.161),1.37,1737)
    hit(m,15.821,-23.726,.201,'flesh',1.34,4329)
    weight(m,15.854,2.51,-27.746,.012,446)
    # A sloping glass roof bears the impact, cracks progressively and gives way.
    hit(m,16.557,-33.516,.474,'iron',1.192,8331)
    strain(m,16.613,1.942,-34.346,-.213,4463)
    frost(m,17.453,1.128,-36.543,(.26,-.746),517)
    hit(m,18.476,-28.691,-.17,'ice',1.52,9781)
    weight(m,18.521,3.472,-29.952,.018,1473)
    for j,p in enumerate([-.66,-.271,.25,.676]):
        gravel(m,18.521+j*.087,2.952,p,-36.09-j,1437+2*j,1.83,.92)
        rng=rand(951+j*20)
        for z in range(20):
            at=rng.uniform(18.563,21.54)
            mode=ring(rng,.385,rng.uniform(850,3750),.034,.54)
            m.put(at,mode,-44.63-8*(at-18.563)/2.96-rng.uniform(0,6),p+rng.uniform(-.22,.22))
    cut(m,18.638,1.75,-34.62,(-.65,.391),1.816,308)
    hit(m,19.892,-29.462,.45,'iron',1.367,5464)
    hit(m,20.453,-31.62,-.436,'stone',1.153,5534)
    cloth(m,20.759,.88,-.437,-38.56,7514)

def split(name,take=None):
    stage=Stage(SPAN[name])
    (alley if name=='Wake' else skylight)(stage)
    cast=Stage(stage.dur)
    stock={r['id']:r for r in actors()}
    extras={
      'Wake':[(1.095,'k02',-31.12,-.35,1.04),(5.231,'s01',-25.835,.421,.945),
              (5.941,'k05',-27.65,-.356,1.04),(13.421,'s03',-34.67,-.461,1.02)],
      'Glass':[(5.977,'s02',-27.3,.291,1.11),(6.884,'k02',-26.76,-.258,.996),
               (10.57,'k11',-31.686,-.465,.972),(12.643,'k05',-26.73,-.346,.922),
               (15.715,'s03',-25.386,.15,.914),(18.762,'k08',-29.94,-.25,1.08)]}
    for at,k,lev,pos,spd in extras[name]:
        r=dict(stock[k],db=lev,rate=spd)
        x=selected(r)
        if take is not None:at,x=take(k,at,x)
        if x is not None:cast.put(at,x,p=pos,reflections=(-15.135,1.183))
    return fades(stage.arr,.058,.153),fades(cast.arr,.067,.161)
