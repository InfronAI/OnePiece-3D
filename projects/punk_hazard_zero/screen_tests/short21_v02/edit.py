"""Conform the selected raw intervals. Ranges in the EDL are [in, out) at 24 fps."""
from pathlib import Path
from fractions import Fraction
from hashlib import sha256
from decimal import Decimal as D
import json,subprocess as sp,sys
h=Path(__file__).resolve().parent
q=h.parent;p=q.parent; repo=p.parents[1]
r=repo/'build/infron'
read=lambda f:json.loads(f.read_text())
digest=lambda f:sha256(f.read_bytes()).hexdigest()
def store(file,data):file.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,duration,nb_frames,r_frame_rate,codec_type,codec_name','-of','json',str(f)]))['streams']
def ff(args):
 sp.run(['ffmpeg','-nostdin','-loglevel','error','-y',*map(str,args)],check=True)
book=read(h/'trials.json')
plan=read(h/'edit.json')
titles=read(h/'subtitles/titles.json')
assert digest(p/'02_short_shots/plan.json')==book['plan_sha256']
old=q/'short21_v01'
oldbook=read(old/'trials.json')
assert book['base_sha256']==digest(old/'manifest.json')
clips=oldbook['cuts']
clips[0]['camera']='从缆桩看绳股绷紧，在水滴脱落时切到船上。'
clips[1]['camera']='先交代船与岸，再顺拉力切近水兵的眼神和口型。'
clips[8]['camera']='先交代断绳离开画面，再看肩部挡住水兵。'
clips[8]['title']='转肩护人'
# Reuse the original raw movie takes to avoid generation loss. Keep the 21 story anchors.
splits=read(h/'anchors.json')
for c in clips:
 c['script_start']=c['start'];c['script_end']=c['end']
for i,f in enumerate(splits):
 clips[i]['start']=f
 if i: clips[i-1]['end']=f
assert len(splits)==21 and all(c['start']<c['end']for c in clips)
inputs={};refs={}
for oldj in oldbook['jobs']+read(old/'pickups/trials.json')['jobs']+read(q/'d01_ab_v01/pilot/trials.json')['jobs']:
 if oldj['profile']!='k40':continue
 k=oldj['name'].split('-')[-1]
 if any(a[0]==k for a in plan):
  file=r/'clips'/(oldj['name']+'.mp4')
  assert digest(file)==read(r/'receipts'/(oldj['name']+'.json'))['sha256']
  inputs[k]=file;refs[k]=oldj
takes=[];billed=D(0);held=D(0)
for j in book['jobs']:
 name=j['name']
 k=name.split('-')[-1]
 rec=read(r/'receipts'/(name+'.json'))
 assert rec['status'] in ['completed','failed','rejected','cancelled']
 if rec['cost'] is not None:billed+=D(str(rec['cost']))
 else:held+=D(rec['reserve'])
 m={z:rec.get(z)for z in ['name','model','status','cost','sha256','duration']}
 m['beats']=j['beats']; m['used']=any(a[0]==k for a in plan)
 if rec['status']=='completed':
  file=r/'clips'/(name+'.mp4')
  assert digest(file)==rec['sha256']
  m['raw']=file.relative_to(repo).as_posix();m['stream']=next(x for x in probe(file) if x['codec_type']=='video')
  inputs[k]=file
  if m['used']:refs[k]=j
 takes.append(m)
print('USD',billed,'held',held,flush=True)
assert billed+held<=D('4.32')
args=[];filters=[];tl=0;edits=[]
for i,(key,start,end,target,*reframe) in enumerate(plan):
 crop=('crop='+':'.join(map(str,reframe[0]))+',') if reframe else ''
 f=inputs[key];v=next(x for x in probe(f) if x['codec_type']=='video')
 assert Fraction(v['r_frame_rate'])==24 and 0<=start<end<=int(v['nb_frames']),[key,start,end,v]
 args+=['-i',f]
 n=target-tl
 assert n>0
 # Pick discrete provider frames with both endpoints intact. No synthetic interpolated poses.
 assert n<=end-start
 keep=[start+round((end-start-1)*x/(n-1))for x in range(n)]
 expr='+'.join(f'eq(n\\,{t})' for t in keep)
 if n==end-start:expr=f'between(n\\,{start}\\,{end-1})'
 filters.append(f'[{i}:v]select={expr},{crop}settb=1/24,setpts=N,scale=1280:720:flags=lanczos:force_original_aspect_ratio=increase,crop=1280:720,setsar=1,format=yuv420p[v{i}]')
 edits.append(dict(start=tl,end=target,take=key,used_frames=keep,crop=reframe[0] if reframe else None))
 tl=target
assert tl==720
filters.append(''.join('[v%d]'%k for k in range(len(plan)))+f'concat=n={len(plan)}:v=1:a=0,settb=1/24,setpts=N,split=2[clean][cap0]')
args+=['-i',h/'voice/harbor30.wav']
for i,s in enumerate(titles):
 args+=['-i',h/f'subtitles/{i}.png']
 filters.append(f"[cap{i}][{len(plan)+1+i}:v]overlay=x=0:y=0:format=yuv420:enable='between(n,{s['start']},{s['end']-1})'[cap{i+1}]")
for c in clips:
 c['takes']=[m['take'] for m in edits if m['end']>c['start'] and m['start']<c['end']]
 assert c['takes']
args+=['-filter_complex_threads','4','-filter_complex',';'.join(filters)]
for label,name in [('clean','clean.mp4'),('cap'+str(len(titles)),'preview.mp4')]:
 args+=['-map','['+label+']','-map',str(len(plan))+':a:0','-map_metadata','-1','-map_chapters','-1','-r','24','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-g','48','-threads','5','-c:a','aac','-b:a','224k','-ar','48000','-t','30','-movflags','+faststart','-metadata','title=十日决斗 · 外港救援 V02',h/('tmp-'+name)]
if 'publish' not in sys.argv:
 ff(args)
 for name in ['preview.mp4','clean.mp4']:
  dest=h/name;tmp=h/('tmp-'+name);v,a=probe(tmp)
  assert int(v['nb_frames'])==720 and float(v['duration'])==30 and abs(float(a['duration'])-30)<.002,(v,a)
  tmp.replace(dest)
 ff(['-ss','5.68','-i',h/'clean.mp4','-frames:v','1','-q:v','2',h/'poster.jpg'])
 (h/'stills').mkdir(exist_ok=True)
 sel='+'.join('eq(n\\,%d)'%int(c['start']+.45*(c['end']-c['start'])) for c in clips)
 ff(['-i',h/'clean.mp4','-vf','select='+sel+',scale=288:162','-fps_mode','vfr','-q:v','3',h/'stills/%02d.jpg'])
def millis(x):
 ms=round(x/24*1000);return '00:00:%02d,%03d'%(ms//1000,ms%1000)
(h/'zh.srt').write_text('\n'.join(f"{i+1}\n{millis(x['start'])} --> {millis(x['end'])}\n"+(x['note']+'\n' if 'note' in x else '')+x['text']+'\n'for i,x in enumerate(titles)))
store(h/'sources.json',refs)
outputs={f:digest(h/f)for f in ['preview.mp4','clean.mp4','poster.jpg','zh.srt','trials.json','anchors.json','sources.json','edit.json','voice/harbor30.wav']}
manifest=dict(stage='short_shots',title='十日决斗 · 外港救援精修',version='02',fps=24,frames=720,seconds=30,plan_key=book['plan_sha256'],clips=clips,edit=edits,receipts=takes,submitted=len(takes),completed=sum(t['status']=='completed' for t in takes),billed=str(billed),reserved=str(held),outputs=outputs,approved=False)
store(h/'manifest.json',manifest)
print(probe(h/'preview.mp4'))
