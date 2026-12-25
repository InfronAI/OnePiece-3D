"""Independent sound effects and score for the uninhabited island film. No dialogue bus."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'studio'))
from desk import *
from lines import TMP
from water import shore,ship,air,chain,ring
from foley import hit,weight,boom,gravel,cut,steam,molten,bloom,breaker,drop,strain,frost
from master import loudness,limit
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from passage import WORLD,DURATION

def signal_buoy(m,at,p,level,seed=181):
    rng=rand(seed)
    t=tline(2.79)
    out=0.
    for k,g in zip([.5,1.,1.198,1.493,1.981,2.69,3.21,5.31],[.32,1.,.107,.271,.29,.235,.08,.051]):
        freq=444.1*k
        ph=rng.uniform(0,TAU)
        s=np.sin(TAU*freq*t+ph)+.34*np.sin(TAU*freq*1.0039*t)
        out+=g*s*np.exp(-t*(1.32+.94*k))
    m.put(at,fades(out,.003,.26),level,p,reflections=(-10.,2.53),seed=seed)
def groan(m,at,d,pan,level,seed):
    rng=rand(seed)
    t=tline(d)
    u=t/d
    g=smooth(u*4.71)*smooth((1.-u)*6.82)
    glide=1.08+.19*np.sin((u+.02)*4.71)+warble(rng,t,.096)*.013
    gr=warble(rng,t,.023)
    x=0.
    for f0,amp in ((82,.68),(177,.32),(247,.427),(393,.257),(547,.17),(832,.09)):
        x+=amp*osc(f0*(glide+rng.uniform(-.015,.015))+.46*gr)*g
    p=noise(rng,t,167,654)*.48+noise(rng,t,614,3180)*.19
    m.put(at,fades((x+p*g)*(.84+.26*gr)),level,pan,reflections=(-11.7,1.9))
def falling(m,at,d,p,level,seed):
    rng=rand(seed)
    t=tline(d)
    u=t/d
    gain0=(.12+.82*u**2)*smooth(u*6)*smooth((1-u)*21)
    h=osc(177+266*u**.7+38*warble(rng,t,.12))
    v=filter_(h*noise(rng,t,49,520),153,2254)
    x=(noise(rng,t,53,387)+noise(rng,t,690,2160)*.298+h*.12+v*.58)*gain0
    m.put(at,fades(x),level,p,reflections=(-16.,1.33))
def surf():
    m=Stage(DURATION)
    for v in [(0,12.41,-39.,4.77,951),(10.43,9.36,-40.8,3.46,954),(29.34,6.92,-37.2,2.12,945),
              (39.7,14.62,-39.8,3.59,976),(53.17,5.92,-43.61,3.19,579),(62.74,9.26,-38.42,5.04,541)]:
        shore(m,*v)
    for v in [(0,21.11,-43.,.7,19),(20.31,20.43,-41.9,1.24,25),(40,13.87,-42.,1.05,87),
              (53.3,6.68,-44.7,.87,356),(59.98,12,-41.85,.67,411)]:air(m,*v)
    for t,p,amp in ((1.05,-.51,-36),(3.52,-.41,-43.),(65.4,.64,-39),(68.7,.741,-44)):signal_buoy(m,t,p,amp)
    ship(m,1.69,1.88,-33.57,-.238,110.39,651)
    ship(m,66.36,2.33,-32.83,.344,110.19,997)
    molten(m,21.,10.3,-39.11,.69,318)
    molten(m,33.76,6.86,-38.3,.531,142)
    molten(m,40.51,13.5,-37.11,.69,411)
    molten(m,57.13,11.09,-41.88,.439,711,True)
    m.save(TMP/'isle-bed.wav',.63,1.301)
def submerge(m):
    # The listener passes under the pier with the heat front. Bubbles ring
    # briefly when silt and rust scale detach from successive iron links.
    entry=55.5
    rng=rand(540111)
    for j in range(-6,11):
        at=56.497+(j-9.81)*.0583
        x=.747+.582*math.sin(np.clip(j,0,5)*math.pi/5)+.3657*(min(j,0)-max(j-5,0))
        pan=np.clip(.48*x,-.67,.71)
        for z in range(6):
            d=rng.uniform(.061,.173)
            t=tline(d)
            k=rng.uniform(267,1678)
            # Compressed gas rings up in pitch as bubbles contract.
            v=np.sin(TAU*k*t*(1.+t*rng.uniform(.05,1.92)))
            v+=.118*np.sin(TAU*2.34*k*t)
            v+=noise(rng,t,160,2750)*.273
            y=fades(v*np.exp(-t*rng.uniform(43,124)),.0016,.019)
            m.put(at+rng.uniform(0,.19),y,rng.uniform(-57,-43.78),pan+rng.uniform(-.142,.141))
        tone=ring(rng,.234,174.+.8*j,.052,.51)
        m.put(at,filter_(tone,44,881),-47.74+2.*math.sin(j*.83),pan)
    t=tline(1.51)
    surge=filter_(noise(rng,t,32,186),42,187)*(1+.23*warble(rng,t,.047))
    m.put(entry-.036,fades(surge,.228,.441),-32.354,(.42,-.51))
    hit(m,56.522,-29.993,-.329,'ice',1.243,512)
    frost(m,56.505,.631,-35.76,(-.351,.068),478)
    weight(m,56.532,1.154,-34.235,-.197,451)
    # Roll off the air-borne hiss for one and a half seconds.
    i,j=N(55.288),N(57.232)
    t=np.arange(i,j)/SR
    wet=(smooth((t-55.386)/.174)*smooth((57.117-t)/.167))[:,None]
    v=m.arr[i:j]
    v[:]=v*(1.-.92*wet)+filter_(v,32,1317,3)*wet*.81

def events():
    m=Stage(DURATION)
    # Pull, make fast, freeze.
    groan(m,3.18,2.23,(-.63,.14),-42.6,785)
    chain(m,5.34,-40.,-.46,53,(0,.134,.32),1.2)
    chain(m,6.42,-35.1,-.27,58,(0,.109,.24,.28,.51),1.07)
    strain(m,7.28,1.19,-34.67,.22,273)
    bloom(m,7.84,1.31,-33.1,(-.58,.13),117)
    frost(m,8.06,1.38,-30.53,(-.37,.477),119)
    chain(m,8.312,-32.,-.034,183,(0,.088,.103,.127,.22,.39),1.42)
    hit(m,8.429,-30.88,.043,'ice',.861,37)
    frost(m,8.92,1.67,-35.12,(.33,-.61),46)
    hit(m,10.036,-29.01,-.23,'stone',1.27,624)
    weight(m,10.31,3.34,-29.48,-.14,851)
    breaker(m,10.59,2.63,-33.91,(.22,-.65),177)
    for j in range(6):
        t0=10.48+j*.507
        amp=-31.33-j*.94
        hit(m,t0,amp,-.68+j*.217,'ice',1.31+(.15*j),937+j)
        frost(m,t0,1.21,amp-4.94,(-.57+j*.17,.09+j*.16),913+j)
    cut(m,13.21,1.47,-32.66,(.439,-.39),1.27,65,.554)
    bloom(m,14.06,3.78,-35.1,(-.79,.342),586)
    frost(m,16.27,2.28,-37.85,(-.39,.234),376)
    # A brittle pressure pipe, then a distant series of vents.
    groan(m,17.82,1.38,(.583,.06),-31.05,74)
    strain(m,18.47,.872,-34.7,-.267,768)
    hit(m,19.223,-25.03,.11,'iron',1.116,83)
    steam(m,19.253,2.36,-30.43,-.044,791)
    breaker(m,19.41,1.911,-34.57,(-.54,.484),516)
    weight(m,20.751,3.26,-30.22,.28,581)
    boom(m,22.129,-25.983,.181,1.17,915)
    boom(m,22.716,-30.03,.61,.87,717)
    gravel(m,22.73,2.86,.195,-38.14,167,.671,.32)
    cut(m,23.63,1.28,-34.12,(.65,-.42),1.41,813,.43)
    falling(m,24.19,3.135,(.442,-.09),-29.35,521)
    cut(m,25.46,.946,-33.2,(-.672,-.12),.941,471,.64)
    cut(m,26.32,1.03,-29.7,(.47,.051),1.37,358,.76)
    boom(m,27.244,-23.76,.14,1.46,872)
    gravel(m,27.32,3.04,.135,-32.55,314,.941,.78)
    boom(m,28.357,-28.51,-.28,.869,941)
    groan(m,28.433,1.07,(-.413,.456),-35.1,1245)
    hit(m,29.32,-30.4,.33,'stone',1.23,58)
    # The flood crosses frame from the lower edge to the channel.
    breaker(m,29.66,3.63,-28.63,(-.136,.38),614)
    breaker(m,30.71,2.079,-34.06,(.67,-.626),863)
    weight(m,30.43,2.785,-32.73,.03,64)
    cut(m,31.21,.86,-34.87,(.36,-.746),1.11,414,.79)
    hit(m,31.83,-31.23,.344,'iron',1.76,623)
    bloom(m,32.372,2.176,-32.37,(-.46,.13),229)
    for j in range(4):
        a=33.25+j*.47
        hit(m,a,-30.57-j*.83,-.681+j*.24,'ice',1.38,186+j)
        frost(m,a-.181,1.63,-35.48,(-.79,.47),526+j)
    boom(m,36.166,-26.08,.026,1.33,186)
    steam(m,36.247,4.31,-29.81,.18,151)
    breaker(m,36.47,3.45,-34.19,(.23,-.61),366)
    weight(m,38.153,2.471,-33.388,-.238,484)
    # Night resolves to iron, stone and water.
    hit(m,41.33,-40.21,.696,'stone',1.683,234)
    drop(m,42.433,-40.061,-.725,412)
    steam(m,43.735,2.78,-38.431,.691,811)
    # The two fronts meet in the middle, with a second pressure release after the cut.
    frost(m,44.316,3.36,-34.5,(-.767,-.04),651)
    strain(m,45.565,2.93,-34.38,.187,22)
    molten(m,45.384,2.383,-35.96,.538,4627)
    cut(m,46.524,1.369,-34.17,(-.582,-.035),.843,131,.786)
    cut(m,46.756,1.163,-34.89,(.646,.046),1.429,129,.717)
    hit(m,47.678,-28.2,-.006,'ice',1.134,817)
    steam(m,47.598,1.674,-32.51,.042,8164)
    weight(m,47.741,1.69,-33.72,-.027,5182)
    hit(m,48.657,-33.04,.161,'iron',.902,1761)
    frost(m,48.62,1.167,-38.797,(.074,-.541),1664)
    gravel(m,48.716,.887,-.165,-39.91,1491,.853,.516)
    groan(m,47.614,1.805,(.718,-.113),-30.147,362)
    cut(m,48.349,1.238,-32.314,(-.59,.712),1.182,891,.81)
    hit(m,49.302,-26.49,-.42,'iron',1.428,571)
    boom(m,49.432,-25.73,.315,1.135,512)
    hit(m,49.808,-29.05,.38,'iron',1.256,581)
    gravel(m,49.823,2.968,.131,-36.22,817,.954,.78)
    groan(m,49.941,1.699,(-.34,.49),-33.57,816)
    breaker(m,51.365,2.56,-26.62,(.15,-.64),612)
    breaker(m,51.812,2.113,-30.39,(-.094,.725),137)
    hit(m,51.739,-29.01,.21,'iron',1.769,122)
    # The change in perspective is heard first.
    chain(m,54.073,-35.47,-.562,412,(0,.041,.133,.186),.95)
    molten(m,54.2,2.973,-32.51,.061,64)
    for j in range(12):
        chain(m,54.26+.173*j,-43.05+3.1*math.sin(j*.21),-.701+j*.12,761+j,(0,.031),1.+.038*j)
    steam(m,55.018,1.92,-35.3,.328,324)
    submerge(m)
    weight(m,57.413,2.56,-35.,.438,714)
    groan(m,58.145,2.634,(.4,-.364),-36.7,229)
    hit(m,59.26,-29.106,.23,'stone',1.552,518)
    gravel(m,59.817,2.74,.12,-38.1,471,.612,.16)
    falling(m,60.716,1.39,(.64,-.23),-34.4,686)
    boom(m,62.083,-27.46,-.058,1.69,741)
    hit(m,62.196,-31.67,-.321,'stone',1.74,783)
    gravel(m,62.315,2.971,-.21,-36.96,415,.64,.52)
    weight(m,63.147,3.87,-36.723,-.46,851)
    print('Sound cues',m.count,flush=True)
    m.save(TMP/'isle-fx.wav',.04,.19)
def mixdown():
    src=WORLD/'Dawn.flac'
    score=TMP/'isle-theme.wav'
    sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',str(src),'-c:a','pcm_f32le',str(score)],check=True)
    y=np.zeros((N(DURATION),2),'f')
    for a,db0 in [('isle-bed',.56),('isle-fx',-.35),('isle-theme',.93)]:
        src=TMP/(a+'.wav')
        arr=wavfile.read(src,mmap=True)[1]
        assert arr.shape==y.shape
        y+=arr*float(gain(db0))
    y=filter_(y,27)
    block=SR//200
    val=(np.max(abs(y),axis=1).reshape(-1,block)**2).mean(axis=1)
    rms0=np.sqrt(np.maximum(0.,uniform_filter1d(val,12)))
    duck=uniform_filter1d(maximum_filter1d(np.maximum(0.,db(rms0)+17.2)*.53,14),24)
    y*=np.repeat(gain(-duck).astype('f'),block)[:,None]
    output=TMP/'Coast.wav'
    wavfile.write(output,SR,y)
    pre=loudness(output)
    boost=-16.82-pre['LUFS']
    print('Before limiting',pre)
    for k in range(4):
        z=limit(y,boost,-2.28)
        wavfile.write(output,SR,z)
        final=loudness(output)
        print('Print',k+1,final)
        if final['dBTP']>-1.78:
            boost+=-1.98-final['dBTP']
        elif abs(final['LUFS']+16.82)>.21:
            boost+=-16.82-final['LUFS']
        else: break
    encode(output,WORLD/'Coast.flac',['-metadata','title=海峡初生 · 双声道混音'])
    encode(score,WORLD/'Dawn.mp3',['-metadata','title=海峡初生 · 原创配乐','-af','volume=8.17dB'])
    print('Final',loudness(WORLD/'Coast.flac'))
if __name__=='__main__':
    if '--mix' not in sys.argv:surf();events()
    mixdown()
