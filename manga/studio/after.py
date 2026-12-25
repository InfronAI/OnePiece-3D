"""Second knock. A 27-second present-day epilogue, with a short new acoustic cue."""
from base import CACHE, HERE, OUT
from desk import *
from water import air, shore, ring, cloth, ship,chain
from foley import foot, strain, drop, frost
from watch import bowl
import acoustic as band
from overture import midi
from concurrent.futures import ThreadPoolExecutor
band.CACHE=CACHE/'takes'
band.TMP=CACHE
DUR=27
CUT=209
LENGTH=CUT+DUR
def score():
    # The last note of the departing ship is A3. The next major third
    # is delayed until the answering footsteps on the opposite shore.
    n=[]
    def pair(t,notes,vel,dur=2.9,ch=10,roll=.071):
        for i,key in enumerate(notes):
            n.append((round(t+roll*i,3),ch,dur,key,vel-i))
    pair(2.94,[64,59],36,2.12,10,.471)
    pair(4.741,[62],34,1.82)
    pair(6.6,[52,57],31,1.98)
    pair(11.28,[45,52,57],44)
    pair(11.519,[64],39,2.64)
    pair(11.618,[45],34,3.14,0)
    pair(12.54,[59],37,1.22)
    pair(13.216,[62],36,1.69)
    pair(14.846,[41,48,52],40,2.68)
    pair(15.39,[57],37,1.49)
    pair(15.284,[48],39,2.95,0)
    pair(16.307,[60],38,1.12)
    pair(17.012,[64],42,1.04)
    pair(18.52,[38,45,52,57],40,2.97)
    pair(18.629,[45],41,3.06,0)
    pair(18.79,[69,64,62],38,2.48,4,.22)
    pair(19.816,[61],34,2.67)
    pair(21.999,[33,45,52,57],37,3.01,10,.122)
    pair(22.193,[64],31,3.18,4)
    return sorted(n)
def play(acquire=False):
    n=score()
    dest=HERE/'dialogue'/'SecondKnock.mid'
    midi(n,path=dest,tempo=[(0.,900000)],marks=[(0.,'Desk'),(9.838,'Second knock'),(11.28,'Snow'),(21.999,'Dawn')],total=DUR,name='HALF A STEP / Second knock')
    if acquire:
        # Select only the articulations used here. No general download.
        bank={}
        counts={}
        for a,ch,d,key,v in n:
            code=band.CODES[ch]
            idx=counts.get((code,key),0)
            it=band.choose(code,key,v,idx)
            counts[(code,key)]=idx+1
            bank[it['sha']]=it
        band.CACHE.mkdir(exist_ok=True)
        print(len(bank),'samples,',sum(x['size'] for x in bank.values())//1000,'KB',flush=True)
        with ThreadPoolExecutor(4) as th:
            list(th.map(band.receive,bank.values()))
    band.perform(n,DUR,'Knock')
    x,_=pcm(CACHE/'Knock.wav')
    return fades(norm(band.room(x),-36.87),.37,1.82)
if __name__=='__main__':wavfile.write(CACHE/'musicTail.wav',SR,play(True))

def pencil(m,start,seed,dbfs=-39.3):
    rng=rand(seed)
    strokes=[(0,.14),(.194,.094),(.308,.226),(.616,.114),(.943,.194),(1.208,.24),(1.498,.082),(1.735,.334)]
    for i,(t0,d) in enumerate(strokes):
        t=tline(d);u=t/d
        paper=noise(rng,t,716,2780)+.42*noise(rng,t,3140,6800)+.44*noise(rng,t,185,724)
        edge=.64+.21*warble(rng,t,.006)
        drag=osc(727+113*u+22*warble(rng,t,.019))*.32
        env=smooth(t/.02)*smooth((d-t)/.034)
        m.put(start+t0,fades((paper+drag)*edge*env),dbfs-rng.uniform(1.1,3.1),.32-.26*t0,reflections=(-21.3,.56))
        m.put(start+t0-.008,ring(rng,.097,513,.014,.12),dbfs-8.2,.29-.27*t0)

def desk_hit(m,t0,p,level,j=0):
    # The short attacks share the spacing of the two taps on the steel railing.
    rng=rand(667+j)
    t=tline(.374)
    body=np.zeros_like(t)
    for i,(f,z,tau) in enumerate(((159,.6,32.),(198,.68,25.),(357,.34,59.),(763,.24,44.),(1232,.106,62.))):
        body+=osc(f*(1.0+.024*np.exp(-t*36)-j*.014))*np.exp(-t*tau)*z
    body+=noise(rng,t,97,532)*np.exp(-t*52)
    x=noise(rng,t,1300,4855)*np.exp(-t*181)+.72*noise(rng,t,421,1104)*np.exp(-t*65)
    m.put(t0,fades(body+.78*x,.0015,.029),level,p,reflections=(-13.3,.94),seed=688+j)
    m.put(t0+.022,ring(rng,.59,810.74,.095,.23),level-17.24,.55)
    m.put(t0+.028,ring(rng,.31,1706,.038,.18),level-19.1,.57)
def tail():
    m=Stage(DUR)
    air(m,-.24,12.21,-49.16,.23,409)
    # The ship whistle seeps through a closed office window. Hand, nib and paper.
    ship(m,.624,1.35,-47.6,-.66,108.42,588)
    cloth(m,1.008,.68,.24,-46.58,121)
    pencil(m,1.943,824,-43.39)
    desk_hit(m,4.486,.073,-37,2)
    cloth(m,4.983,.939,.247,-42.67,427)
    rng=rand(400)
    t=tline(.439)
    flutter=.7+.28*warble(rng,t,.021)
    leaf=noise(rng,t,488,842)*.52+noise(rng,t,1031,6930)*.89
    m.put(5.211,fades(leaf*flutter,.149,.175),-41.35,(-.11,.37))
    # Chair and breath before the hand goes to the desk of its own accord.
    strain(m,6.762,1.407,-47.61,.44,539)
    cloth(m,8.19,.606,.18,-42.3,535)
    desk_hit(m,9.615,.29,-30.06,0)
    desk_hit(m,9.838,.25,-31.11,1)
    # Last drop becomes the moving sea on the other coast.
    bowl(m,10.723,4,-35.23)
    air(m,10.91,16.09,-44.04,1.49,561)
    shore(m,11.19,15.44,-40.88,4.11,636)
    # The halyard brushes the mast. He wakes before a second knock.
    chain(m,11.388,-47.86,-.722,422,(0,.173),1.4)
    desk_hit(m,11.712,-.545,-32.82,3)
    cloth(m,12.476,.844,-.45,-41.18,601)
    m.put(12.96,ring(rand(413),.27,782,.041,.31),-43.72,-.22)
    cloth(m,14.212,.586,-.496,-43.71,855)
    frost(m,15.128,1.136,-37.64,(-.34,.224),445)
    # The first stride stops an instant before it lands.
    foot(m,16.217,-.276,-30.29,False,901)
    foot(m,17.396,-.387,-31.13,True,902)
    for j,t0 in enumerate([18.233,18.99,19.703,20.411,21.172,21.913,22.679,23.49]):
        foot(m,t0,-.413-.047*j,-33.1-1.216*j,j%2==1,903+j)
    ship(m,20.978,1.99,-38.03,.561,109.31,246)
    chain(m,24.122,-41.64,.664,945,(0,.119),1.14)
    return fades(m.arr,.86,1.75)
