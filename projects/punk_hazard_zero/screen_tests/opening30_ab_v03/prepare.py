"""Create the Seedance single-pass comparison from frozen Kling inputs. No network operations."""
from pathlib import Path
import subprocess as sp,struct,hashlib,json
h=Path(__file__).resolve().parent;p=h.parents[1]
source=h.parent/'opening30_ab_v02'
def digest(f):
 return hashlib.sha256(f.read_bytes()).hexdigest()
def load(f):
 return json.loads(f.read_text())
info=load(source/'trials.json')
seed=load(source/'result.json')
a,=info['jobs']
assert seed['original']['sha256']==digest(source/'direct.mp4')
assert (source/'director.txt').read_text().strip()==a['payload_local']['prompt']
assert info['script_sha256']==digest(p/'02_script/screenplay.json')
assert info['art_sha256']==digest(p/'01_charter/art_direction.json')
assets=[]
(h/'input').mkdir(exist_ok=True)
for asset in a['input_map']:
 src=p/asset['rel']
 dest=h/'input'/src.name
 assert digest(src)==asset['sha256'] and asset['size']==[830,464]
 if not dest.exists():
  sp.run(['ffmpeg','-loglevel','error','-nostdin','-i',str(src),'-vf','scale=2*iw:2*ih:flags=lanczos,setsar=1','-pix_fmt','rgb24','-frames:v','1','-compression_level','6',str(dest)],check=True)
 size=list(struct.unpack('>II',dest.read_bytes()[16:24]))
 assert size==[1660,928] and dest.stat().st_size<30*1024*1024
 assets.append(dict(rel=dest.relative_to(p).as_posix(),code=asset['code'],role=asset['role'],size=size,sha256=digest(dest),source=asset,transform='2x Lanczos, no crop'))
model='bytedance/seedance-2.5/image-to-video'
payload=dict(model=model,prompt=a['payload_local']['prompt'],start_image_url=assets[0]['rel'],end_image_url=assets[1]['rel'],duration='30',aspect_ratio='adaptive',resolution='1080p',generate_audio=True,n=1,seed=20261223)
job=dict(name='ph-s25direct-01-opening',profile='s25',request_seconds=30,payload_local=payload,input_map=assets,docs='https://api.infron.ai/models/'+model+'/api-reference')
info.update(jobs=[job],assets=assets,baseline_sha256=digest(source/'direct.mp4'),baseline_trial_sha256=digest(source/'trials.json'),baseline_model=seed['model'])
for name,data in [('director.txt',(source/'director.txt').read_text()),('trials.json',json.dumps(info,ensure_ascii=False,indent=2)+'\n')]:
 f=h/name
 if f.exists():assert f.read_text()==data
 else:f.write_text(data)
print(payload['model'],len(payload['prompt']),'characters',payload['duration'],'s',payload['resolution'],[aa['code']for aa in assets])
