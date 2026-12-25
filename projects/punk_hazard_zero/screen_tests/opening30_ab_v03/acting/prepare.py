"""M01 acting test using the actual approved image as the starting frame. No network."""
from pathlib import Path
from hashlib import sha256
import json
h=Path(__file__).resolve().parent
p=h.parents[2]
def read(f):return json.loads(f.read_text())
def digest(f):return sha256(f.read_bytes()).hexdigest()
base=read(h.parent/'m01/trials.json')
art=read(p/'01_charter/art_direction.json')
assert art['revision']==9 and art['confirmed'] and digest(p/'01_charter/art_direction.json')==base['art_sha256']
r,=[x for x in art['references'] if '_M01_' in x['rel_proj']]
m=base['assets'][2]
assert m['code']=='M01' and m['rel']==r['rel_proj'] and digest(p/m['rel'])==m['sha256']
m['role']='首帧 · 歪帽新兵'
prompt="""从这张水兵角色原图接着演六秒。原创二维手绘港口短片，竖构图，一个连续的中近景。镜头只留在这名成年新兵身上。他刚刚脱险，终于发现右手还能动，匆忙扶正帽子，向岸边郑重敬礼。以首帧的脸型、眼距、发际、肤色和体格为准。单条深蓝带的白色无檐水手帽，黑色短碎发，卷至肘上的白袖，双蓝边水手领和蓝领巾结。维持同一人同一套衣物，左眼下皮肤干净，保持原画的线宽与硬边阴影。画面左侧举起的手是他的右手，右腕留一圈浅红勒痕，左手始终撑着金属栏杆。整个镜头脸、帽顶、抬起的手和手肘都有空间，手腕与前臂连续，五根手指自然弯曲。
0至1.4秒，沿首帧眼神，他屏息盯着自己的右手，蜷起的小指最后一点点打开，五个指头终于全伸直，水滴从小指下坠。瞳孔循着指尖移动，下颌合拢，长出一口气，肩膀沉下去。
1.4至3.2秒，左边吹来一阵海风，帽子向右滑动，黑发与蓝领巾随风扬起。他用同一只右手捉住白帽的蓝边，把歪帽轻轻按正，短促闭眼再睁眼，眼神从手移向远处的岸边。
3.2至4.6秒，右手离帽沿一掌，挺起胸口，指尖并拢，手肘向外提起，右手食指触到右眉上缘，完成标准的军礼。眼神由惊讶转为认真，嘴角一点点放松。
4.6至6秒，保持敬礼与眼神。摄影机随船轻轻后移，始终不越轴，背景栈桥和跨海管道产生柔和视差，阳光在水面碎成小片。清晨暖色轮廓光和海面蓝反光保持稳定。只听见短促吸气、呼气、风声、衣服摩擦、船尾水声，没有说话、音乐、解说或字幕。"""
model='bytedance/seedance-2.5/image-to-video'
cfg=dict(model=model,prompt=prompt,start_image_url=m['rel'],aspect_ratio='adaptive',duration='6',resolution='1080p',generate_audio=True,n=1,seed=20261223)
job=dict(name='ph-s25acting-01-m01',profile='s25-acting',request_seconds=6,payload_local=cfg,input_map=[m],docs='https://api.infron.ai/models/'+model+'/api-reference')
base.update(jobs=[job],assets=[m],duration=6,line_ids=[],script_range=['D01 [14.5,16)','D02 [0,4.5)'],baseline_range=[14.5,20.5],test='歪帽新兵 · 伸指、扶帽、敬礼的独立表演试拍')
for name,data in [('director.txt',prompt+'\n'),('trials.json',json.dumps(base,ensure_ascii=False,indent=2)+'\n')]:
 path=h/name
 if path.exists():assert path.read_text()==data
 else:path.write_text(data)
print(job['name'],cfg['model'],len(prompt),[d['code']for d in base['assets']])
