"""Create the timed master without submitting any model jobs. Run cels.py, mix.py and the Swift pass first."""
from cels import run,probe,plan,work,here
from concurrent.futures import ThreadPoolExecutor
import json,sys,hashlib
shots=plan()
draft='--partial' in sys.argv
if draft:shots=shots[:9]
frame_count=shots[-1]['out_frame']
meta=[';FFMETADATA1','title=外港 · 松手  /  短镜试剪 01','artist=Studio · D01']
ins=[]; labels=''
for i,c in enumerate(shots):
    ins+=['-i',work/(c['id']+'.mov')]
    labels+=f'[{i}:v]'
    meta+=['[CHAPTER]','TIMEBASE=1/24','START='+str(c['in_frame']),'END='+str(c['out_frame']),'title='+c['id']+' '+c['title']]
(work/'chapters.ffmeta').write_text('\n'.join(meta)+'\n')
n=len(shots)
join=labels+f'concat=n={n}:v=1:a=0,settb=1/24,setpts=N,format=rgb24[drawings];[drawings][{n}:v]overlay=format=rgb:alpha=premultiplied:shortest=1,fade=in:0:4,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]'
color=['-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
encode=['-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-r','24','-preset','fast','-crf',16,'-c:a','aac','-b:a','224k','-ar',48000,'-movflags','+faststart',*color]
dest=work/('partial.mp4'if draft else 'master.mp4')
run('-filter_complex_threads',3,*ins,'-i',work/'air.mov','-i',work/'harbor.wav','-f','ffmetadata','-i',work/'chapters.ffmeta','-filter_complex',join,
    '-map','[v]','-map',f'{n+1}:a','-map_metadata',n+2,'-map_chapters',n+2,'-force_key_frames','chapters','-t',f'{frame_count/24:.9f}',*encode,dest)
info=probe(dest)
video=next(x for x in info if x['codec_type']=='video')
audio=next(x for x in info if x['codec_type']=='audio')
print(video['width'],video['height'],video['nb_frames'],video['r_frame_rate'],video['duration'],audio['duration'],flush=True)
assert int(video['nb_frames'])==frame_count and abs(float(audio['duration'])-frame_count/24)<.002
run('-i',dest,'-map','0:v','-map','0:a','-f','null','-')
def separate(c):
    name=c['id']
    a,b=c['in_frame'],c['out_frame']
    src=here/'shots'/(name+'.mp4')
    run('-threads',2,'-i',dest,'-filter_complex',f'[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v];[0:a]atrim=start_sample={a*2000}:end_sample={b*2000},asetpts=PTS-STARTPTS[a]',
        '-map','[v]','-map','[a]','-map_chapters',-1,'-map_metadata',-1,*encode,'-threads',2,src)
    entry=probe(src)
    assert int(entry[0]['nb_frames'])==b-a
    assert abs(float(entry[1]['duration'])-(b-a)/24)<.002
    c['duration_seconds']=round((b-a)/24,6)
    c['sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
    c['video']='shots/'+src.name
    c['thumb']='shots/'+name+'.jpg'
    pos=a+max(0,round((b-a)*.64))
    run('-ss',f'{pos/24:.8f}','-i',dest,'-vf','scale=416:234','-frames:v',1,'-q:v',2,here/c['thumb'])
if not draft:
    with ThreadPoolExecutor(3)as pool:list(pool.map(separate,shots))
    run('-ss',1.98,'-i',dest,'-frames:v',1,'-q:v',2,here/'poster.jpg')
    (here/'manifest.json').write_text(json.dumps(dict(stage='short_shots',title='外港 · 松手',version='01',method='内置 imagegen 绘制连续动作，24 fps 本地逐帧合成',fps=24,frames=frame_count,seconds=round(frame_count/24,6),upstream='V06-01',video_api_submissions=0,art_sheets=10,voice='项目日语试配 L01',changes='采用原创匿名救援者。手部和绳索特写，按原剧本节拍剪辑。',video='preview.mp4',sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),clips=shots),ensure_ascii=False,indent=2))
    dest.replace(here/'preview.mp4')
