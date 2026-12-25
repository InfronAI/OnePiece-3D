"""Freeze the exact one-pass, first/last-keyframe request. No network calls."""
from pathlib import Path
import hashlib,json,struct
here=Path(__file__).resolve().parent
p=here.parents[1]
load=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
baseline=here.parent/'short21_v02'
source=load(baseline/'trials.json')
m=load(baseline/'manifest.json')
script=load(p/'02_script/screenplay.json')['document']['scenes']
prompt=(here/'director.txt').read_text().strip()
lines=load(p/'02_short_shots/plan.json')['lines'][:5]
for l in lines:assert prompt.count('「'+l['ja'].split('「')[-1])==1
assert len(prompt)<21000 and source['plan_sha256']==m['plan_key']
assets=[]
for c,tag in [(m['clips'][0],'首帧'),(m['clips'][-1],'尾帧')]:
 f=p/c['ref'];width,height=struct.unpack('>II',f.read_bytes()[16:24])
 assert 0.4<=width/height<=2.5 and min(width,height)>=300 and f.stat().st_size<=30*1024**2
 assets.append(dict(rel=c['ref'],code=c['key'],role=tag,sha256=sha(f),size=[width,height]))
model='kling/kling-4.5-preview/image-to-video'
cfg=dict(model=model,prompt=prompt,start_image_url=assets[0]['rel'],end_image_url=assets[1]['rel'],duration=30,resolution='1080p',watermark=False)
job=dict(name='ph-k45direct-01-opening',profile='k45',request_seconds=30,payload_local=cfg,input_map=assets,docs='https://api.infron.ai/models/'+model+'/api-reference')
out={k:source[k]for k in ['project','duration','local_reference','plan_sha256','script_sha256','art_sha256']}
out.update(jobs=[job],assets=assets,baseline_sha256=sha(baseline/'clean.mp4'),line_ids=[l['id']for l in lines],script_range=['D01 [0,16)','D02 [0,14)'])
dst=here/'trials.json'
s=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
assert not dst.exists() or dst.read_text()==s
dst.write_text(s)
print('settings',model,len(prompt),[d['size'] for d in assets])
