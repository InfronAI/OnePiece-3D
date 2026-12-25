"""Build local shot recipes and input-frame provenance. No API calls."""
from pathlib import Path
from hashlib import sha256
import subprocess as sp,json
h=Path(__file__).resolve().parent;p=h.parents[1];q=h.parent;v=q/'short21_v01'
read=lambda f:json.loads(f.read_text())
digest=lambda f:sha256(f.read_bytes()).hexdigest()
a=read(v/'trials.json')
assert digest(v/'clean.mp4')==read(v/'manifest.json')['outputs']['clean.mp4']
assets={}
def takeframe(n):
 f=h/'input'/f'V01-f{n}.png'
 if not f.exists():
  sp.run(['ffmpeg','-nostdin','-v','error','-i',str(v/'clean.mp4'),'-vf','select=eq(n\\,%d)'%n,'-frames:v','1',str(f)],check=True)
 ref=f.relative_to(p).as_posix()
 assets[ref]=dict(rel=ref,code=f'V01 · f{n}',sha256=digest(f),frame=n,source='screen_tests/short21_v01/clean.mp4',source_sha256=digest(v/'clean.mp4'))
 return ref
jobs=[]
def add(name,numbers,refs,where,action):
 media=[]
 for x in refs:
  f=takeframe(x[1]) if isinstance(x,tuple) else a['cuts'][x-1]['ref']
  meta=assets.setdefault(f,dict(rel=f,code=Path(f).stem,sha256=digest(p/f)))
  media.append(meta)
 prefix='手绘二维动画电影，研究所外港，潮湿钢铁，金色低角度阳光，冷蓝海水，硬边赛璐璐阴影。严格匹配输入图的线宽、镜头轴线、左右关系、色彩和人体比例。'
 prompt=prefix+'\n'+where+'\n'+action+'\n单一连续动作，只做一次。每只手五指，肩肘腕和袖口解剖结构连续，布和头发的运动略晚于身体。环境声同步，无配乐、文字、转场特效。'
 cfg=dict(model='kling/kling-4.0/image-to-video',duration=3,resolution='720p',dynamic_range='sdr',prompt=prompt,start_image_url=media[0]['rel'])
 if len(media)>1:cfg['end_image_url']=media[-1]['rel']
 jobs.append(dict(name='ph-polish30-01-'+name,beats=[a['cuts'][x-1]['id']for x in numbers],profile='k40',request_seconds=3,payload_local=cfg,input_map=media,docs='https://api.infron.ai/models/kling/kling-4.0/image-to-video/api-reference'))
sail='黑碎发年轻水兵，歪戴白帽蓝边，白衬衫卷袖，深蓝领结。两只裸手。左手靠近身体，只有伸向画面左下方的右手会受力。侧光从左后方来，军舰向画右离开岸边。'
guard='萨卡斯基白帽压低，方颌，暗红西服、左襟粉色蔷薇、橙花领、金肩章白披风，始终戴黑皮手套。船上同一位白帽蓝领年轻水兵，赤裸右腕有两圈绳扣。'
duo='画左库赞，黑卷发、额上青色眼罩、紫色袖口、黄领带、白马甲白披风。画右萨卡斯基白帽、方颌、红西装、橙花领、左胸蔷薇、黑手套、金肩章白披风。'
add('line',[1],[1],'100毫米微距，视点贴近码头锈色粗缆桩，麻绳从桩上向画面右方伸展。背景海面与拱管失焦。','0到0.6秒，镜头沿着湿麻绳向右平移一小段，右方传来一次紧绷的震动，拧在一起的麻丝逐根绷直。0.6到1.1秒，一小滴向下坠的水珠被甩离绳子，阳光在水珠里一闪。焦点在前景，浪花拍过下方。余下时段水珠落出画面，主绳继续拉紧，不断开。')
add('call',[2,3],[('v',34),3],sail,'单一向前的轨道运动，从外舷向水兵右肩迅速靠拢，保持海平线稳定。0到0.55秒，低头解绳，右手正探入一圈松绳，左手捏住绳头，突然受力，左手松开。0.55到1.45秒，右肘被拽直，他猛地抬脸向岸上的人喊日语「待ってください！」表情惊急，嘴唇顺着短促的音节开合一次，喊完咬牙。1.45到2.3秒，松绳滑过右手掌根变成右腕上的两圈活扣，肩被向画左下方扯出，白帽歪斜，镜头顺右臂推到尾图的惊愕近景。只有一根缆绳。')
add('panic',[2],[2],sail,'在同一个景别内完成。0到0.5秒他扭头看到手腕被缆绳挂住，嘴唇合拢。0.5到1.5秒猛抬头朝左侧码头，攥绳的右手被向下拉，急喊一次日语「待ってください！」下颌和嘴唇按语音自然开合，左手离绳。1.5秒到2秒，甲板一顿，身体猛向前，左手朝舷沿抓，右手仍然在缆绳中。机位顺着绳索推向他，脸一直清晰，头发被风向后吹。')
add('cross',[6,7],[6,7],'库赞在左侧，黑卷发、紫袖、白披风，蹲姿，右手压在冰上。画面右上方白帽蓝领水兵在船舷，只有右腕被缠。'+guard,'稳定广角，没有换景。0到0.65秒，海面一条薄冰追上船，船头一顿。0.65到1.8秒，红西服军官萨卡斯基从画左后方冲入，沿码头从库赞身后大步迈过去，上半身压低，白披风向他身后飘起。库赞为他侧身让出半个身位。1.8到2.5秒，萨卡斯基只用左手戴黑手套一把攥紧绳子，距离水兵右腕一掌。最后半秒压低重心，绳子绷紧，所有人保持受力方向。')
add('snap',[8],[8],guard,'略微俯拍，机位锁住拳头和绳子的交点，萨卡斯基的脸一直留在左上。0到0.55秒，左拳手套慢慢压低绳子，只有手套以左一小寸发红。0.55到0.95秒，左下方发橙红光的麻绳突然完全断成两截！绳纤维散开，一小滴岩浆向下坠。左侧绳头被拉力瞬间弹回画面左下，离开画面，露出背后海水。一小撮暗红火星沿着画面底边横着飞远。手套还抓着右半段短绳，靠近水兵的手腕清洁无火苗。1到3秒，手套松劲，身体向前挡住水兵。绳子永远只在画面下三分之一，完全远离脸和肩。')
add('cover',[8,9],[8,('v',258)],guard,'0到0.85秒近景，萨卡斯基左手握住缆绳，岸侧发红的绳股在拳头下面猛地崩断。游离端向画左下方远远抽回，留在画面底部，所有火星都贴着钢板弹开，绝不往上飞。0.85到1.1秒，空的海面，绳子已经退出左侧画外。1.1到2.35秒，同一机位顺着萨卡斯基抬头的动作轻推，男人猛地拧腰，右肩与白披风挡在水兵面前，只有逆风吹起金色流苏。背景水兵抱住自己右腕，张嘴急喘。2.35到3秒，肩穗落下。肩膀上始终只有金穗，绳子不得接近头部和肩膀。')
add('shield',[9],[('v',257)],guard,'只拍断绳后冲过去保护水兵的反应镜头。全程保持干净画面。肩膀上没有任何绳子，断头已弹入下方画外。0到0.5秒军官拧腰挺起右肩，带起一阵气流，金穗从肩章外端向左上方扬起，白披风向后张开。0.5到1.4秒他沉肩站稳，眼睛移向右边，朝受惊水兵转回脸。水兵刚才抱紧自己右腕的小臂慢慢放松，嘴形从惊叫收成一小口喘气。1.4到3秒，军官垂眼回身去看水兵的手，肩章和披风顺势回落，镜头跟着视线轻轻下摇。')
add('question',[20,21],[21],duo,'正面双人中近景。先把焦点落在右侧军官的下半张脸，0.12秒起他盯住左侧的人快速低声开口说一次日语「上がわしを推した途端、こうして出てきた。」前半句下颌自然上下，1.35秒短促闭唇停顿，1.5到2.55秒后半句下巴微抬，句尾闭嘴。只有右边军官说话。左侧卷发者全程闭口看着他，微微挑眉。镜头徐徐后退半步，军舰清楚地缩进二人之间的拱管，披风下摆只随风动。')
book={k:a[k]for k in ['project','fps','duration','local_reference','plan_sha256','script_sha256','art_sha256']}
book.update(assets=list(assets.values()),jobs=jobs,base='screen_tests/short21_v01',base_sha256=digest(v/'manifest.json'))
file=h/'trials.json';s=json.dumps(book,ensure_ascii=False,indent=2)+'\n'
assert not file.exists() or file.read_text()==s;file.write_text(s)
print(len(jobs),len(assets))
