"""The approach, the snag and the wrist release. Spot in seconds against edit.json."""
import wave, math
from pathlib import Path
import numpy as np
from scripts.sound import Score,SR
here=Path(__file__).resolve().parent
n=302
score=Score(n/24)
T,N,P=score.time,score.noise,score.play
rng=np.random.default_rng(23274)
S=lambda f:np.sin(2*np.pi*f)
t=T(n/24)
def curve(t,*points):
    a,b=zip(*points)
    return np.interp(t,a,b)
def env(t,hz=8):
    return np.exp(-t*hz)
def water(at,duration,amp,pan):
    x=T(duration)
    f=N(x,125)+.86*N(x,540)+.36*N(x,3300)+.16*N(x,9500)
    P(at,f*amp*(.48+.13*N(x,23)+.25*S(1.25*x))*np.sin(np.pi*x/duration)**1.36,pan)
def bead(at,hz,pan,vol):
    x=T(.115)
    P(at,(S(hz*x*(1+.75*x/.12))+.64*N(x,8000)*env(x,90))*vol*x*205*env(x,87),pan)
def sprinkle(at,duration,pan,vol,num):
    for _ in range(num):
        k=rng.uniform()
        bead(at+k*duration,rng.uniform(670,2800),pan+rng.uniform(-.34,.34),vol*rng.uniform(.18,1)*np.sin(k*np.pi))
def snap(at,amp,pan,base):
    x=T(.31)
    f=(N(x,14200)*env(x,81)+.38*N(x,1220)*env(x,23)+S(base*x+2.45*(1-env(x,75)))*env(x,41))
    P(at,f*amp,pan)
def rub(at,duration,vol,pan,pitch=145):
    x=T(duration)
    rub=(.85*N(x,6600)+.8*N(x,1090)+.82*S(pitch*x+.21*N(x,21)))*np.maximum(.025,.5+.55*N(x,71)+.09*S(11*x))
    P(at,vol*rub*np.sin(np.pi*x/duration)**1.35,pan)
def ring(at,base,vol,pan,rate):
    x=T(2.7)
    f=sum(S(base*j*x)*env(x,rate*(j**.5))/(j**.75) for j in [1,1.48,2.38,3.8,5.71])
    P(at,vol*f*(1-env(x,250)),pan)
# Harbor perspective. The audience drops below water as the second hand reaches down.
score.wind()
for at,dur,vol,pan in [(-.6,2.9,.056,-.73),(.92,2.65,.08,.64),(2.35,3.39,.124,-.54),(3.78,1.97,.092,.21),
                         (5.03,1.07,.04,.4),(6.43,1.63,.127,-.38),(7.66,1.88,.063,.48),
                         (9.21,1.43,.061,-.5),(10.09,2.3,.054,.35),(11.37,1.86,.033,-.68)]:
    water(at,dur,vol,pan)
# Hull motor accelerates, stalls, then creaks.
phase=np.cumsum(curve(t,(0,34),(4.8,43),(6.54,45),(7.1,20),(12.6,23)))/SR
load=curve(t,(0,.02),(1,.04),(1.48,.12),(4.5,.094),(5.92,.071),(6.67,.138),(7.1,0),(12.6,.014))
P(0,(.8*S(phase)+.54*S(phase*2)+.35*S(phase*3.002)+.23*S(phase*4)+.24*N(t,170))*load,.33,True)
# First sound on black, sustained tension, twang, shouted warning.
for j in range(11):snap(.041+j*j*.0026,.178 if not j else .031,rng.uniform(-.4,0),rng.uniform(300,1300))
rub(.13,.81,.047,-.31,220)
x=T(1.02)
P(.073,(.075*S(145*x+55*x*x+.3*S(8*x))+.054*N(x,900))*np.sqrt(x)*(1+.45*N(x,35)),.16)
snap(.81,.232,.14,462)
bead(1.015,1480,.48,.15)
sprinkle(.891,.42,.23,.064,12)
sprinkle(1.11,1.45,-.65,.034,40)
rub(1.25,.51,.094,.17)
score.sweep(1.166,.35,.182,1)
ring(1.352,186,.047,.22,4)
rub(2.285,.53,.108,.33,123)
v=np.fromfile(here.parent/'short10_v01/work/voice.f32',np.float32)
v=.55*v/max(.001,np.max(abs(v)))
x=T(len(v)/SR); v*=np.clip((x[-1]-x)*43,0,1)
CALL=2.025
for at,vol,pan in [(CALL,1,.18),(CALL+.077,.098,-.42),(CALL+.199,.055,-.52)]:P(at,vol*v,pan)
score.sweep(2.786,.443,.43,1)
# Snag and palm slamming into iron.
rub(2.5,.32,.12,.25)
snap(2.78,.34,.27,156)
score.blow(2.807,.52,.33)
ring(2.84,154,.051,.3,5)
sprinkle(3.4,1.5,.15,.06,34)
score.sweep(4.073,.28,.35,-1)
score.blow(4.117,.79,-.51)
ring(4.122,322,.127,-.48,5.02)
for z in (0,.033,.066,.109):
    rub(4.211+z,.414,.045,-.44,980+z*2880)
    snap(4.259+z*3,.083,-.3,1501)
# Waterline implosion and ice crawling back along the hull.
score.fx*=curve(t,(0,1),(5.12,1),(5.45,0),(6.31,.03),(6.6,1))[:,None]
score.bed*=curve(t,(0,1),(5.23,1),(5.5,.16),(6.44,.22),(6.54,1),(6.82,.2),(7.6,.05),(8,.18),(9.38,.5),(10.7,.4),(12.6,.16))[:,None]
x=T(1.62)
P(5,(.116*N(x,85)+.115*S(52*x-7*x*x))*np.sin(np.pi*x/1.62),0)
sprinkle(5.36,.78,-.02,.121,26)
bead(5.58,700,.19,.245)
bead(5.84,440,-.15,.16)
ring(6.077,1308,.067,-.05,2.8)
for j in range(41):
    k=rng.uniform()
    snap(6.24+.798*k,.058+.035*k,k*1.6-.8,900+k*2300)
score.sweep(6.99,.773,.55,-1,True)
score.blow(7.013,1.12,.045,True)
ring(7.124,66,.152,-.22,1.28)
ring(7.27,192,.078,.28,1.72)
for at in (7.306,7.376,7.52,7.695):
    ring(at,rng.uniform(1400,4200),.036,rng.uniform(-.63,.61),4)
# Catch.  Heat runs along one inch of the cable, then it breaks and recoils.
score.sweep(7.95,.395,.36,-1)
rub(7.78,.416,.091,-.25,104)
snap(8.03,.20,-.25,99)
score.blow(8.047,.49,-.22)
rub(8.186,.573,.084,-.09)
score.furnace(8.52,.784,.61)
for j in range(21):
    k=rng.uniform()
    snap(8.662+.59*k,.054,-.41*k,1740)
# Rope and the jacket have distinct directions and peaks. No second body impact.
BREAK=9.2083
snap(BREAK,.46,-.07,259)
score.blow(BREAK+.014,.52,-.21)
x=T(.275)
P(BREAK+.018,(.063*N(x,6150)+.11*N(x,1340)+.14*S(851*x-1088*x*x))*np.sin(np.pi*x/.275)**1.2, np.linspace(.03,-.91,len(x)))
ring(BREAK+.243,490,.036,-.79,6)
sleeve=9.77
x=T(.58)
P(sleeve-.13,.082*(N(x,3260)+.7*N(x,280)+.45*N(x,7870))*np.sin(np.pi*x/.58)**1.5, np.linspace(-.21,.46,len(x)))
rub(sleeve+.2,.271,.06,-.19,122)
for j in range(4):ring(sleeve+.15+j*.028,1070+j*287,.011,-.34,10)

for i in range(13):
    snap(10.183+rng.uniform(0,.437),.027,rng.uniform(-.66,.78),rng.uniform(600,2800))
x=T(.468)
P(10.53,.161*(.56*N(x,1500)+.74*N(x,800)+.26*N(x,4150))*np.sin(np.pi*x/.468)**1.22,.55)
# The last little noise is the loose end falling from the wrist.
for j in range(4):rub(11.018+j*.166,.16,.051,-.18,124+j*15)
rub(11.664,.351,.087,-.15,226)
snap(12.244,.128,.03,364)
bead(12.33,1310,.47,.09)
bed=score.bed*.69
mix=score.fx+bed
mix*=curve(t,(0,0),(.01,1),(12.34,1),(302/24,0))[:,None]
out=np.tanh(1.79*mix)*.90
assert len(out)==604000
