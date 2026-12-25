"""Eight scene-specific source edits, not a speaker model. Work only with local recordings."""
from base import HERE, CACHE, OUT, base
from desk import *
from master import mastering, loudness
import json
# k, original in/out, session absolute in, dB active power, position, early reflections, size, jp, zh.
CUES=[
 ('K13',4.936,6.646,34.905,-16.49,-.302,-16.1,1.19,'アイスブロック・両棘矛！','冰块·两棘矛！'),
 ('S13',69.312,70.469,39.697,-16.33,.272,-15.94,1.04,'大噴火！','大喷火！'),
 ('K14',25.751,26.810,50.566,-17.28,-.191,-17.6,1.63,'アイスボール！','冰球！'),
 ('S4',11.978,13.614,56.218,-16.19,.216,-14.55,1.91,'流星火山！','流星火山！'),
 ('K5',17.069,18.302,61.058,-16.51,-.222,-15.27,2.24,'アイス・エイジ！','冰河时代！'),
 ('S14',49.184,50.493,84.044,-16.94,.14,-17.32,1.12,'冥狗！','冥狗！'),
 ('K6',31.360,33.645,138.501,-16.48,-.263,-14.61,2.19,'アイスブロック・フェザントベック！','冰块·暴雉嘴！'),
 ('S5',29.735,31.205,142.638,-16.18,.234,-14.38,2.15,'犬噛紅蓮！','犬啮红莲！')]
def clips():
    origin=[]
    for m in ('Voc','Kim'):
        sr,x=wavfile.read(CACHE/(m+'.wav'),mmap=True)
        assert sr==44100 and x.shape[1]==2
        origin.append(x)
    for j,(k,a,b,t,lv,p,rv,dec,jp,zh) in enumerate(CUES):
        s=slice(round(a*sr),round(b*sr))
        y=(.66*origin[0][s]+.34*origin[1][s]).mean(axis=1)
        y=filter_(convert(y,sr),66,14400)
        # Lighter gain ride than the quiet exchanges. Preserve consonants, timing and pitch.
        y=band_eq(y,375,.92,-1.23)
        y=band_eq(y,2400,1.066,.69)
        y=band_eq(y,162 if k.startswith('S') else 213,1.15,1.19)
        y=fades(y,.022,.084 if k!='K13' else .064)
        env=window_level(y)
        target=np.percentile(env[env>env.max()*.16],67)
        y*=float(gain(lv)/target)
        y*=gain(-.25*np.maximum(0.,db(window_level(y))-lv-1.24))
        y=.82*y+.18*np.tanh(y*2.03)/2.03
        assert abs(len(y)-N(b-a))<3
        yield k,t,y,p,rv,dec
def adds():
    m=Stage(211)
    for i,(k,t,y,p,r,d) in enumerate(clips()):
        m.put(t,y,p=p,reflections=(r,d),seed=319+i)
        # One discrete return, across the inlet. Soften its HF content.
        if k in ('K5','S4','K6','S5'):
            m.put(t+(.263 if p<0 else .347),filter_(y,260,2810)*float(gain(-19.9)),p=-p*2.41)
    return m.arr
def playback():
    old,fx,score=base()
    speech=adds()
    fold=[fx.copy(),score.copy()]
    for key,a,b,t,*_ in CUES:
        # Additional room only in newly voiced areas.
        up=key in ('K13','S13','K14','S14')
        idx=slice(N(t-.081),N(t+b-a+.35))
        tt=np.arange(idx.stop-idx.start)/SR
        env=smooth(tt/.158)*smooth((tt[-1]-tt)/.32)
        for y,v in zip(fold,(-2.92 if up else -.78,-3.44 if up else -1.16)):
            y[idx]*=gain(env*v).astype('f')[:,None]
    return old,speech,*fold
def print_mix(y,name,title,flac=False,note='Reference action clips. Fan audio edit.'):
    src=CACHE/(name+'.wav')
    assert len(y)%N(.001)==0 and np.all(np.isfinite(y))
    mastering(filter_(y,25.),src,name)
    for ft in (['mp3','flac'] if flac else ['mp3']):
        p=OUT/(name+'.'+ft)
        encode(src,p,['-map_metadata','-1','-metadata','title='+title,'-metadata','artist=庞克哈萨德 · 同人广播剧',
                  '-metadata','album=半步','-metadata','comment='+note])
        print(p.name,loudness(p),len(y)/SR,flush=True)
def splice(y,slices,fade=.23):
    n=N(fade)
    out=None
    for a,b in slices:
        v=y[N(a):N(b)].copy()
        if out is not None:
            c=np.linspace(0,PI*.5,n)[:,None]
            out[-n:]=out[-n:]*np.cos(c)+v[:n]*np.sin(c)
            out=np.vstack((out,v[n:]))
        else:out=v
    return fades(out,.098,.59)
CUTS=[(34.76,69.62),(80.07,91.69),(133.44,151.94)]
def trailers():
    _,speech,fx,score=playback()
    y=speech+fx+score
    print_mix(splice(y,[CUTS[-1]]),'HalfStep_Ninth','半步 · 冰雉与红莲')
    print_mix(splice(y,CUTS),'HalfStep_Action','半步 · 八招')
if __name__=='__main__':trailers()
