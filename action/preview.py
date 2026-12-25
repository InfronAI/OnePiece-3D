"""Short 16 s real-time selection, plus a dialogue-free print for browsers."""
import csv,json,subprocess as sp
import numpy as np
from edition import ROOT,OUT,W,ARCHIVE,PORTABLE,FF,inspect,video_hash,picture_duration
from dub import stamp
from accent import read,STEP
from measure import analyse
from produce import stills

CUTS=[(0,190),(568,712),(1478,1620),(2183,2281),(2372,2471),(2756,3043)]
def trailer():
    # Every edit lies on a picture boundary. One sample clock for the whole
    # sound edit avoids six independent AAC priming offsets.
    src=read(OUT/'Strait_JP_v3.wav')
    with (ROOT/'redub/session.csv').open(encoding='utf8') as f:cue=list(csv.DictReader(f))
    args=[];frames=[];samples=[];rows=[]
    count=0
    for i,(a,b) in enumerate(CUTS):
        args+=['-threads','3','-ss',f'{max(0,a/60-.00018):.7f}','-i',ARCHIVE]
        frames += [f'[{i}:v]trim=end_frame={b-a},settb=1/60,setpts=N[v{i}]']
        x=src[a*STEP:b*STEP].copy()
        fadein=514 if i else 61
        fadeout=1027 if i+1<len(CUTS) else 4140
        x[:fadein]*=np.sin(np.linspace(0,np.pi*.5,fadein))[:,None]
        x[-fadeout:]*=np.cos(np.linspace(0,np.pi*.5,fadeout))[:,None]
        samples.append(x)
        for c in cue:
            if not c['ja']:continue
            left,right=int(c['first']),int(c['end'])
            if left>=b or right<=a:continue
            assert a<=left<right<=b
            rows.append((count+left-a,count+right-a,c))
        count+=b-a
    assert count==16*60
    for key in ('zh','ja'):
        with (OUT/f'Strait_Action.{key}.srt').open('w',encoding='utf-8') as data:
            for i,(a,b,text) in enumerate(rows):
                data.write(f"{i+1}\n{stamp(a)} --> {stamp(b)}\n{text[key]}\n\n")
    raw=W/'clip.pcm'
    raw.write_bytes(np.concatenate(samples).astype('<f4').tobytes())
    cut=W/'clip.mp4'
    graph=';'.join(frames+[''.join(f'[v{i}]' for i in range(len(CUTS)))+
              f'concat=n={len(CUTS)}:v=1:a=0,settb=1/60,setpts=N,format=yuv420p[out]'])
    sp.run([*FF,*args,'-f','f32le','-ac','2','-ar','48000','-i',raw,
        '-i',OUT/'Strait_Action.zh.srt','-i',OUT/'Strait_Action.ja.srt',
        '-filter_complex',graph,'-map','[out]','-map',f'{len(CUTS)}:a',
        '-map',f'{len(CUTS)+1}:s','-map',f'{len(CUTS)+2}:s','-map_metadata','-1',
        '-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-x264-params','colorprim=bt709:colormatrix=bt709:transfer=bt709',
        '-fps_mode','cfr','-r','60','-video_track_timescale','60000',
        '-c:a','aac','-b:a','256k','-c:s','mov_text','-metadata:s:a:0','language=jpn',
        '-metadata:s:s:0','language=zho','-metadata:s:s:1','language=jpn',
        '-disposition:s:0','default','-disposition:s:1','0','-movflags','+faststart',
        '-metadata','title=裂海 · 六段交锋','-metadata','comment=Original characters. Contains rapid flashes.',cut],check=True)
    v,a,z,j=inspect(cut)
    assert v['nb_frames']=='960' and v['r_frame_rate']=='60/1' and float(v['duration'])==16
    assert a['duration_ts']==48000*16 and a['time_base']=='1/48000'
    for i in (0,1):
        caps=sp.check_output([*FF,'-i',cut,'-map',f'0:s:{i}','-f','srt','-'])
        assert caps.count(b'-->')==len(rows)
    sp.run([*FF,'-i',cut,'-map','0:v','-map','0:a','-f','null','-'],check=True)
    cut.replace(OUT/'Strait_Action.mp4')
    raw.unlink()
    print('16 seconds,',len(rows),'complete lines,',len(CUTS),'shots')
def no_lines(movie):
    # Browsers without audioTracks can still switch to the exact new effects
    # mix with a single audio track and the identical video packets.
    dest=OUT/movie.name.replace('_JP_','_ME_')
    tmp=W/dest.name
    opts=['-tag:v','hvc1'] if movie==PORTABLE else []
    sp.run([*FF,'-i',movie,'-map','0:v:0','-map','0:a:1','-map_metadata','-1','-c','copy',*opts,
        '-bsf:v',picture_duration(),'-disposition:a:0','default','-metadata','title=裂海 · 动作版 · 音乐与音效',
        '-movflags','+faststart','-video_track_timescale','16000','-movie_timescale','7056000',tmp],check=True)
    video,sound=inspect(tmp)
    assert video['duration_ts']==1213600 and sound['duration_ts']==4551*800
    assert video_hash(tmp)==video_hash(movie)
    tmp.replace(dest)
def levels():
    raw=sp.check_output([*FF,'-threads','4','-i',ARCHIVE,'-map','0:v:0',
        '-vf','scale=96:54:flags=area,format=rgb24','-an','-fps_mode','passthrough','-f','rawvideo','-'])
    rgb=np.frombuffer(raw,'u1').reshape(4551,54,96,3)
    s=analyse(rgb,1)
    y=np.rint(s[:,1:4]@np.array([.2126,.7152,.0722])).astype(int).tolist()
    changes=np.rint(s[:,7]*1000).astype(int).tolist()
    assert len(y)==len(changes)==4551 and changes[0]==0
    (OUT/'Strait_v3-curves.json').write_text(json.dumps({'light':y,'change':changes},separators=(',',':'))+'\n')
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('step',nargs='?',default='all',choices=['all','clip','levels','music'])
    step=p.parse_args().step
    W.mkdir(exist_ok=True,parents=True)
    if step in ['all','clip']:trailer()
    if step in ['all','levels']:
        levels()
        stills('strait',action=True)
    if step in ['all','music']:
        for movie in [ARCHIVE,PORTABLE]:no_lines(movie)
