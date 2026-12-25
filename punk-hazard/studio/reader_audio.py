"""Render bounded audio pieces for the print reader. No page-turn or image tracks."""
from pathlib import Path
import tempfile, subprocess as sp, hashlib, json
from chron import R,combined,speakers
from listening_extra import long_reading
from reels import assemble
from desk import SR, N, np, fades, wavfile

OUT=R/'sound'/'reader'
def clip(folder,name,title,y,*,recast=False):
    if y.ndim==1:
        channels,rate=1,'160k'
    else:
        channels,rate=2,'224k'
    assert len(y)>N(.2) and np.max(np.abs(y))<1 and np.max(np.abs(y))>.02
    target=folder/(name+'.mp3')
    sp.run(['ffmpeg','-v','error','-nostdin','-xerror','-y','-f','f32le','-ar',str(SR),
        '-ac',str(channels),'-i','pipe:0','-map','0:a:0','-c:a','libmp3lame','-b:a',rate,
        '-map_metadata','-1','-metadata','title='+title,'-metadata','album=第十日的汽笛 · 有声画册',
        '-metadata','comment='+('Local listening copy.' if recast else 'Independent Japanese synthetic performances.'),'-write_xing','1',target],
        check=True,input=np.asarray(y,'<f4').tobytes())
    # Reject unexpected lead-in, missing tail or non-finite samples, including MP3 priming.
    raw=sp.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-i',target,'-f','f32le','-'])
    got=np.frombuffer(raw,dtype='<f4').reshape(y.shape)
    assert np.isfinite(got).all() and np.max(abs(got))<1 and np.sum(y*got)/np.sqrt(np.sum(y*y)*np.sum(got*got))>.981
    return {'n':len(y),'channels':channels,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}

def scenes(stage,source,*,recast=False):
    book=long_reading()[1]
    raw=sp.check_output(['ffmpeg','-nostdin','-xerror','-v','error','-i',source,'-f','f32le','-'])
    master=np.frombuffer(raw,'<f4').reshape(N(211),2)
    records={}
    for j,(start,key,title,day) in enumerate(book):
        end=book[j+1][0] if j+1<len(book) else 211
        # Only trim the ambience at an edit. The complete recording keeps its original joins.
        audio=fades(master[N(start):N(end)],.017 if j else 0,.065 if j+1<len(book) else 0)
        code='ch%02d'%(j+1)
        records[code]=clip(stage,code,day+' · '+title,audio,recast=recast)
        records[code].update(id=key,start=start,stop=end)
    return records

def recast_book(work,temp,rows,take):
    """Export an individual listening copy without changing published recordings."""
    from soundbook import portable,MASTER,VOICE
    from master import limit,loudness
    from reels import closeup
    stage=temp/'reader'
    stage.mkdir()
    choices={MASTER:work/'TenDays.mp3'}
    scenes_made=scenes(stage,work/'TenDays.wav',recast=True)
    for code in scenes_made:
        choices[VOICE+code+'.mp3']=stage/(code+'.mp3')
    for row in rows:
        key=row['cue']
        _,voice=take(key,0,None)
        line=closeup(voice)
        left=N(.038)
        count=max(N(.45),len(line)+left+N(.092))
        count+=(-count)%(SR//1000)
        x=np.pad(line,(left,count-len(line)-left))
        stereo=np.column_stack((x,x)).astype('f')
        wav=stage/(key+'.wav')
        wavfile.write(wav,SR,stereo)
        boost=float(np.clip(-17.8-loudness(wav)['LUFS'],-10.,10.))
        dry=limit(stereo,boost,-2.75)[:,0]
        clip(stage,key,speakers[key[0]]+' · '+combined[key][1],dry,recast=True)
        choices[VOICE+key+'.mp3']=stage/(key+'.mp3')
    portable(work/'TenDays_Soundbook.html',overrides=choices)

def make():
    OUT.mkdir(parents=True,exist_ok=True)
    (R/'.work').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as d:
        stage=Path(d)
        records=scenes(stage,R/'sound'/'TenDays.flac')
        for role,stem in [('K','Ice'),('S','Cinder')]:
            take,entries=assemble(role,stem,for_reader=True)
            for a,b,key,zh,ja in entries:
                assert combined[key]==[ja,zh]
                x=np.pad(take[N(a):N(b),0],(N(.038),N(.092)))
                records[key]=clip(stage,key,speakers[role]+' · '+zh,x)
        assert len(records)==37
        for name in records:
            (stage/(name+'.mp3')).replace(OUT/(name+'.mp3'))
        data=stage/'recordings.json'
        data.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
        data.replace(OUT/data.name)
    print('Printed and decoded 13 independent scenes plus 24 isolated lines',sum(x.stat().st_size for x in OUT.glob('*.mp3')),'bytes')
if __name__=='__main__':make()
