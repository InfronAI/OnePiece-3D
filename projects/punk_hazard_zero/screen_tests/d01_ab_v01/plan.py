"""Offline comparison notes. Never writes approvals, submits requests or replaces the live cut."""
from pathlib import Path
from hashlib import sha256
import json
from decimal import Decimal
HERE=Path(__file__).resolve().parent
P=HERE.parents[1]
S=P/'02_short_shots'
Q=P/'screen_tests'
read=lambda f:json.loads(f.read_text())
sha=lambda f:sha256(f.read_bytes()).hexdigest()
doc=read(S/'plan.json')
film=read(P/'02_script/screenplay.json')
scene=film['document']['scenes'][0]
assert film['revision']==doc['script_revision']==6 and film['status']=='confirmed'
assert film['published_key']==doc['production_key'] and scene['id']=='D01' and scene['seconds']==16
assert doc['version']=='V06-02' and doc['fps']==24
old=read(S/'versions/V06-01/plan.json')
assert sha(S/'versions/V06-01/plan.json')==doc['opening']['archive_key']
selected=doc['clips'][:12]
src=doc['frames'][:8]
assert all(f['scene']=='D01' and f['text'] in scene['body'] for f in src)
assert [f['start'] for f in src]==[0,14,30,50,65,85,110,145]
assert [c['start'] for c in old['clips'][:12]]==[0,14,30,40,50,65,75,85,97,110,126,145]
# Each row is staged independently of the approved short-shot edit.
rows=[
('湿绳受力','85 mm 微距，水珠与绳纤维处在同一焦面。缆桩压左，绳向右下出画。',
 '第一声先于晨光。粗绳还稳稳缠在桩上，只有一根细丝被绷弯。水珠向最低点滑了半粒。细丝突然弹直，水珠悬住一瞬，绳股仍完整。',
 '一声脆响贴耳，远处闷闷的引擎声渐近。','水珠留在画中，顺绳斜线切到船尾。','只弹细丝，主缆不断。'),
('船在走，手没松','贴绳急拉到 35 mm 中景，拱管留在画左。水兵在右上，脸、右肩和两臂同框。',
 '水兵俯身压低帽檐，左手捏住绳尾，右手探入最后一扣。船向画右离岸，他抬眼才发现船岸间已裂开一道水缝。下唇一抖，右手急抽，左手松绳去找支撑。',
 '水兵喊「待ってください！」。引擎声顶住后半句，别把叫喊延长到下一个动作。','视线跟着右腕下坠，左手尚未够到舷边。','解扣、抬眼和松开左手有先后。'),
('活扣咬住右腕','过船舷反看，50 mm 中近景。画左下的绳子斜着连到右肩，歪帽和双眼留在画内。',
 '余绳掠过掌根，两圈麻绳紧贴右腕。先是五指骤张，再是肘关节被拉直，最后肩窝被带向船外。水兵咬住牙，左掌擦过栏边抓空。',
 '麻股绞紧，呼吸猛断。','眼珠向下，左掌悬空，右腕已套牢。','左腕始终干净，身体随绳的拉力走。'),
('左掌撑住船舷','切水兵主观俯视，轻微倾斜后刹住。画右是受缚右腕，画左是自由左手。',
 '左手先落掌根，再用四指扣牢白漆栏沿，大拇指留在里面。指甲刮掉一线白漆，身子被拦住。两截卷白袖之间，舷外水缝窄得只剩一线亮。',
 '短促刮漆声，浪声骤近。','循水缝的反光切到栈桥边。','左手只撑栏，不去拉第二根绳。'),
('青雉俯身触海','贴近水线的 40 mm 中近景，脸在上半，右肩、肘、紫袖、腕与两指连在同一画幅。',
 '库赞已经屈下一膝。先抬眼确认绳子的方向，肩膀才跟着下沉，黄领带从胸前荡向右侧。右手只伸食指和中指，压破水膜。第一颗气泡刚升起就停住。他眼神转向船。萨卡斯基在远处还没动。',
 '领带擦过马甲，触水瞬间抽走浪声，停半拍。','气泡凝住，手指留在水中。','能同时读到库赞的眼神和两根手指。'),
('冰脊追上船底','切低机位侧面全景。左下保持库赞侧脸和手臂，向右带到高处的白帽。',
 '冰从两指间起一条窄线，贴着翻卷的尾浪咬住船底，浪尖化成透明硬边。船身先停，桅杆还向前弯，腕侧绳股随即有了半拍松量。库赞仍蹲在左下。',
 '冰裂由左向右传开，船壳闷响晚半拍。','船停桅弯，右腕暂时卸力。','先触水再生冰，先停船再松绳。'),
('隔腕一掌','保留左岸右船全景，焦点从紫袖移到跨入画面的暗红衣袖，三人同时可见。',
 '库赞右手撑住新冰，长腿沿桥面伸开。萨卡斯基跨过这条腿，左肩送出，左手黑手套攥住绳子。拳头到水兵的裸右腕之间，特意留出整整一掌距离。目光落在这段空隙上。',
 '鞋底碾过冰粒，皮手套攥紧。','左手截绳，先让人看清留出的距离。','握的是绳，手套不压水兵腕骨。'),
('热只到断口','过臂近景。左手黑手套在前，沿红袖能看见赤犬的脸，右侧留足白袖和手腕。',
 '萨卡斯基把水兵小臂压低。握绳的左手向下沉，只有靠岸一侧的绳股从指缝透红。一撮麻丝卷黑，绳芯断开。水兵一侧还留短绳和两圈活扣，皮肤没有被火碰到。',
 '短促一声嗤响，无爆炸。','断头回抽，金穗刚进入绳头路径。','断点在手套靠岸一侧，左手仍戴黑手套。'),
('肩挡回抽','从水兵眼睛高度看过去，金穗与白披风近，水兵歪帽在肩后。',
 '绳头突然抽回。萨卡斯基松开左手，拧腰转身，用右肩隔在绳和水兵之间。金穗被扫起，焦麻落地，水兵才抱着仍有绳圈的右腕吐出憋住的气。',
 '鞭声、细屑落钢板、喘息，依次可辨。','断麻落地，水兵把右腕收向胸前。','先挡住绳头，再听见水兵喘气。'),
('挑开死结','越过水兵白帽近看。萨卡斯基的低眉、左右手和水兵右腕同框。',
 '动作忽然放轻。萨卡斯基皱眉，左手从下面托住腕骨，右手黑手套的拇指和食指捻出焦麻绳头，慢慢挑松。水兵只会点头。麻圈落下，右腕露出浅红勒痕，拳还蜷着。',
 '两下很轻的皮革摩擦，短绳掉在钢板上。','勒痕只在右腕，拳心向下。','两只手套分工清楚，水兵的手小一圈。'),
('翻掌示范','固定双手近景。保留赤犬红袖和帽檐，水兵卷白袖从对侧进入。',
 '萨卡斯基左掌托着水兵的右腕，将他的拳心轻轻翻朝上。说第一句时停一下，等水兵看向手，自己才把带黑手套的右掌摊开示范。水兵照着做，视线不敢移开。',
 '萨卡斯基低声说「指だ。動かしてみろ。」只说一次，停顿落在两句之间。','两只掌心向上，一只黑手套，一只裸手。','先翻掌再示范，声音不能提前到解绳。'),
('最后一根手指','近景沿水兵右手上移，焦点从小指转到眼睛与被吹起的白帽。',
 '水兵右手的拇指、食指先伸开，中指、无名指跟上。小指独自蜷着。萨卡斯基的目光停住，整只手等待。小指最后伸直，他才松手。风掀白帽，水兵用同一只右手追帽出画，留下空隙。',
 '等待时只有一口浅呼吸，最后才响起帽布拍风。','出点停在追帽，接帽动作留给下一场。','观众能看清小指停顿和随后松手。')]
cast={
'M':'同一位黑碎发年轻水兵，歪白帽两道蓝边，蓝领结、白袖卷至前臂，双手裸露。只有右腕会被绳套住，左腕始终干净。',
'K':'库赞身材修长，黑卷发，绿菱格眼罩推在额头，紫衬衣、黄领带、白马甲、金穗白披风。右手裸露，肤色暖棕，手指修长。',
'S':'萨卡斯基方颌，帽檐压低，暗红双排扣、橙花领、左襟粉蔷薇、金穗白披风。红袖接黑皮手套，两只手都戴手套。'}
place='清晨的研究所外港，左岸锈钢栈桥与拱管，右侧军舰向右离岸。左后方暖金轮廓，海面反冷蓝。手绘赛璐璐，墨线有轻重，人物暗部成整块。'
def stamp(t):
 return f'{t//10:02d}.{t%10}'
shots=[]
for i,((title,cam,act,snd,land,check),c,v) in enumerate(zip(rows,old['clips'][:12],selected,strict=True)):
 a,z=c['start'],c['stop'];f=src[c['key']-1]
 pic=v.get('composition') or f
 assert f['start']<=a<z<=f['stop'] and sha(P/pic['rel'])==doc['files'][pic['rel']]
 roles=''.join(cast[x] for x in v['cast'])
 if i==3: roles='只看同一个水兵的两条前臂和卷白袖，右腕两圈绳，左腕干净。'
 if i==0: roles='纯缆桩微距，人物不入画。'
 secs=(z-a)/10
 short=f"{place}\n{roles}\n{cam}\n0 至 {secs:g} 秒，{act}\n{snd}{land}\n到 {secs:g} 秒时已经完成本拍，余下时间维持末态，保留环境微动，不重做动作，不添加字幕、配乐或新人物。"
 shots.append(dict(id=c['id'],title=title,range=stamp(a)+'–'+stamp(z),seconds=secs,first=c['in_frame'],end=c['out_frame'],cam=cam,act=act,sound=snd,land=land,check=check,src=f['code'],original=f['text'],pic=pic['rel'],source_pic=f['rel'],pose=v.get('opening_pose',{}).get('rel'),short=short,cast=v['cast']))
# B keeps the script's own action and dialogue times. OK to cut cameras inside one request.
description='第一日清晨，16 秒，外港救援。允许在规定的动作节点换机位。完整的一次救援，视线从水珠到右腕，从右腕到指尖，再回到受缚的手。始终保持岸左船右。'
timed='\n\n'.join(f"{c['range']} 秒　{c['title']}\n{c['cam']}{c['act']}{c['sound']}" for c in shots)
long=description+'\n'+place+'\n'+'\n'.join(cast.values())+'\n\n'+timed+'\n\n两句日语只说一遍。先听见纤维绷响，再看到人被拽走。先冰停船再握绳，先小指伸直再松手。不要跳到下一场，不叠加字幕和配乐。'
aText='\n\n'.join(f"{v['id']}　{v['range']} 秒　{v['title']}　/　原分镜 {v['src']}\n{v['short']}\n接点　{v['land']}\n校验　{v['check']}"for v in shots)
tag='《松手》　剧本 V06　/　16 秒　/　文字审阅稿，未生成整幕\n'
(HERE/'A.txt').write_text(tag+'A　12 段，时间按成片标记。原生生成时长与剪辑取用时长分开核对。\n\n'+aText+'\n')
(HERE/'B.txt').write_text(tag+'B　单次生成的分时脚本。\n\n'+long+'\n')
refs=[dict(code=f['code'],rel=f['rel'],caption=f['caption'],text=f['text']) for f in src]
assert len(shots)==12 and sum(c['end']-c['first']for c in shots)==384 and all(1<=c['seconds']<=2 for c in shots)
assert all(x['first']==y['end']for x,y in zip(shots[1:],shots))
plan=dict(scene=scene['title'],scene_id='D01',fps=24,seconds=16,revision=6,art_revision=doc['art_revision'],source=scene['body'],anchors=refs,
          clips=shots,long=long,submitted=False,source_key=sha(S/'plan.json'))
(HERE/'story.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
print(len(shots),len(long),sum(c['end']-c['first'] for c in shots))
