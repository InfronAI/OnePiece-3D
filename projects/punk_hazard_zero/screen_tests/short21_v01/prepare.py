"""Local plan for the first 720 frames. Never dispatch from this file."""
from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent
p=here.parents[1]
old=here.parent/'d01_ab_v01'
plan=p/'02_short_shots/plan.json'
read=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
d=read(plan)
d1=read(old/'story.json')
art=read(p/'01_charter/art_direction.json')
assert sha(plan)==d1['source_key'] and art['confirmed'] and len(art['references'])==36
src=read(p/'02_script/screenplay.json')
assert src['revision']==6 and src['status']=='confirmed'
cuts=[dict(id=c['id'],start=c['first'],end=c['end'],action=c['act'],camera=c['cam'],sound=c['sound'],story=c['original'],key=c['src'],ref=c['pic'],title=c['title'])for c in d1['clips']]
for c,title in zip(d['clips'][12:21],['扶正白帽','右手敬礼','岸上回礼','离开栈桥','白浪拉长','起身伸展','四天','只移眼神','第二道拱管']):
 f=d['frames'][c['key']-1]
 cuts.append(dict(id=c['id'],start=c['in_frame'],end=c['out_frame'],action=c['action'],camera=c['camera'],sound=c['sound'],story=f['text'],key=f['code'],ref=f['rel'],title=title))
assert cuts[-1]['end']==720 and all(a['end']==b['start'] for a,b in zip(cuts,cuts[1:]))
bg='庞克哈萨德研究所外港的清晨，左岸锈栈桥，右侧军舰，拱管通往海面。海蓝反光和斜照的金边。严格延续所给画稿的二维手绘赛璐璐笔触、骨相、比例与硬边暗部。人物转身时服饰随肩移动，眼睛手臂各归其人。'
cast={'M':'年轻水兵白帽蓝边，黑碎发，白卷袖蓝领巾。只有裸右腕有绳痕，左腕干净。','K':'库赞高瘦、浓黑卷发、额头青色眼罩、紫色长袖卷起、白马甲、黄领带、白披风金肩章，手指修长裸露。','S':'萨卡斯基方下巴，压低白帽，红色双排扣西服橙花领，左胸粉花，白披风金穗，两只手都戴黑皮手套。'}
end='人物掌腕、前臂、袖口保持连续，每手五指。镜头中的每个动作只做一遍，结束时留一点风和海的运动。不要镜像、变装、重复身体、生成字幕或音乐。'
jobs=[];assets={}
def take(code,span,seconds,who,ids,action):
 files=[]
 for idx in ids:
  rel=cuts[idx-1]['ref'] if idx else '02_short_shots/continuity_v02/art/D01-05a.png'
  a=assets.setdefault(rel,dict(rel=rel,code=Path(rel).stem,sha256=sha(p/rel)))
  files.append(a)
 cfg=dict(model='kling/kling-4.0/image-to-video',prompt=bg+'\n'+''.join(cast[x]for x in who)+'\n'+action+'\n'+end,duration=seconds,resolution='720p',dynamic_range='sdr',start_image_url=files[0]['rel'])
 if len(ids)>1:cfg['end_image_url']=files[-1]['rel']
 if len(ids)>2:cfg['image_urls']=[a['rel']for a in files[1:-1]]
 ids2=[cuts[x-1]['id'] for x in span]
 jobs.append(dict(name='ph-open30-01-'+code,beats=ids2,profile='k40',request_seconds=seconds,payload_local=cfg,input_map=files,docs='https://api.infron.ai/models/kling/kling-4.0/image-to-video/api-reference'))
take('dip',[5],3,'KS',[0,5],'水线低机位中近景，绝不切手的特写。0到0.7秒库赞蹲在左岸，抬眼看绳；0.7到2秒右肩沉下，肘跟进，黄领带掠过胸前，只有右手食指中指并拢，指尖压破海面，水膜凹下，溅起两粒微小水珠。2到3秒他从水面抬眼望向画右的船，一颗气泡停在水下。后景的萨卡斯基此刻不动。')
take('ice',[6],3,'KM',[6],'延续落指。贴冰面广角，海岸和军舰同框。库赞仍保持半蹲，目光锁向右上方，掌根下压。0到1.1秒，一道窄冰脊从右手下沿白浪闪电般向右上方窜，浪尖逐个凝固，抵住船底，船身猛停。水兵身体还向前一栽，勒着右腕的缆绳中段轻微下垂。后半拍才落下碎冰。不要冻人或大爆炸。')
take('catch',[7],3,'KSM',[7],'同一个广角，栈桥到船的斜线不动。0到1秒萨卡斯基左脚越过库赞伸出的腿，左肩猛送，黑手套左掌攥牢湿绳，左臂肌肉收紧，手套与水兵右腕相隔一掌。1到2秒他压低重心，白披风翻飞，水兵的肩膀跟着一沉，库赞右掌仍压在冰上。两人都盯住绳，末段停住。')
take('break',[8],3,'SM',[8],'低机位同框萨卡斯基的脸、红袖、左手手套和右侧水兵的袖口与右手。镜头沿拳面微微推进。0到0.6秒手套攥紧下压，0.6到1.3秒只在拳头左侧朝向系缆桩的一小截绳股烧红冒出三五粒橙火星，麻绳崩断，左端猛地抽回出画。保留手套至右腕之间的一截短绳。水兵的手远离热源，皮肤不受伤，不要整手着火。')
take('shoulder',[9],3,'SM',[9],'从金穗被绳头擦到的一刹开始。前一秒萨卡斯基拧腰，右肩把弹回的绳头挡到画面左边，金穗剧烈扫起、抖落焦麻。焦点跟回他的眼睛，他转眼确认水兵安全。后景船舷后水兵抱着右腕，吐出压住的气。画幅稳，绳头只掠过一次。')
take('release',[10],3,'SM',[10],'双人近景稳住。0到0.5秒萨卡斯基左手手套托水兵右腕，水兵点一下头。0.5到1.8秒萨卡斯基右手拇指和食指拈着一根绳头轻轻往外挑，两圈松开，麻圈顺着手腕滑落出画，右腕上只剩浅红勒痕。2到3秒托住翻向掌心，水兵的手指仍蜷着。保留两个人的脸和手，全程不要起火。')
take('guide',[11],3,'SM',[11],'从水兵白帽后方看去。先让已经散开的麻绳往下掉出画面，一只黑手套一直由下方托住水兵右手。0.45秒起萨卡斯基皱着眉，看着手掌，低声说一次日语「指だ。動かしてみろ。」两句之间极短停顿。另一只黑手套缓慢摊开示范。水兵俯首看手。镜头微抬对到教他的人的眼睛。')
take('pinky',[12],3,'M',[12],'逆光单人近景，水兵直盯自己留着红痕的右腕，左手在画外。先试着轻蜷右手小指，其余四指已经张开，0.9秒那根小指最后也伸直。水兵眼圈微红，难以置信地眨眼吐气，帽檐被风吹歪，抬起同一只右手去扶帽。保持清晰五指，有力的一小口吸气。')
take('hat',[12,13],3,'M',[12,13],'不切镜，从水兵张开的右手向眼睛移焦，确认五根手指都能动，表情由发怔到松口气。1秒时风掀起白帽，他下巴一收，带勒痕的同一只右手顺势去捉帽檐。后半段闭眼压帽捋正，水滴滑到鼻尖，衣袖随肘转动。')
take('salute',[13,14],4,'MKS',[13,14],'0到1.25秒前景水兵用裸右手捏住白帽蓝边扶正，鼻尖落下一滴水，他睁眼看向左岸。1.25到2.8秒镜头随他直腰拉远，右手离开帽檐颤一下，右肘外展，手指并拢掌缘举至眉尾，收下巴郑重向远处两人敬礼。最后一秒保持，领巾吹起。远处两位军官不移动。')
take('reply',[15],3,'KS',[15],'从船上反打岸上，低角度，萨卡斯基右手黑手套轻碰帽檐一次，微点头后放下。库赞仍蹲着，右手抬离水面轻轻回礼，指尖一滴水掉下去。下方一片薄冰从钢板上崩落入水。1.6秒结束动作，两人的目光追随舰尾向画右。')
take('wake',[16,17],4,'KS',[16],'在二人背后静置全景，一镜到底。左下两人目送军舰向右远离。0到1.7秒船尾穿过第一道巨大拱管，白浪往岸边推开，两件白披风下缘被风掀起。1.7到4秒拱管位置恒定，舰体渐小，尾浪拉成长窄白线，码头倒影在波光里晃动。画外谈话，不让人物转身。')
take('rise',[18,19],3,'KS',[18],'双人腰上中近景，开镜库赞伸懒腰，左肘高举到脑后，右手拇指收在掌心，四根手指正对萨卡斯基。0到1.1秒他继续向上挺腰抬肩，头侧过来，漫不经心开口说「四日だよ。初日は見つかんなかっただけだ。」1.1到2.6秒竖起的四指向对方示意，手停在足够清楚的位置，只有四根伸直。萨卡斯基绷着脸，眼角斜瞥，半拍才有反应。')
take('look',[20,21],3,'KS',[18,21],'0到0.6秒萨卡斯基头不动，只移眼珠看向库赞举着的四根手指，压着火气，低声问「上がわしを推した途端、こうして出てきた。」库赞闭口，左手从脑后放下，右手收回。0.6到2.5秒镜头沿正面中轴退到双人中景，库赞双手滑进裤袋，两人对视，远处军舰从肩间空隙驶入第二道拱管。末半秒留住空间，海风轻动衣角。')
take('arch',[21],3,'KS',[21],'平视对称双人中景保持两人位置和衣服，双手在袋内。萨卡斯基目光压住左边的人，嘴角只说日语最后半句「こうして出てきた。」库赞静静回望，停顿。焦点轻轻从两人眼睛移往肩膀间军舰，军舰逐渐缩进第二道拱门，只剩白浪和烟。衣角轻扬，无人离场。')
out=dict(project=p.name,fps=24,duration=30,plan_sha256=sha(plan),script_sha256=sha(p/'02_script/screenplay.json'),art_sha256=sha(p/'01_charter/art_direction.json'),opening_sha256=sha(old/'compare/mix.mp4'),local_reference=dict(path='reference/BV1MBmdzrEgv.mp4',sha256=sha(p.parents[1]/'reference/BV1MBmdzrEgv.mp4'),use='本机核对卷发、肩线、红袖和金穗。无原片画面或音频送模、入剪。'),cuts=cuts,assets=list(assets.values()),jobs=jobs)
s=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
f=here/'trials.json'
assert not f.exists() or f.read_text()==s
f.write_text(s)
print(len(cuts),len(jobs),sum(j['request_seconds'] for j in jobs))
