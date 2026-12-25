"""Two unaccompanied, mono-centred Japanese audition reels in story order.
Keep the selected performances and the breaths inside each line. Remove only
long, quiet handles between lines. Cue boundaries use the same sample clock
as the listening-room player and the external captions.
"""
import json
from desk import SR,N,wavfile,np,encode,gain,fades
from chron import combined,speakers,R
from lines import actors,selected,OUT,TMP
from listening import write_subtitles
from watch import voice
from master import limit,loudness

def closeup(x):
    unit=N(.005)
    padded=np.pad(x,(0,(-len(x))%unit)).reshape(-1,unit)
    power=np.sqrt(np.mean(padded**2,axis=1))
    sound=np.flatnonzero(power>power.max()*gain(-39))
    if not len(sound):raise ValueError('An audition line has no audible content')
    start=max(0,sound[0]*unit-N(.052))
    stop=min(len(x),(sound[-1]+1)*unit+N(.108))
    return fades(x[start:stop],.012,.042)

def assemble(role,stem,*,for_reader=False):
    stock={r['id']:r for r in actors() if r['id'] in combined}
    tracks=[np.zeros(N(.085),'f')]
    at=len(tracks[0])
    cues=[]
    keys=[k for k in combined if k.startswith(role)]
    for i,k in enumerate(keys):
        jp,zh=combined[k]
        x=closeup(selected(stock[k]) if k in stock else voice(k))
        cues.append([round(at/SR,3),round((at+len(x))/SR,3),k,zh,jp])
        rest=.27 if i==len(keys)-1 else .48 if keys[i+1] in ('S10','K10','S5','K6','S9','K9') else .265
        gap=np.zeros(N(rest),'f')
        tracks.extend((x,gap))
        at+=len(x)+len(gap)
    mono=np.concatenate(tracks)
    y=np.column_stack([mono,mono]).astype('f')
    y=np.pad(y,[(0,(-len(y))%(SR//1000)),(0,0)])
    dest=TMP/(stem+'-spot.wav')
    wavfile.write(dest,SR,y)
    y=limit(y,-17.8-loudness(dest)['LUFS'],-2.75)
    wavfile.write(dest,SR,y)
    if for_reader:
        return y,cues
    name='samples/'+stem
    path=OUT/(name+'.mp3')
    encode(dest,path,['-map_metadata','-1','-metadata','title='+speakers[role]+' · 十二句独立试音',
          '-metadata','album=第十日的汽笛 · 单人试音','-metadata','comment=Independent synthetic audition, dry and centred.'])
    write_subtitles(cues,name)
    print(stem,len(cues),len(y)/SR,loudness(path),flush=True)
    return dict(file=stem,duration=len(y)/SR,lines=cues)

def publish():
    result={key:assemble(key,stem) for key,stem in (('K','Ice'),('S','Cinder'))}
    (R/'script/reels.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':publish()
