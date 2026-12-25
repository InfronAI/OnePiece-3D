from pathlib import Path
import copy, hashlib, json
h=Path(__file__).resolve().parents[1];p=h.parents[1]
s=json.loads((h/'trials.json').read_text())
assets=[];jobs=[]
f=h/'pickups/loose.png'
still=dict(rel='screen_tests/short21_v01/pickups/loose.png',code='解绳原片第 52 帧',sha256=hashlib.sha256(f.read_bytes()).hexdigest(),source='build/infron/clips/ph-open30-01-release.mp4',frame=52)
for before,after,prompt in [('guide','show','固定机位，从已经解开绳结的这一帧继续，保留画面左右关系、胸口那朵粉色蔷薇和两张脸。0到0.7秒左侧军官轻轻抬起一直托着水兵右腕的黑手套，将水兵握起的裸右拳翻到掌心朝上。第一声低声日语「指だ。」嘴张一下，目光落向水兵指头。0.7到1.9秒再说「動かしてみろ。」他把上面那只戴黑手套的手慢慢展开，示范张开五指。水兵出神地看着手，努力张开右拳，五指逐渐展开。2到3秒军官看着指尖停顿，轻轻松开，水兵抬手去看。没有绳子，水兵只有一只右臂入镜，皮肤上保留细窄勒痕。'),('salute','steady','船尾特写，船上仅这一个蓝领巾水兵。0到0.7秒白帽蓝边，少年闭眼把帽檐扶正，留有淡红勒痕的右手拇指和食指松开。0.7到1.65秒他睁眼，吸一口气，缓缓立正，右手微颤，右肘顺势抬起，五指并齐，手掌侧面停在右眉角。1.65秒到3秒维持这个郑重的海军敬礼，短短停顿，海风吹起蓝领结。视点跟着船后退，视野开阔，水兵身后从头到尾都只有海水、桅杆和远在海对面的研究所。两位目送军舰的军官只是栈桥彼端极小的固定色点，远离船舷。镜头稳定，始终没有其他人经过。')]:
 j=copy.deepcopy(next(j for j in s['jobs']if j['name'].endswith('-'+before)))
 j['name']='ph-open30-02-'+after
 cfg=j['payload_local'];cfg['duration']=j['request_seconds']=3
 if after=='show':
  j['input_map']=[still];cfg['start_image_url']=still['rel']
 lines=cfg['prompt'].splitlines()
 if after=='steady':lines[1]=lines[1].split('库赞')[0]
 cfg['prompt']='\n'.join([lines[0],lines[1],prompt,lines[-1]])
 assets+=j['input_map'];jobs.append(j)
out={**s,'assets':assets,'jobs':jobs}
(h/'pickups/trials.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
