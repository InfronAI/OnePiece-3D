"""Assemble review media without submitting anything. The original MP4 is only copied."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction
import subprocess as sp, json,shutil,sys
h=Path(__file__).resolve().parent;p=h.parents[1];repo=p.parents[1]
old=h.parent/'short21_v02'
jobs=repo/'build/infron'
read=lambda f:json.loads(f.read_text())
def digest(f):
 with f.open('rb')as stream:
  hh=sha256()
  for piece in iter(lambda:stream.read(1024*1024),b''):hh.update(piece)
 return hh.hexdigest()
def write(f,obj):
 tmp=f.with_name(f.name+'.part')
 tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
 tmp.replace(f)
def probe(f):
 r=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,duration,nb_frames,r_frame_rate,avg_frame_rate,channels,sample_rate:format=duration','-of','json',f]))
 v=next(x for x in r['streams']if x['codec_type']=='video')
 a=next((x for x in r['streams']if x['codec_type']=='audio'),None)
 return dict(video=v,audio=a,container_seconds=float(r['format']['duration']),length=float(v['duration']),fps=float(Fraction(v['avg_frame_rate'])),sha256=digest(f))
def ff(args):
 sp.run(['ffmpeg','-v','error','-nostdin','-y',*args],check=True)
trials=read(h/'trials.json');j,=trials['jobs']
r=read(jobs/'receipts'/(j['name']+'.json'))
input_job=read(jobs/'jobs'/(j['name']+'.json'))
assert r['status']=='completed' and r['sha256']
assert input_job['payload_local']==j['payload_local'] and input_job['prompt_book_sha256']==digest(h/'trials.json')
assert digest(old/'clean.mp4')==trials['baseline_sha256']
assert digest(p/'02_short_shots/plan.json')==trials['plan_sha256']
for asset in j['input_map']:assert digest(p/asset['rel'])==asset['sha256']
raw=h/'direct.mp4';pair=h/'side-by-side.mp4'
source=jobs/'clips'/(j['name']+'.mp4')
assert digest(source)==r['sha256']
if not raw.exists():
 tmp=h/'copy.tmp'
 shutil.copyfile(source,tmp);tmp.replace(raw)
assert digest(raw)==r['sha256']
a=probe(raw);b=probe(old/'clean.mp4')
print('Source',a['video'],'audio',a['audio'],flush=True)
assert 29.8<=a['length']<=30.6
duration=min(30,a['length'],b['length'])
thumbs=[1.68,4.72,6.39,9.46,13.15,18.42,22.43,26.73,29.33]
if not (h/'poster.jpg').exists():
 ff(['-ss','1.72','-i',raw,'-map','0:v:0','-an','-vf','scale=1280:-2','-frames:v','1','-q:v','2',h/'poster.jpg'])
(h/'stills').mkdir(exist_ok=True)
if not (h/'stills/09.jpg').exists():
 frames=[round(t*a['fps']) for t in thumbs]
 pick='+'.join(f'eq(n\\,{f})' for f in frames)
 ff(['-i',raw,'-an','-vf','select='+pick+',scale=320:-2','-fps_mode','vfr','-q:v','2',h/'stills/%02d.jpg'])
meta=dict(plan_key=trials['plan_sha256'],label='可灵 4.5 · 30 秒直出对照',stage='short_shots',version='02',model=r['model'],requested_resolution=r['resolution'],requested_seconds=r['duration'],submitted=1,completed=1,source=source.relative_to(repo).as_posix(),billed=r['cost'],reserved='0' if r['cost']is not None else r['reserve'],original=a,baseline=b,thumbs=thumbs,approved=False)
write(h/'result.json',meta)
if 'raw' in sys.argv:sys.exit()
if not pair.exists() or 'rebuild' in sys.argv:
 header=h/'compare-header.png'
 sp.run(['swift',h.parent/'d01_ab_v01/compare/credits.swift',header,'可灵 4.5 Preview    /    整段生成 · 原声','可灵 4.0    /    V02 短镜拼接'],check=True)
 chain='fps=24,scale=960:540:flags=lanczos:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=960:540:-1:-1:black,setsar=1,setpts=PTS-STARTPTS'
 fc=f'[0:v]{chain}[a];[1:v]{chain}[b];[a][b]hstack=shortest=1,drawbox=x=959:y=0:w=2:h=540:c=black:t=fill,pad=1920:620:0:80[two];[two][2:v]overlay=x=0:y=0:format=yuv420[compare]'
 tmp=h/'review.partial.mp4'
 ff(['-i',raw,'-i',old/'clean.mp4','-i',header,'-filter_complex_threads','4','-filter_complex',fc,'-map','[compare]','-map','0:a:0?','-c:v','libx264','-crf','16','-threads','6','-preset','fast','-g','48','-pix_fmt','yuv420p','-c:a','copy','-movflags','faststart','-map_metadata','-1','-t',str(duration),tmp])
 tmp.replace(pair)
meta.update(compare=probe(pair))
write(h/'result.json',meta)
print('Direct SHA256 verified. Files ready for review.',flush=True)
