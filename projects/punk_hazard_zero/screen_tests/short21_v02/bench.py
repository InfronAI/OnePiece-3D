"""An offline comparison design. No credentials or functions that contact a provider."""
from pathlib import Path
import json,copy
h=Path(__file__).resolve().parent
p=h.parents[1];load=lambda x:json.loads(x.read_text())
plan=load(p/'02_short_shots/plan.json')
a=load(h/'trials.json')
snap=next(j for j in a['jobs'] if j['name'].endswith('-snap'))
seed=next(j for j in load(h.parent/'d01_ab_v01/pilot/trials.json')['jobs']if j['name'].endswith('sd2-a1'))
cl=next(c for c in plan['clips'] if c['id']=='D01-08')
ref=snap['input_map'][0]
grid=[]
for slot,key,j in [('A','kling',snap),('B','seedance',seed),('C','veo',None),('D','wan',None),('E','h3',None)]:
 model=plan['models'][key]
 cfg=copy.deepcopy(j['payload_local'] if j else cl['profiles'][key]['payload'])
 cfg.pop('end_image_url',None)
 cfg.pop('negative_prompt',None)
 cfg['prompt']=snap['payload_local']['prompt']
 cfg['image_url' if key=='veo' else 'start_image_url']=ref['rel']
 grid.append(dict(slot=slot,title=model['label'],settings=cfg,reference=j['docs']if j else model['docs'],sample=snap['name']if slot=='A'else None))
doc=dict(state='design_only',test='D01-08 · 掌外断绳',frames_24fps=48,entry=ref,prompt=snap['payload_local']['prompt'],method='同一首图、同一段动作、同一个中文提示词。每个模型的首条有效输出取前 2 秒，静音、原速、不补帧。保留原始分辨率记录，展示时等高缩放。先看盲标短片，再核对模型。',reject=['绳头穿过身体或手套','烧伤水兵','右腕与手臂分离','看不到断口却已换景'],rubric=[['绳头和断口的运动方向',35],['左右手、肩膀与袖口的连续性',25],['动作的因果与节奏',20],['人物外形和服装',10],['摄影机稳定与画风',10]],rows=grid)
(h/'benchmark.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
