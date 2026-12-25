"""The change of watch and the lost hat. Original synthetic voices, two intimate radio scenes.
Run this module directly for the two standalone tracks, or import scene() for the full play.
"""
from desk import *
from coloration import grit
from lines import table,TMP,OUT
from water import air, shore, cloth, ring
from foley import frost, weight, strain, steam, foot, cut, molten, hit, gravel
from listening_extra import SHORT,fill,SPAN
from master import mastering, loudness
TAKES=table('watch')['edits']

def voice(key):
    r=TAKES[key]
    raw,sr=pcm(OUT/'watch'/(key+'.wav'))
    side=r['source'][0].upper()
    v=vocal(raw,sr,r['rate'],side,r['db'],.54 if side=='S' else .14)
    if r['grain']:v=grit(v,r['grain'])
    return v

def actor(m,key,room=True,take=None):
    r=TAKES[key]
    side=r['source'][0].upper()
    v=voice(key)
    at=r['at']
    if take is not None:at,v=take(key,at,v)
    if v is None:return
    if key=='sigh':v=filter_(v,70,2130)
    if key=='smile':v=filter_(v,166,6340)
    m.put(at,v,p=r['pan'],reflections=(-17.22 if room else -19.45,1.27 if room else 1.56),seed=301 if side=='K' else 303)
    if room:
        # A short, high-cut copy reaches the other side through a partition.
        m.put(at+.025,filter_(v,129,1540)*.139,p=-r['pan']*2.8)
    else:
        m.put(at+.266,filter_(v,206,3100)*.123,p=-r['pan']*3.3,reflections=(-9.1,1.07))

def bowl(m,at,i,dbfs):
    """A droplet displaces water and excites the rim and a loose spoon.
    The rim stays in tune; the bubble pitch changes with each drop."""
    rng=rand(473+i)
    t=tline(.715)
    rise=1-np.exp(-78*t)
    base=668+rng.uniform(-109,38)
    mode=osc(base*(1.+rise*.38))*np.exp(-t*66)*.57
    splash=noise(rng,t,539,7110)*.81*np.exp(-t*139)
    splash+=noise(rng,t,133,614)*.688*np.exp(-t*81)
    x=splash+np.roll(mode,N(.009))
    for n,(f,g,d) in enumerate([(836,.154,.126),(839.2,.098,.125),(1626,.061,.092),(2398,.060,.081),(3887,.027,.057)]):
        x+=g*np.sin(TAU*(f*t)+.175*n)*np.exp(-t/d)
    x+=np.roll(osc(2771+32*rise)*np.exp(-t*49),N(.032))*.084
    m.put(at,fades(x,.0008,.051),dbfs-4.26,-.298,reflections=(-10.64,1.62),seed=149)
    if i in [1,4,6]:
        small=osc(base*1.67*(1.+.85*rise))*np.exp(-t*104)
        m.put(at+.096+rng.uniform(-.031,.042),fades(small,.001,.065),dbfs-12,-.231,reflections=(-14,1.15))

def hall(m):
    air(m,-.2,28.3,-47.4,.41,545)
    # A broken skylight and the distant sea. Low ceiling reflections, steel tables.
    weight(m,-.071,2.475,-36.25,-.13,488)
    gravel(m,.075,1.18,.67,-42.2,491,.6,.34)
    cloth(m,.26,.75,-.58,-44.44,410)
    cloth(m,1.17,.764,.49,-47.,432)
    t=tline(.71)
    m.put(1.045,ring(rand(135),.71,341,.149,.63),-44.8,.146,reflections=(-10.3,1.54))
    m.put(1.22,fades(noise(rand(40),t,55,218)*np.exp(-t*22),.01,.084),-41.2,.34)
    cloth(m,2.422,.55,-.45,-51.,417)
    strain(m,6.62,1.458,-49.27,.71,210)
    cloth(m,9.34,.54,.38,-47.9,118)
    cloth(m,12.09,.79,-.43,-50.8,201)
    cloth(m,16.295,.684,-.24,-50.81,202)
    for i,(at,g) in enumerate([(17.087,-39.86),(18.463,-41.23),(19.493,-40.92),(20.809,-40.81),(21.984,-39.56)],1):
        bowl(m,at,i,g)
    cloth(m,22.33,.442,.35,-50.5,222)
    cloth(m,24.21,.841,-.31,-47.82,342)
    # Breathing room after the single call. A chair's leg creaks off to the right.
    strain(m,25.98,1.53,-50.8,.63,604)
    air(m,23.78,4.76,-45.84,1.416,531)

def bridge(m):
    shore(m,-.23,14.65,-40.5,3.72,711)
    air(m,-.26,14.44,-44.66,.985,971)
    molten(m,.105,1.84,-37.84,.61,501)
    cut(m,.774,.864,-32.1,(.86,-.742),1.4,46,.54)
    hit(m,1.687,-29.75,-.52,'ice',1.061,57)
    weight(m,1.732,1.84,-31.1,-.26,41)
    steam(m,1.748,2.997,-33.88,-.4,85)
    gravel(m,1.912,1.36,-.6,-38.18,100,1.24,.83)
    cloth(m,3.032,.723,-.33,-41,108)
    foot(m,6.826,.61,-38.82,seed=415)
    cloth(m,9.926,.729,-.491,-42.45,90)
    # Tap the railing twice. Same steel and length, unequal pressure.
    for j,dt in enumerate([11.142,11.365]):
        x=ring(rand(423+j),.758,242.78-1.57*j,.113,.81)
        m.put(dt,x,-40.2-2.84*j,-.36,reflections=(-11.94,1.926))
        t=tline(.22)
        pulse=noise(rand(177+j),t,75,881)*np.exp(-65*t)
        m.put(dt,fades(pulse,.0017,.047),-37.63-2.31*j,-.369)
    for i in range(3):
        foot(m,11.989+i*.692,-.41+.16*i,-36.98-1.27*i,seed=241+i)
    strain(m,12.212,1.545,-43.72,.27,335)

def split(name,take=None):
    stage=Stage(SPAN[name])
    (hall if name=='Watch' else bridge)(stage)
    cast=Stage(stage.dur)
    for k,r in TAKES.items():
        before=k in {'sigh','K10','S10','K11','S11'}
        if before==(name=='Watch'):actor(cast,k,before,take)
    return fades(stage.arr,.055,.295),fades(cast.arr,.08,.43)
def scene(name,take=None):return sum(split(name,take))
def cut_radio(name,title,src=None):
    dest=TMP/(name+'.wav')
    y=scene(name) if src is None else src
    mastering(filter_(y,26),dest,name)
    meta=['-map_metadata','-1','-metadata','title='+title,'-metadata','album=第十日的汽笛 · 非官方同人广播剧',
          '-metadata','comment=Original Japanese drama with designed synthetic voices.']
    encode(dest,OUT/(name+'.mp3'),meta)
    print(name+'.mp3',loudness(OUT/(name+'.mp3')),flush=True)
if __name__=='__main__':
    cut_radio('Watch','第七日 · 换班')
    cut_radio('Brim','第八日 · 差了半尺')
