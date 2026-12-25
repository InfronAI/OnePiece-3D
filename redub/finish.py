"""Add the revised cast, previous dub and effects-only mix to the original picture."""
import argparse,json,subprocess as sp,sys,os,shutil,csv
from pathlib import Path
from performance import (HERE,ROOT,OUT,WORK,NAME,MIX,SPF,SR,FPS,LENGTH,sha,np,
    entries,master,encode,pcm,gain,db,limit,loudness,fades,N,wavfile,rms)
import dub,screening
from remix import video_hash
FF=['ffmpeg','-v','error','-nostdin','-xerror','-y']
VARIANTS=[(NAME+'.mp4','Strait_anime.mp4'),(NAME+'_HEVC.mp4','Strait_HEVC.mp4')]
AUDIO=['日语 · 新版试配','日语 · 初版试配','配乐与音效 · 无对白']
SUB=['简体中文','日本語']
def masters(folder):
    return [folder/MIX,OUT/'Strait_JP.wav',OUT/'strait.wav']
def render(source,destination,folder):
    args=[*FF,'-i',source]
    for path in [*masters(folder),OUT/'Strait.zh.srt',OUT/'Strait.ja.srt']:args+=['-i',path]
    args+=['-map','0:v:0','-map','1:a:0','-map','2:a:0','-map','3:a:0',
           '-map','4:s:0','-map','5:s:0','-map_metadata','-1','-map_chapters','-1',
           '-c:v','copy','-bsf:v',dub.picture_duration(),'-c:a','aac','-b:a','256k','-ar','48000','-ac','2',
           '-c:s','mov_text','-video_track_timescale','16000','-movie_timescale','7056000',
           '-metadata','title=裂海 · 新版日语配音','-metadata','comment=Original characters and synthetic performances. Contains rapid flashes.']
    if 'HEVC' in source.stem:args+=['-tag:v','hvc1']
    for kind,langs,labels in [('a',['jpn','jpn','zxx'],AUDIO),('s',['zho','jpn'],SUB)]:
        for i,(lang,text) in enumerate(zip(langs,labels)):
            meta=f'-metadata:s:{kind}:{i}'
            args += [meta,'language='+lang,meta,'handler_name='+text,
                     f'-disposition:{kind}:{i}','default' if i==0 else '0']
    sp.run([*args,'-movflags','+faststart',destination],check=True)

def corr(x,y):
    a=x.astype('d').ravel()
    b=y.astype('d').ravel()
    return float((a@b)/np.sqrt((a@a)*(b@b)))
def validate(source,dest,folder):
    def probed(p):
        return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams']
    s=probed(dest)
    v=s[0]
    assert [r['codec_type'] for r in s]==['video','audio','audio','audio','subtitle','subtitle']
    assert v['width']==1902 and v['height']==1080 and v['time_base']=='1/16000'
    assert v['duration_ts']==1213600 and v['start_pts']==0 and int(v['nb_frames'])==4551
    assert v['codec_name']==probed(source)[0]['codec_name']
    trace=video_hash(dest)
    assert trace==video_hash(source),'Picture packets were modified'
    assert screening.packets(dest,'v')==screening.packets(source,'v')
    assert [r['disposition']['default'] for r in s[1:]]==[1,0,0,1,0]
    assert [r['tags']['language'] for r in s[1:]]==['jpn','jpn','zxx','zho','jpn']
    assert [r['tags']['handler_name'] for r in s[1:]]==AUDIO+SUB
    for i,lang in enumerate(['zh','ja']):
        txt=sp.check_output([*FF,'-i',dest,'-map','0:s:'+str(i),'-c:s','srt','-f','srt','pipe:1']).decode()
        assert txt.strip().replace('\r','')==(OUT/('Strait.'+lang+'.srt')).read_text().strip(),lang
        assert len(txt.strip().split('\n\n'))==17
    scores=[]
    for j,masterfile in enumerate(masters(folder)):
        a=s[1+j]
        assert a['codec_name']=='aac' and a['start_pts']==0 and a['channels']==2
        assert a['time_base']=='1/48000' and a['duration_ts']==LENGTH, (j,a['duration_ts'])
        x,sr=pcm(masterfile)
        assert x.shape==(LENGTH,2) and sr==SR
        raw=sp.check_output([*FF,'-i',dest,'-map','0:a:'+str(j),'-f','f32le','pipe:1'])
        m=np.frombuffer(raw,'<f4').reshape(-1,2)
        assert LENGTH<=len(m)<LENGTH+1024
        y=m[:LENGTH]
        assert np.max(np.abs(y))<1
        match=corr(x,y)
        assert match>.98,(j,match)
        scores.append(round(match,6))
        if j==0:
            minimum=min(corr(x[a:b],y[a:b]) for a,b in
                 [(r['first']*SPF,r['end']*SPF) for r in entries()])
            assert minimum>.969,minimum
    sp.run([*FF,'-i',dest,'-map','0:v:0','-f','null','-'],check=True)
    power=loudness(dest)
    assert -15.4<power['LUFS']<-13.3 and power['dBTP']<-.75,power
    return dict(file=dest.name,sha256=sha(dest),bytes=dest.stat().st_size,source=source.name,
        video_packets=trace.decode(),frames=4551,fps=60,seconds=75.85,languages=['ja','ja','zxx'],
        audio_samples=LENGTH,rate=SR,correlations=scores,minimum_cue_corr=round(minimum,6),
        master=power,cues=17,efforts=7,subtitles=['zh','ja'])
def decoded(p):
    return np.frombuffer(sp.check_output([*FF,'-i',p,'-f','f32le','pipe:1']),'<f4').reshape(-1,2)
def soundcheck(folder,stemdir):
    ice,fire,combined=[decoded(stemdir/('Strait_v2_'+n+'.flac')) for n in ['Ice','Fire','Cast']]
    assert max(abs(ice+fire-combined).ravel())<1.e-6
    for r in entries():
        this=ice if r['role']=='ice' else fire
        z=this[r['first']*SPF:r['end']*SPF]
        assert -40<db(rms(z))<-10,r
    prior,sr=pcm(OUT/'Strait_JP.wav')
    change,sr=pcm(folder/MIX)
    assert all(rms((change-prior)[r['first']*SPF:r['end']*SPF])>.008 for r in entries())
    print('Verified 24 replaced vocal events and sample-aligned lossless stems',flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--remux',action='store_true',help='Use the local revised mix from performance.py')
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    WORK.mkdir(exist_ok=True,parents=True)
    if not a.check and not a.remux:master(entries())
    folder=OUT if a.check else WORK
    soundcheck(folder,OUT/'audio' if a.check else WORK)
    result=[]
    for dest,base in VARIANTS:
        file=folder/dest
        if not a.check:render(OUT/base,file,folder)
        report=validate(OUT/base,file,folder)
        result.append(report)
        print(dest,report['bytes'],report['master'],report['correlations'],flush=True)
    if a.check:return
    (OUT/'audio').mkdir(parents=True,exist_ok=True)
    output=WORK/'Strait_v2-audit.json'
    output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    for item in [MIX,output.name,*[f for f,_ in VARIANTS]]:(WORK/item).replace(OUT/item)
    for stem in ['Ice','Fire','Cast']:
        src=WORK/('Strait_v2_'+stem+'.flac')
        src.replace(OUT/'audio'/src.name)
if __name__=='__main__':main()
