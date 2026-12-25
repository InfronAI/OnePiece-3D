"""Pilot for the isolated five-second dock passage. Produce local metadata, no network."""
from pathlib import Path
from hashlib import sha256
import json,re
from PIL import Image
h=Path(__file__).resolve().parent
p=h.parents[2]
s=p/'02_short_shots'
doc=json.loads((s/'plan.json').read_text())
assert doc['version']=='V06-02' and doc['script_revision']==6 and doc['art_revision']==9
images=[doc['frames'][0]['rel'],str((h/'bridge.png').relative_to(p)),doc['frames'][1]['rel'],doc['clips'][2]['composition']['rel'],doc['frames'][2]['rel']]
codes=['F01a1','V01 · f30','F01a2','D01-03','F01a3']
assert all(doc['clips'][n]['cast'] in ('','M') for n in range(4))
assert [doc['frames'][i]['code'] for i in range(3)]==['F01a1','F01a2','F01a3']
files=[]
for rel,code in zip(images,codes,strict=True):
 path=p/rel
 digest=sha256(path.read_bytes()).hexdigest()
 if rel!=images[1]:assert digest==doc['files'][rel]
 with Image.open(path)as im:
  assert min(im.size)>=300
  files.append(dict(rel=rel,code=code,sha256=digest,size=im.size))
models={
 'k45':('可灵 4.5 Preview','kling/kling-4.5-preview/image-to-video',3,'480p'),
 'k40':('可灵 4.0','kling/kling-4.0/image-to-video',3,'720p'),
 'sd2':('Seedance 2.0','bytedance/seedance-2.0/image-to-video',4,'720p')}
base='单一外港，清晨，左岸锈钢栈桥与跨海拱管，右侧军舰向画右离岸。湿钢板暖金逆光，海面冷蓝，手绘二维赛璐璐，硬边阴影。保持原图线条和色相。'
character='唯一出镜者是同一个歪白帽、黑碎发、蓝领结、卷白袖的年轻水兵。双手裸露，手掌窄。只有右手会被活扣勒住，左手从头到尾无绳无痕。手腕连着前臂、肘和衣袖，各有五指。'
grain='缆桩压在左侧，湿绳向右。微距固定水珠，受力从右传来，一根细丝下坠、猛地弹直，水珠悬空一刹才落下。只响一声绳纤维的细响。粗缆完好。'
reach='沿绳向右迅速拉开，切到船尾中景。水兵从右上方探身，左手捏绳尾，裸右手解最后一个扣。船突然加速，他猛抬头，嘴张开只喊一次日语「待ってください！」末尾右手还在绳扣里。'
pull='从舷外反看。余绳滑过右掌根，收成右腕两圈活扣，五指一张，右肘被拖直，右肩跟着跌出去。他咬牙望向下方，左手慌忙松绳，离舷边还有一点距离。低沉的绞绳声。'
brace='明确切入他的主观俯视，船舷向画右上倾斜。右腕仍被套牢，位置在画右。唯一动作是空着的左手从画左拍住白漆船舷，四指扣紧、指甲刮漆。掌根撑住，透过两臂看见狭窄水缝。'
guard='只出现一根缆绳。不要拍落水，不出现额外手臂、饰物、字幕、配乐或片尾。'
actions=[grain,reach,pull,brace]
bounds=[0,34,72,96,120]
jobs=[]
for model,(label,slug,minimum,resolution) in models.items():
 for index in [4,0,1,2,3]:
  is_b=index==4
  arm='B' if is_b else 'A'+str(index+1)
  duration=5 if is_b else minimum
  f,g=(0,120) if is_b else (bounds[index],bounds[index+1])
  if is_b:
   prompt=base+character+'\n五秒内按以下时刻切换景别，动作只发生一次。保持同一条缆绳的受力方向，先解扣，后被勒，再伸左手。'
   prompt+='\n'+'\n'.join(a+' 秒　'+b for a,b in zip(['0–1.4','1.4–3.0','3.0–4.0','4.0–5.0'],actions))
   prompt+='\n声音随动作走，海浪和引擎连续，呼救被风截短。'+guard
   slots=[0,1,2,3,4] if model=='k40' else [0,4]
  else:
   prompt=base+('无人入画，只拍桩、绳和水珠。'if index==0 else character)
   prompt+=f'\n用完整{duration}秒做一次慢动作，供剪辑变速。起幅与落点按两张图。沿同一方向发力，首尾都不留空。'+actions[index]
   prompt+='\n只完成这一拍，末帧落在指定动作上。'+guard
   slots=[index,index+1]
  payload=dict(model=slug,prompt=prompt,resolution=resolution,duration=duration,start_image_url=images[slots[0]],end_image_url=images[slots[-1]])
  if model=='k40':
   payload['dynamic_range']='sdr'
   if is_b:payload['image_urls']=[images[n] for n in slots[1:-1]]
  if model=='sd2':
   payload.update(duration=str(duration),aspect_ratio='16:9',generate_audio=True,n=1,seed=324632)
  assert not re.search('青雉|赤犬|库赞|萨卡斯基|海贼王',prompt)
  jobs.append(dict(name='ph-ab16p1-'+model+'-'+arm.lower(),label=label,profile=model,arm=arm,first=f,end=g,
                   request_seconds=duration,payload_local=payload,input_map=[files[j]for j in slots],
                   docs='https://api.infron.ai/models/'+slug+'/api-reference'))
assert len(jobs)==15
out=h/'trials.json'
body=json.dumps(dict(project=p.name,plan_sha256=sha256((s/'plan.json').read_bytes()).hexdigest(),duration=5,
                    frame_rate=24,bounds=bounds,assets=files,jobs=jobs),ensure_ascii=False,indent=2)+'\n'
if out.exists():assert out.read_text()==body
else:out.write_text(body)
print([(x['code'],x['size'])for x in files])
