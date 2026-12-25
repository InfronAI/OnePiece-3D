"""Bind the single confirmed opening sailor to the same D01-D02 material. No API calls."""
from pathlib import Path
from hashlib import sha256
import struct,json
h=Path(__file__).resolve().parent
p=h.parents[2]
def read(f):return json.loads(f.read_text())
def digest(f):return sha256(f.read_bytes()).hexdigest()
base=read(h.parent/'trials.json')
art=read(p/'01_charter/art_direction.json')
assert art['revision']==9 and art['confirmed'] and digest(p/'01_charter/art_direction.json')==base['art_sha256']
r,=[x for x in art['references'] if '_M01_' in x['rel_proj']]
f=p/r['rel_proj']
assert '歪帽新兵' in f.name and not f.is_symlink() and f.resolve().is_relative_to(p.resolve())
size=list(struct.unpack('>II',f.read_bytes()[16:24]))
assert size==[1086,1448] and f.stat().st_size<30000000
assets=base['assets']
assert [x['code']for x in assets]==['F01a1','F02b2']
assets[0]['role']='开场构图';assets[1]['role']='两位军官与收尾构图'
assets.append(dict(rel=r['rel_proj'],role='水兵唯一造型 · 歪帽新兵',code='M01',sha256=digest(f),size=size,art_revision=art['revision'],art_note=r['note']))
original=base['jobs'][0]['payload_local']
prompt=original['prompt'].replace('第一张图是第零秒，第二张图仅规定最后一秒的双人构图和两位军官的长相。','横向宽银幕 16:9。@Image1 规定开场锈红缆桩和外港的构图，@Image2 规定两位军官的造型和最后一秒的双人构图。@Image3 是从解缆到敬礼全程唯一的水兵人物设定，严格依照它画脸、手和衣服，不直接插入设定图。')
prompt=prompt.replace('水兵是瘦削的成年新兵，黑色短碎发，歪白帽两道蓝边，白色海军水手服卷袖，蓝色领巾。','水兵严格照 @Image3 的瘦削成年海军新兵画。暖棕皮肤，窄脸收下巴，眉毛细长，黑色短碎发，左眼下方皮肤干净无疤。帽子依原图，一圈深蓝细带的无檐歪白水兵帽，卷到肘部的白袖，双蓝边水手领，胸前深蓝领巾打结。五指细长，露出手肘和窄手腕。受惊、松一口气、敬礼只改变眉眼嘴角和呼吸，发际、五官间距、下颌轮廓和身形不变。')
prompt=prompt.replace('两人侧脸与手都留在近景。','两人侧脸与手都留在近景。水兵五官和手形回看 @Image3，小指伸开后五指全部清楚分开，掌心放松。').replace('接同一只有红痕的裸右手，风掀白帽，水兵赶紧捉住帽檐扶正。','接 @Image3 同一名水兵有红痕的裸右手，风掀白帽，他赶紧捉住帽边扶正。').replace('脸、紫袖和右手同框','完整的脸、紫袖、肘和右手同时入画，头顶留出空间').replace('将右拇指收起，只举四根手指','将右拇指折在掌心，食指、中指、无名指和小指四根同时伸直，掌心朝前')
assert all(v in prompt for v in ['@Image1','@Image2','@Image3','一圈深蓝细带']) and len(prompt)<3000
for l in read(p/'02_short_shots/plan.json')['lines'][:5]:assert prompt.count('「'+l['ja'].split('「')[-1])==1
model='bytedance/seedance-2.5/reference-to-video'
cfg=dict(model=model,prompt=prompt,image_urls=[item['rel']for item in assets],aspect_ratio='16:9',duration='30',resolution='1080p',generate_audio=True,n=1,seed=original['seed'])
job=dict(name='ph-s25m01-01-opening',profile='s25-m01',request_seconds=30,payload_local=cfg,input_map=assets,docs='https://api.infron.ai/models/'+model+'/api-reference')
base.update(jobs=[job],assets=assets,control_trial_sha256=digest(h.parent/'trials.json'),character_binding={'D01':'M01','D02':'M01'})
for name,data in [('director.txt',prompt+'\n'), ('trials.json',json.dumps(base,ensure_ascii=False,indent=2)+'\n')]:
 path=h/name
 if path.exists():assert path.read_text()==data
 else:path.write_text(data)
print(job['name'],cfg['model'],len(prompt),[d['code'] for d in assets])
