"""Build the one-take Seedance 2.5 asset reference request. All paths local until approved by the service."""
from pathlib import Path
from hashlib import sha256
import subprocess as sp,struct,json
h=Path(__file__).resolve().parent
p=h.parents[1]
previous=h.parent/'opening30_ab_v03'/'m01'
def read(f):return json.loads(f.read_text())
def digest(f):return sha256(f.read_bytes()).hexdigest()
base=read(previous/'trials.json')
art=read(p/'01_charter/art_direction.json')
assert art['revision']==9 and art['confirmed'] and digest(p/'01_charter/art_direction.json')==base['art_sha256']
assert digest(p/'02_script/screenplay.json')==base['script_sha256']
assets=base['assets']
assert [x['code']for x in assets]==['F01a1','F02b2','M01']
for item in assets:assert digest(p/item['rel'])==item['sha256']
assets[1]['role']='收尾构图与两人站位'
(h/'input').mkdir(exist_ok=True)
for code,role in [('X01','青雉造型'),('X09','赤犬造型')]:
 r,=[v for v in art['references'] if '_'+code+'_' in v['rel_proj']]
 f=p/r['rel_proj']
 assert struct.unpack('>II',f.read_bytes()[16:24])==(830,464)
 g=h/'input'/(code+'.png')
 if not g.exists():sp.run(['ffmpeg','-loglevel','error','-nostdin','-i',str(f),'-vf','scale=2*iw:2*ih:flags=lanczos,setsar=1','-pix_fmt','rgb24','-frames:v','1','-compression_level','6',str(g)],check=True)
 assert struct.unpack('>II',g.read_bytes()[16:24])==(1660,928)
 assets.append(dict(rel=g.relative_to(p).as_posix(),role=role,code=code,sha256=digest(g),size=[1660,928],source=dict(rel=r['rel_proj'],sha256=digest(f),size=[830,464]),transform='2x Lanczos, no crop'))
for a in assets:assert (p/a['rel']).stat().st_size<30_000_000
old=base['jobs'][0]['payload_local']
prompt=old['prompt'].replace('@Image2 规定两位军官的造型和最后一秒的双人构图。','@Image2 规定最后一秒的双人站位、服装和构图。').replace('库赞是尾图左边的高个子','青雉库赞严格参考 @Image4 的五官、眼罩与头发，位于 @Image2 左侧，是高个子').replace('萨卡斯基是尾图右边的高大军官','赤犬萨卡斯基严格参考 @Image5 的五官、军帽与衣领，位于 @Image2 右侧，是高大军官').replace('从指尖沿着尾浪','从指尖沿着尾浪')
assert all('@Image'+str(x) in prompt for x in range(1,6)) and '一圈深蓝细带' in prompt
for l in read(p/'02_short_shots/plan.json')['lines'][:5]:assert prompt.count('「'+l['ja'].split('「')[-1])==1
model='bytedance/seedance-2.5/virtual-portrait-reference-to-video'
cfg=dict(model=model,prompt=prompt,image_urls=[item['rel']for item in assets],aspect_ratio='16:9',duration='30',resolution='720p',generate_audio=True,n=1,seed=old['seed'])
j=dict(name='ph-s25portrait-01-opening',profile='s25-portrait',request_seconds=30,payload_local=cfg,input_map=assets,docs='https://infron.ai/models/'+model+'/api-reference')
base.update(jobs=[j],assets=assets,control_trial_sha256=digest(previous/'trials.json'),bindings={'水兵':'M01','青雉':'X01','赤犬':'X09'},transport='Inline PNG data URLs in image_urls. The stored request uses project-relative paths in place of inline bytes.')
for name,data in [('director.txt',prompt+'\n'),('trials.json',json.dumps(base,ensure_ascii=False,indent=2)+'\n')]:
 path=h/name
 if path.exists():assert path.read_text()==data
 else:path.write_text(data)
print(j['name'],cfg['model'],len(prompt),cfg['resolution'],[d['code']for d in assets])
