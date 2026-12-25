"""Matched-level listening test of the two Strait vocal stems, without images."""
from performance import OUT,WORK,SR,LENGTH,SPF,N,wavfile,entries,fades,encode,limit,loudness,np
from finish import decoded,corr

def stamp(n):
    ms=round(n*1000/SR)
    return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'

def make():
    WORK.mkdir(exist_ok=True,parents=True)
    clips={d['id']:d for d in entries()}
    inputs=[decoded(OUT/'audio'/p) for p in ('Strait_voice.wav','Strait_v2_Cast.flac')]
    assert all(t.shape==(LENGTH,2) for t in inputs)
    piece=[]
    cues=[]
    pairs=[]
    def gap(t):
        piece.append(np.zeros((N(t),2),'f'))
    gap(.18)
    # Keep the line plus a short tail. The two editions have identical picture edits.
    for key in ('L01','L04','L07','L08','L17'):
        row=clips[key]
        a=row['first']*SPF-N(.027)
        b=row['end']*SPF+N(.044 if key=='L07' else .194)
        ratings=[]
        for who,src in zip(['初版','新版'],inputs,strict=True):
            sample=fades(src[a:b],.016,.038)
            sample=np.pad(sample,[(0,(-len(sample))%(SR//1000)),(0,0)])
            path=WORK/'audition-pair.wav'
            wavfile.write(path,SR,sample)
            gain=-18.-loudness(path)['LUFS']
            for _ in range(3):
                y=limit(sample,gain,-2.7)
                wavfile.write(path,SR,y)
                lv=loudness(path)
                if abs(lv['LUFS']+18)<.27:break
                gain+=-18.-lv['LUFS']
            ratings.append(lv['LUFS'])
            start=sum(map(len,piece))
            stop=start+len(sample)
            actor='熔卫' if row['role']=='fire' else '冰卫'
            cues.append(f"{len(cues)+1}\n{stamp(start)} --> {stamp(stop)}\n{who}　{actor}　{row['zh']}\n{row['ja']}")
            piece.append(y)
            gap(.32 if who=='初版' else .59)
        assert abs(ratings[0]-ratings[1])<.36,(key,ratings)
        pairs.append((key,ratings))
    master=np.concatenate(piece)
    base='Strait_Dub_AB'
    source=WORK/(base+'.wav')
    target=WORK/(base+'.mp3')
    sidecar=WORK/(base+'.srt')
    wavfile.write(source,SR,master)
    sidecar.write_text('\n\n'.join(cues)+'\n')
    encode(source,target,['-metadata','title=裂海 · 五句人声对照','-metadata','comment=V1 then V2, original synthetic performances.'])
    actual=decoded(target)
    assert actual.shape==master.shape and np.max(abs(actual))<1 and corr(actual,master)>.989
    print('Strait',round(len(actual)/SR,3),'s',pairs,loudness(target))
    for p in (sidecar,target):p.replace(OUT/p.name)
if __name__=='__main__':make()
