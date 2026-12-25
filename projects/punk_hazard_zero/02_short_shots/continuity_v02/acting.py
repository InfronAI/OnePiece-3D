"""Opening sequence revision. Original scene text and storyboard IDs remain stable.
Times are edit decisions, measured in tenths of a second. All touch points have an owner.
"""
from pathlib import Path
from hashlib import sha256

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
# Model sheets fix anatomy and costume. Storyboards supply staging and screen direction.
PEOPLE = {
    'M':('水兵','M01','歪白帽、黑碎发、蓝领结与卷起的白袖。手掌较窄、肤色偏暖，双手裸露。'),
    'K':('青雉·库赞','X01','黑卷发，绿菱格眼罩推在额头，紫衬衣、黄领带、白马甲和金穗白披风。身材修长，裸手暖棕，指节长而分明。'),
    'S':('赤犬·萨卡斯基','X09','白帽绿带，方颌，暗红双排扣、橙花领、粉蔷薇和金穗白披风。宽肩，红袖紧接贴手黑皮手套。')
}
# A pose is a proposed composition, never a previously generated video frame.
# The fifth shot holds a readable face for all 72 frames, including the moment of contact.
SHOTS=[
    (0, 'F01a1', '微距', '水珠悬停', '',
     '锈红缆桩逆光，湿绳绕着桩身', '绳股吃力，一根细丝先下弯再弹直', '水珠脱离细丝，短暂悬在半空',
     '85 mm 固定在纤维和水珠上。沿绳的斜线接到船尾', '细丝干响，远处引擎已起',
     {},'缆桩留在画左。用绳子的拉力引出人。'),
    (10,'F01a2','中远景','水兵解扣','M',
     '栈桥在左，船尾向右离岸，水兵压低身子', '右手探进最后一扣，船一走，余绳从掌心滑向腕骨', '他喊出声，左手松开绳尾去找舷沿',
     '顺绳抬到歪帽和眼睛，右肩、肘、手腕同时可见', '引擎压近，呼救切入',
     {'M':'右手伸进活扣，左手起先捏住绳尾，再松开去撑船舷。白袖只卷到前臂。'},'先看清水兵在用哪只手解扣。'),
    (23,'03','中近景','右腕受力','M',
     '水兵还想把右手抽回来', '活扣在右腕收死，指节绷开，力从前臂一路拽到肩窝', '右臂被拖直，左掌悬在栏边',
     '从船舷外反看水兵，绳到右腕的斜线始终在画内，眼神最后落到左下的水缝', '麻股绞紧，呼吸断半拍',
     {'M':'右腕两圈湿麻绳，绳尾拉向栈桥。左腕无绳，左掌尚未落地。'},'右腕被勒，身体随之失衡。'),
    (33,'F01a3','主观近景','左手撑栏','M',
     '右臂被拖直，左掌悬在栏边', '左掌拍住白漆，四指勾住栏外沿，拇指留在栏内', '指甲刮下一道漆皮，水兵从两臂之间看见海面',
     '顺水兵的视线切主观俯视。带出两截白袖和两侧前臂，落点是船帮下那道窄水缝', '指甲刮漆盖过引擎',
     {'M':'画右的右腕仍被绳套住，画左的左掌独自撑栏。换视角不换手。'},'前一镜看人失衡，这一镜从他眼里看下去。'),
    (43,'05','水线仰视中近景','青雉探身入水','KS',
     '循水兵视线落到栈桥边。库赞看了一眼被拽直的右臂，屈膝探身', '右肩送向桥外，肘略屈，紫袖退到前臂。裸右手仅食指、中指并拢压破水膜', '气泡停在两指旁，库赞抬眼看向船，脸与手仍在同一画面',
     '0–0.8 秒先读库赞的眼睛和屈膝。0.8–2.1 秒随右肩下沉至水线。2.1–3 秒稳住，水线只占下四分之一。全程同框看清脸、右肩、紫袖、手腕和指尖',
     '领带扫过马甲，水膜轻响，接触后抽掉浪声，留一口静默',
     {'K':'右肩到右腕一线连通。卷起的紫袖露出瘦长前臂，裸右手的食指、中指入水，另三指自然收拢。',
      'S':'停在库赞后侧，白帽与红西装虚在景深里，尚未伸手。'},'从他决定出手，一直看到水静下来。三秒内都看得到脸。'),
    (73,'06','侧面全景','冰沿尾浪刹船','KM',
     '库赞仍压着重心，右手两指留在水里', '冰脊沿尾浪从左下追到右方船底，船身顿住', '桅杆仍在向前弯，水兵右腕的绳子短暂卸力',
     '贴水侧面拉开，库赞的侧脸、肩与右手留在左侧，冰脊把目光带到右侧船身和舷边的水兵', '第一声冰裂由左向右，船底随后低鸣',
     {'K':'同一只裸右手、同样的两根手指。肩在上、肘在外，左腿沿桥面让出支点。',
      'M':'船舷右上，白帽下压，右腕仍在绳圈内。'},'让观众顺着指尖看见整条船停下。'),
    (83,'F01b1','三人全景','隔腕一掌','KSM',
     '冰托住船底，库赞一腿横在桥边', '萨卡斯基跨过那条腿，左肩前送，探过船舷截住缆绳', '左手黑皮手套攥紧，离水兵右腕恰好一掌',
     '守住左岸右船。焦点从库赞指下的冰让给跨入的红衣身影，三个人的位置同时可读', '鞋底碾冰，黑皮手套攥紧',
     {'K':'右掌从两指触水转为撑住新冰，白裤长腿横在低处。','S':'从库赞身后跨出，红色左袖接黑皮手套，左手握绳，右手留在身侧。','M':'右腕受缚，白袖在画右。黑手套离皮肤始终一掌宽。'},'先认清三个人，再切到握绳处。'),
    (93,'08','过臂近景','掌外断绳','SM',
     '萨卡斯基瞥一眼水兵的右腕，黑手套压住缆绳', '左前臂向下一沉，红光仅从靠岸一侧的指缝渗出', '绳芯断开，岸端回抽，腕边只剩一截短绳',
     '近处是受力的左手和缆绳，向上能顺红袖看到萨卡斯基的脸，画右始终留出水兵的袖口', '一声短促的焦麻爆响',
     {'S':'握绳的仍是左手，黑手套保留五指轮廓。热只在背离水兵的断口亮。','M':'右腕在手套外一掌，皮肤、白袖和剩余绳圈没有火星。'},'火停在手套外侧，观众看得见他留出的距离。'),
    (103,'09','肩部双人近景','替水兵挡住回抽','SM',
     '断绳朝栈桥甩回，水兵来不及躲', '萨卡斯基向内转身，用右肩隔开绳头和水兵的脸', '绳屑扫落金穗，水兵把右手收回胸前，才吐出半口气',
     '从水兵的眼睛高度平看。近处白披风与金穗截住绳头，肩后留着歪帽和惊睁的眼睛', '麻绳抽过披风，呼吸声回来',
     {'S':'左手卸力，右肩随转身前挡。金穗连在白披风上，露出红西装花领。','M':'躲到肩后，右腕依旧留着短绳，两手收在胸前。'},'用肩挡住回抽，救人才算完成了一半。'),
    (113,'10','越肩近景','挑开死结','SM',
     '水兵右拳死死攥住，腕边还缠着两圈焦麻', '萨卡斯基垂眼皱眉，左手从下托住腕骨，右手拇指和食指捻出绳头', '短绳松落，水兵腕上一道浅红印，手指仍蜷着，拳心向下收回',
     '越过歪帽看向低下的帽檐。手与眉眼同框，动作从挡绳的爆发收成指尖的一小拨', '两下皮革摩擦，松绳落到钢板上',
     {'S':'两手都戴贴手黑皮手套。左掌托腕，右手拇指、食指只挑绳结。','M':'歪帽压低，卷白袖下伸出瘦削的右前臂，绳圈边缘露出浅红勒痕。'},'把翻掌和动手指留给第十一镜。'),
]

def apply(items,frames,lines,assets,frame,tc):
    assert items[10]['start']==126 and items[9]['out_frame']==302
    assert lines[0]['id']=='L01' and lines[0]['start']==14
    lines[0].update(start=11,stop=23,source_start=14,source_stop=30)
    for i,(a,picture,lens,label,cast,entry,action,exit_,camera,sound,links,reason) in enumerate(SHOTS):
        c=items[i]
        assert c['id']==f'D01-{i+1:02d}' and ''.join(links)==cast
        z=SHOTS[i+1][0] if i+1<len(SHOTS) else 126
        # Keep script provenance by original beat rather than searching on a retimed cut.
        c['source_range']=[c['start'],c['stop']]
        orig=frames[c['key']-1]
        if picture.startswith('F'):
            assert picture==orig['code']
            rel=orig['rel']
        else:
            assert picture==c['id'][-2:]
            rel=str((HERE/'art'/f"{c['id']}.png").relative_to(PROJECT))
        image=dict(rel=rel,code='V2·'+c['id'],lens=lens,caption=label,source=orig['code'])
        actors=[]
        for actor,role in links.items():
            name,code,features=PEOPLE[actor]
            actors.append(dict(**assets[code],actor=actor,name=name,features=features,
                               role=name+'造型，手型和服饰依此图',gesture=role))
        refs=[{k:person[k] for k in ('rel','code','caption','role')} for person in actors]
        if 'K' in cast:
            refs.append(dict(**assets['X03'],role='库赞的手型、肤色与紫袖。只取细节，手的姿态以本镜为准'))
        if i==4:
            c['opening_pose']=dict(rel=str((HERE/'art/D01-05a.png').relative_to(PROJECT)),
                                   code='D01-05A',caption='青雉循声看向船尾，右手悬在水面上方')
        if 'S' in cast:
            refs.append(dict(**assets['X10'],role='萨卡斯基的花领、肩章与面部轮廓'))
            if i>=6 and i!=7:
                # The isolated F01b2 insert breaks the rope on the wrong side of the glove.
                refs.append(dict(code='D01-08',rel=str((HERE/'art/D01-08.png').relative_to(PROJECT)),
                                 caption='红袖和左手黑皮手套',role='只取手型、袖口和皮革质感，不沿用绳子状态和火星'))
        if not cast:
            refs=c['art']
        c.update(title=label,start=a,stop=z,in_frame=frame(a),out_frame=frame(z),seconds=(z-a)/10,
                 cast=cast,join='cut',start_from=None,entry=entry,action=action,exit=exit_,
                 timecode=tc(a)+'–'+tc(z),camera=camera,sound=sound,art=refs,composition=image,
                 performers=actors,director_note=reason,light='画左金色轮廓光照到湿钢板和绳股，海面反冷蓝。')
        c['audio']=[dict(lines[0],continued=False,carries=False)] if i==1 else []
    assert items[4]['out_frame']-items[4]['in_frame']==72
    assert items[9]['out_frame']==items[10]['in_frame']==302
    return dict(path=str((HERE/'index.html').relative_to(PROJECT)),count=len(SHOTS),id='opening-v2',
                archive_key=sha256((HERE.parent/'versions/V06-01/plan.json').read_bytes()).hexdigest())

def publish_board(plan):
    """One compact data file for the offline still reader. Keep review state in Studio."""
    import json
    fields=('id','title','camera','composition','opening_pose','entry','action','exit',
            'director_note','performers','timecode','in_frame','out_frame','seconds')
    shots=[{k:c[k] for k in fields if k in c} for c in plan['clips'][:len(SHOTS)]]
    for shot,c in zip(shots,plan['clips']):
        shot['detail']=[x for x in c['art'] if x['code'] in ('X03','X10','D01-08')]
    file=HERE/'shots.js'
    tmp=file.with_suffix('.tmp')
    tmp.write_text('const shots='+json.dumps(shots,ensure_ascii=False,separators=(',',':'))+';\n')
    tmp.replace(file)
