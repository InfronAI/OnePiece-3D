"""Thirteen chapters for headphones. All exports are audio only.
The short and long cuts share their dialogue edits, foley and score bus settings.
The three final buses use identical ranges in samples. No MP3 is used as an input.
"""
from desk import *
from lines import actors,selected,spatial,TOTAL,OUT,TMP
from master import faders,mastering,loudness,limit
from listening_extra import long_reading,layout,SPAN
from chron import lines,speakers
from watch import TAKES
import breakwater,watch
import csv,sys
DURATION=211

def decode(stem):
    file=OUT/'stems'/(stem+'.flac')
    buf=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(file),'-f','f32le','-'])
    y=np.frombuffer(buf,'<f4').reshape(-1,2)
    assert len(y)==N(42 if stem=='Crosscurrent' else TOTAL) and np.isfinite(y).all()
    return y

def bring(tape,at,x,level=0,fade_in=0,fade_out=0):
    i=N(at)
    assert 0<=i and i+len(x)<=len(tape)
    x=fades(x,fade_in,fade_out)
    tape[i:i+len(x)]+=x*float(gain(level))

def extend(dst,x,handles,volume=0):
    # Attack sound decays into the next space. Outgoing score holds the old
    # chord over the cut. The additional handles are confined to the new spaces.
    for a,b,key,t in layout():
        if key!='Whistle':continue
        head=0 if a==0 else handles[0]
        tail=0 if b==TOTAL else handles[1]
        bring(dst,t-head,x[N(a-head):N(b+tail)],volume,head,tail)

def shell(take=None):
    y=Stage(TOTAL)
    for r in actors():
        k=r['id']
        t,x=r['at'],selected(r)
        if take is not None:t,x=take(k,t,x)
        if x is not None:spatial(y,r,t,x)
    return fades(y.arr,.04,.18)

def mix(take=None):
    cast=np.zeros((N(DURATION),2),dtype='f')
    fx=np.zeros_like(cast)
    music=np.zeros_like(cast)
    d,g=faders(True)
    for key in ('action','tide','score'):
        x=decode(key).copy()
        for k in range(0,len(x),2*SR):
            z=x[k:k+2*SR]
            z*=gain(np.interp((k+np.arange(len(z)))/SR,d,g[key])).astype('f')[:,None]
        handles={'action':(.247,.291),'tide':(.831,.993),'score':(.437,1.137)}
        extend(music if key=='score' else fx,x,handles[key])
        del x
    extend(cast,shell(take),(.026,.13))
    cover=decode('Crosscurrent')
    bring(music,34.9,cover[:N(19)],.614,.098,1.12)
    bring(music,69.7,cover[N(19):],-.22,.35,.81)
    for a,b,key,t in layout():
        if key=='Whistle':continue
        maker=watch if key in ('Watch','Brim') else breakwater
        env,voices=maker.split(key,take)
        level={'Watch':.02,'Brim':-.851,'Wake':-.536,'Glass':-.795}[key]
        bring(fx,t,env,level)
        bring(cast,t,voices,.04 if maker==watch else -.66)
    # Keep a little wind at the wall and bridge edits, without a digital gap.
    from water import air
    for i,t in enumerate((91.7,119.7)):
        m=Stage(1.75)
        air(m,0,m.dur,-45.18-i*.72,.7,2027+i)
        bring(fx,t-.876,m.arr)
    for y in (cast,fx,music):
        assert np.isfinite(y).all() and len(y)==N(DURATION)
    return cast,fx,music

def mastering_audio(x,target,title,formats,level=-16.6,synthetic=True):
    dest=TMP/(target+'.wav')
    y=filter_(x,25.7)
    if level!=-16.6:
        wavfile.write(dest,SR,y)
        y=limit(y,level-loudness(dest)['LUFS'],-2.)
        wavfile.write(dest,SR,y)
    else:mastering(y,dest,target)
    meta=['-map_metadata','-1','-metadata','title='+title,'-metadata','album=第十日的汽笛 · 十日篇',
          '-metadata','comment=Independent fan radio drama.'+(' Designed synthetic voices.' if synthetic else '')]
    for path in formats:
        encode(dest,path,meta)
        print(path.name,loudness(path),flush=True)

def sheets():
    from listening import mark
    from booth import TITLES
    rows,_=long_reading()
    notes=dict(zip(lines,TITLES,strict=True))
    path=ROOT/'script'/'TenDays.csv'
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        tab=csv.writer(f)
        tab.writerow(('编号','角色','日语','中文','入点','出点','可用秒数','表演提示'))
        for a,b,k,zh,jp in rows:
            if not k:continue
            note=notes[k] if k in notes else TAKES[k]['note']
            tab.writerow((k,speakers[k[0]],jp,zh,mark(a).replace(',','.'),mark(b).replace(',','.'),f'{b-a:.2f}',note))

def publish():
    sheets()
    c,s,m= mix()
    full=OUT/'TenDays.mp3'
    name='第十日的汽笛 · 十日篇'
    mastering_audio(c+s+m,'TenDays',name,[full,OUT/'TenDays.flac'])
    mastering_audio(c+s,'TenDays-FX',name+' · 无配乐',[OUT/'samples/TenDays-FX.mp3'])
    mastering_audio(c,'TenDays-Cast',name+' · 双人声',[OUT/'samples/TenDays-Cast.mp3',OUT/'stems/TenDays-Cast.flac'],-18.2)
    mastering_audio(s+m,'TenDays-ME',name+' · 无人声',[OUT/'stems/TenDays-ME.flac'],-18.8,False)
    mastering_audio(decode('Crosscurrent'),'Suite','侧流 · 短组曲',[OUT/'Crosscurrent.mp3'],-17.3,False)

if __name__=='__main__':publish()
