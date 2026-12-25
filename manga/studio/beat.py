"""Foley details keyed to the acoustic storytelling, not to automatic page changes."""
from base import CACHE
from desk import *
from foley import frost, foot, hit, cut, steam, gravel
from water import ring, cloth, chain
def rivet(m,t0,pan,level,seed=1):
    rng=rand(seed)
    # Initial head pops, the shaft rings, two asymmetric bounces die away.
    for i,(t,p,tune) in enumerate(((0,pan,1),(.155,pan-.122,1.088),(.234,pan-.24,.955))):
        air=ring(rng,.428,760*tune,.087,.73)
        th=tline(.136)
        x=(osc(274+162*np.exp(-37*th))+.88*noise(rng,th,420,2726))*np.exp(-77*th)
        m.put(t0+t,air,level-3.7-i*4.24,p,reflections=(-12.8,1.1),seed=seed+i)
        m.put(t0+t-.004,fades(x,.0014,.052),level-1.5-i*5,p)
def detail():
    m=Stage(211)
    # A heel skids. The wet chain hits the stones under a bent shoulder.
    rng=rand(358)
    def scuff(at,pan,lev,j):
        t=tline(.315)
        grit=.71*noise(rng,t,160,650)+noise(rng,t,1344,4600)*.59
        z=osc(378+137*np.sin(t*11)+21*warble(rng,t,.011))*.122
        m.put(at,fades((grit+z)*(.85+.27*warble(rng,t,.013)),.053,.104),lev,pan,reflections=(-16,1.03),seed=804+j)
    scuff(21.44,(-.36,-.62),-34.37,1)
    cloth(m,21.757,.49,-.4,-36.08,477)
    frost(m,23.073,.693,-35.12,(-.35,.53),301)
    # A detached sleeve whistles, the foot slides like a skater.
    scuff(38.776,(.82,.38),-36.23,3)
    cloth(m,39.07,.58,.66,-36.82,436)
    # Tiny foreshadowing of the bowl and the spoon, in the mess hall.
    m.put(89.893,ring(rand(540),.792,831,.124,.16),-40.82,.45,reflections=(-12,1.44))
    for i,t in enumerate([90.42,90.535,90.621,90.664]):
        m.put(t,ring(rand(747+i),.414,845+i*6.4,.081,.14),-39.13-i,.3,reflections=(-13,1.63))
    # Steel that won't bear his weight. One rivet first, others follow.
    rivet(m,137.731,.57,-34.19,943)
    rivet(m,146.173,.384,-32.12,782)
    cloth(m,146.535,.632,.66,-37.36,120)
    for i,t in enumerate((147.047,147.239,147.307,147.462,147.58,147.731,147.908)):
        rivet(m,t,.854-.195*i,-36.14-i*.48,897+i)
    # A return path under the wharf: boiling water goes right to left.
    for i in range(10):
        t=tline(.196)
        z=osc((264+47*i)*(1+1.9*(1.-np.exp(-28*t))))*np.exp(-t*42)
        z+=.486*noise(rng,t,217,2881)*np.exp(-t*49)
        m.put(154.919+i*.138,fades(z,.003,.024),-40.36+i*.345,.76-i*.16,reflections=(-16,.95))
    return m.arr
