"""Frame-locked side-by-side and short, independently playable review clips."""
from pathlib import Path
import subprocess as sp,json,hashlib
from concurrent.futures import ThreadPoolExecutor
h=Path(__file__).resolve().parent;q=h.parent
def call(cmd):sp.run(cmd,check=True)
def ff(args):call(['ffmpeg','-v','error','-nostdin','-y',*args])
enc=['-pix_fmt','yuv420p','-r','24','-c:v','libx264','-crf','15','-threads','5','-preset','fast','-g','48','-c:a','aac','-b:a','224k','-ar','48000','-movflags','faststart','-map_metadata','-1']
def pair():
 call(['swift',q/'d01_ab_v01/compare/credits.swift',h/'header.png','原版   V01','精修   V02     ·     声音取自右侧'])
 ff(['-i',q/'short21_v01/clean.mp4','-i',h/'clean.mp4','-i',h/'header.png','-i',h/'voice/harbor30.wav','-filter_complex_threads','3','-filter_complex',
 '[0:v]scale=960:540:flags=lanczos,setsar=1[a];[1:v]scale=960:540:flags=lanczos,setsar=1[b];[a][b]hstack,drawbox=x=959:y=0:w=2:h=540:color=black:t=fill,pad=1920:620:0:80[side];[side][2:v]overlay=x=0:y=0:format=yuv420[out]',
 '-map','[out]','-map','3:a:0',*enc,'-t','30',h/'pair.mp4'])
def excerpt(task):
 name,a,b=task
 ff(['-ss',str(a/24),'-i',h/'preview.mp4','-ss',str(a/24),'-i',h/'voice/harbor30.wav','-map','0:v:0','-map','1:a:0','-af',f'afade=t=in:d=.016,afade=t=out:st={(b-a)/24-.04}:d=.04'.replace('=.','=0.'),*enc,'-t',str((b-a)/24),h/name])
with ThreadPoolExecutor(max_workers=2)as e:
 f=e.submit(pair)
 list(e.map(excerpt,[('opening3.mp4',0,72),('rescue.mp4',156,348)]));f.result()
d=json.loads((h/'manifest.json').read_text())
for name in ['opening3.mp4','rescue.mp4','pair.mp4']:
 d['outputs'][name]=hashlib.sha256((h/name).read_bytes()).hexdigest()
(h/'manifest.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
