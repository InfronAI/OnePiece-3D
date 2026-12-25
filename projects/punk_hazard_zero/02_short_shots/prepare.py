"""Build this project's reviewable beat sheet. Offline, with no model access.
Run python3.11 projects/punk_hazard_zero/02_short_shots/prepare.py from the workspace.
Source cues are tenths of a second. The edit list uses rounded absolute 24 fps
boundaries, never accumulated rounded lengths. Existing reviews are versioned.
"""
from pathlib import Path
import hashlib
import json
import math
import re
from collections import Counter
from runpy import run_path

HERE=Path(__file__).resolve().parent
P=HERE.parent
BOARD='06_panels/storyboard_v05_03'
MODELS=('seedance','kling','horse','veo','wan','h3')
CAST={'K':'库赞','S':'萨卡斯基','M':'水兵'}
ART={'K':'X01 X02 X03 X04 X06 X07 X08 R2','S':'X10 X09 X11 X13 X14 X15 S2','M':'M01 M06'}
# Source art only controls appearance. It must never become a plot / frame anchor.
def figure(person, suggestions, title, t):
    if person == 'M':
        return 'M06' if 160<=t<245 else 'M01'
    priorities={
        'K':{'眼睛睁开':'X03','外拧入腋':'X08','拳过耳尖':'X07','翻刃':'X06','刀背撞颌':'R2',
             '横刀扛拳':'X06','双腿摆过':'X08','抽出刀身':'X06','拳迟了':'X07'},
        'S':{'上勾肋下':'X15','肩再沉一次':'X14','拳风擦额':'S2','前臂膨起':'X13',
             '旧招重来':'X14','拳在头顶':'S2','一掌短拳':'X14','落掌转胯':'X13'}}
    if title in priorities[person]:return priorities[person][title]
    pool=ART[person].split()
    if t>=490 and 'X11' in pool:pool.remove('X11')
    if t>=823 and 'X09' in pool:pool.remove('X09')
    if t>=730 and 'X03' in pool:pool.remove('X03')
    return next((c for c in suggestions if c in pool),pool[0])
LIGHT={
    1:'外港冷蓝晨光，左侧一道金色轮廓光，湿铁板映天光。',
    4:'港口钢板冷蓝，薄冰透青，岩浆只在碰触处反出橘红。',
    7:'月下冷逆光，火雨在肋侧反光。',
    8:'第九日日落，雪面冷光和黑砂余热隔开，石柱边缘镶金。',
    10:'紫灰薄暮，桥墩背光，拳缝一边冰白一边暗红。',
    11:'第十日晨光贴浅滩，左侧冰崖泛蓝，右侧黑砂暖红。',
    15:'正午白光，高亮海面留银边，湿布暗部保留颜色。'}
# Dialogue longer than a shot runs on ONE editorial track. Do not repeat it in each request.
WINDOW={7:(126,145),17:(380,435),22:(490,535),55:(1025,1036),77:(1445,1460),
        82:(1580,1635),141:(2610,2625),144:(2660,2680),150:(2825,2835),151:(2850,2865),
        152:(2877,2890),153:(2890,2925)}
def read(file):return json.loads(file.read_text('utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def tick(v):return round(float(v)*10)
def tc(t):return f'{t//600:02}:{t//10%60:02}.{t%10}'
def frame(t):return (t*24+5)//10

def appearance(char,t):
    if char=='M':
        return '黑发水兵，白帽蓝领，右腕有淡绳印' if t>=110 else '年轻黑发水兵，白帽歪戴，蓝领白衫，绳圈只在右腕'
    if char=='K':
        gear=('绿眼罩在额上，白披风搭肩' if t<475 else '卸下白披风，眼罩留额上' if t<490 else
              '白马甲，眼罩在额头' if t<705 else '绿眼罩正被掀飞' if t<730 else
              '无眼罩，白马甲' if t<1400 else '只余半截浅绿眼罩，位置随本镜动作' if t<1750 else
              '没有眼罩，衣料磨破，右肩烧损' if t>=1950 else '没有眼罩，白马甲破损')
        return '库赞（青雉），黑卷发，紫衬衣黄领带，'+gear
    gear=('白帽白披风' if t<475 else '卸下白披风，白帽还在' if t<490 else
          '戴白帽，无披风' if t<810 else '白帽脱落' if t<823 else '无帽无披风，衣料渐破')
    return '萨卡斯基（赤犬），方颌短发，暗红西装花领粉蔷薇，'+gear

def light(sid,t):
    if t==0:return '晨光沿缆桩金边穿过水珠，深处压成冷蓝黑。'
    if 1170<=t<1220:return '第四日，云层高反差日光，桥孔明暗交替。'
    if 1220<=t<1320:return '第八日，断墩背光，夕阳在冰面鞋印里拉长。'
    if 1890<=t<1920:return '两肩夹住的晚霞褪向冷月，海平线泛出破晓灰。'
    if 1920<=t<1950:return '冰下晨光斜穿掌印。'
    if 2790<=t<2815:return '军舰值班舱，暖黄吊灯扫过白帽和手腕。'
    return LIGHT[max(n for n in LIGHT if n<=int(sid[1:]))]

def base_material():
    state=read(P/'project_state.json')
    art=read(P/'01_charter/art_direction.json')
    script=read(P/'02_script/screenplay.json')
    sources=read(P/'asset_sources.json')
    assert script['revision']==6 and script['status']=='confirmed' and art['confirmed'] and art['revision']==9
    assert all(state['steps'][k]['status']=='approved'for k in ('project_charter','script_beats','key_storyboard'))
    assets={}
    for a in art['references']:
        rel=a['rel_proj']; code=re.search(r'PH_art\d+_([A-Z]\d+)_',rel)[1]
        assets[code]=dict(rel=rel,caption=sources[rel]['title'],code=code)
    index=read(P/BOARD/'prompts.json')['entries']
    tl=read(P/'02_script/script_timeline.json')['nodes']
    scenes={};frames=[];lines=[];time=0
    for sc,node in zip(script['document']['scenes'],tl,strict=True):
        sid=sc['id'];assert sid==node['id']
        scenes[sid]=dict(title=sc['title'],heading=sc['heading'],start=time,stop=time+sc['seconds']*10)
        zh=node['dialogue_zh'].splitlines()
        ja=node['dialogue_ja'].splitlines()
        seen=[]
        for hit in re.finditer(r'(?ms)^【\+([\d.]+)秒】(.+?)(?=^【\+[\d.]+秒】|\Z)',sc['body']):
            b=index[len(frames)]; n=b['board_order'];excerpt=hit[2].strip();rel=b['output']
            assert b['scene']==sid and excerpt==b['script_excerpt'] and tick(b['start_seconds'])==time+tick(hit[1])
            assert n==len(frames)+1 and sources[rel]['sha256']==sha(P/rel) and state['items'].get(rel,{}).get('status')not in ('discarded','rejected')
            assert rel.startswith(BOARD+'/') and b['art_revision']==art['revision']
            start,stop=tick(b['start_seconds']),tick(b['end_seconds'])
            frames.append(dict(code=b['code'],number=n,scene=sid,start=start,stop=stop,lens=b['shot_scale'],
                               caption=b['title'].removeprefix(b['code']+' '),rel=rel,text=excerpt,refs=b['refs']))
            for txt in excerpt.splitlines():
                if txt in zh:
                    a,z=WINDOW.get(n,(start,stop))
                    lines.append(dict(id=f'L{len(lines)+1:02d}',zh=txt,ja=ja[len(seen)],start=a,stop=z))
                    seen.append(txt)
        assert seen==zh and len(seen)==len(ja)
        time+=sc['seconds']*10
    assert len(index)==len(frames)==160 and len(lines)==36 and len(assets)==36 and time==3000
    legacy=[];stale=0
    for rel,s in sources.items():
        if s.get('asset_kind')!='剧情分镜候选' or rel.startswith(BOARD+'/'):continue
        if state['items'].get(rel,{}).get('status')in ('discarded','rejected')or not (P/rel).is_file():continue
        scene=scenes.get(s.get('scene')); text=s.get('script_excerpt')
        if scene and text and any(f['scene']==s['scene'] and text in f['text'] for f in frames) and (
            not s.get('scene_range') or s['scene_range']==next(x['timecode']for x in tl if x['id']==s['scene'])):
            legacy.append(dict(rel=rel,caption=s['title'],scene=s['scene'],text=text))
        else:stale+=1
    return script,art,scenes,frames,lines,assets,legacy,stale

def cuts(scenes,frames,lines,assets):
    cues=[]
    for row in (HERE/'direction.tsv').read_text().splitlines():
        if not row or row.startswith('#'):continue
        ts,title,move,camera,sound,cast=row.split('\t')
        ts=ts.strip()
        mode={'=':'continuation','+':'match'}.get(ts[0],'cut')
        a,body,z=move.split('>')
        cues.append(dict(start=tick(ts.lstrip('=+')),title=title,entry=a,action=body,exit=z,camera=camera,
                         sound=sound,cast=cast.strip('-'),join=mode))
    counts=Counter()
    for i,item in enumerate(cues):
        a=item['start'];z=cues[i+1]['start']if i+1<len(cues)else 3000
        assert 10<=z-a<=30,(i,a,z)
        refs=[x for x in frames if x['start']<z and a<x['stop']]
        main=max(refs,key=lambda x:min(z,x['stop'])-max(a,x['start']))
        sid=main['scene']; assert all(x['scene']==sid for x in refs)
        counts[sid]+=1;id_=f'{sid}-{counts[sid]:02d}'
        cue=[dict(x,continued=x['start']<a,carries=x['stop']>z) for x in lines if x['start']<z and a<x['stop']]
        assert len(cue)<=1
        suggestions=list(dict.fromkeys(c for f in [main,*refs]for c in f['refs']if c in assets))
        look=[]
        for person in item['cast']:
            k=figure(person,suggestions,item['title'],a)
            look.append(dict(**assets[k],role='仅参考'+CAST[person]+'造型，服装状态依剧情'))
        location=next((c for c in suggestions if c in ('T2','W2')or c.startswith('X')and 17<=int(c[1:])<=24),None)
        if location and a not in (2790,2802):
            look.append(dict(**assets[location],role='仅参考空间与光色，不加入人物或动作'))
        accent=next((c for c in suggestions if c in ('V2','X30','X31','X32','X33','X34','X35','X36','U2')),None)
        if accent and len(item['cast'])>=2:
            look.append(dict(**assets[accent],role='仅参考笔触与特效层次，不沿用动作、服装与机位'))
        # Use the earlier board for the wind-up. The primary image can instead show the impact.
        lead=refs[0] if len(refs)>1 and item['join']=='cut' and refs[0]['stop']-a>=4 else main
        item.update(id=id_,index=i+1,lead=lead['number'],scene=sid,stop=z,seconds=(z-a)/10,timecode=tc(a)+'–'+tc(z),
                    in_frame=frame(a),out_frame=frame(z),key=main['number'],boards=[x['number']for x in refs],
                    audio=cue,art=look,light=light(sid,a),head='内景 · 军舰值班舱 · 日' if a in (2790,2802) else scenes[sid]['heading'])
    for i,item in enumerate(cues):
        prev=cues[i-1] if i else None
        nxt=cues[i+1] if i+1<len(cues) else None
        item.update(prev=prev['id'] if prev else None,next=nxt['id']if nxt else None)
        if item['join']!='cut':
            assert prev and prev['exit']==item['entry'],item['id']
        item['start_from']=prev['id'] if item['join']=='continuation' else None
        item['end_board']=nxt['key']if nxt and nxt['join']=='match' else None
        if item['end_board']:assert item['end_board']!=item['key']
    assert frame(cues[-1]['stop'])==7200 and len(counts)==16 and cues[0]['start']==0
    assert len({n for c in cues for n in c['boards']})==160
    assert sum(c['out_frame']-c['in_frame']for c in cues)==7200
    return cues

def profile(c,k,models,frames):
    # Use the six already tested adapters, including Veo's singular image_url.
    seconds=c['seconds'];duration={'kling':3,'horse':3,'wan':max(2,math.ceil(seconds))}.get(k,4)
    native=k in ('wan','h3','kling')
    byref=k in ('horse','seedance')
    source=c.get('opening_pose') or c.get('composition') or frames[c['lead']-1]
    anchor=dict(code=source['code'],rel=source['rel'],caption=source['caption'],role='剧情与构图' if byref else '起幅分镜')
    if c.get('opening_pose'):
        anchor['role']='起幅，手指尚未碰水'
    elif c.get('composition') and byref:
        anchor['role']='本镜动作构图，人物和道具依此图'
    inputs=[]
    if c['start_from']:
        inputs.append(dict(code='OUT',rel=None,caption=c['start_from']+' 取用末帧',role='待上镜选片后提取，保持同一机位',from_clip=c['start_from']))
    if byref or not inputs:inputs.append(anchor)
    if byref:
        for n in c['boards']:
            if n>c['lead']:
                x=frames[n-1]
                inputs.append(dict(code=x['code'],rel=x['rel'],caption=x['caption'],role='本拍稍后的动作参考，保持机位'))
    if c.get('opening_pose') and k!='veo':
        x=c['composition']
        inputs.append(dict(code=x['code'],rel=x['rel'],caption=x['caption'],
                           role='触水姿态，保持至落点' if byref else '尾帧，脸与入水两指同框'))
    if c['end_board'] and k!='veo':
        f=frames[c['end_board']-1]
        inputs.append(dict(code=f['code'],rel=f['rel'],caption=f['caption'],role='衔接尾帧' if native else '收势构图参照'))
    if byref:
        inputs=(c['art']+inputs if k=='horse' else inputs+c['art'])
    inputs=[dict(x,slot='{{image_'+str(i)+'}}',tag='@图片'+str(i) if k=='seedance'else
                 ('character'+str(i) if '造型'in x['role']else '参考图'+str(i))if k=='horse'else '首帧'if i==1 else '尾帧')
            for i,x in enumerate(inputs,1)]
    assert len(inputs)<=9 and all(x['rel']or x.get('from_clip')for x in inputs)
    slots=[x['slot']for x in inputs]
    payload={'model':models[k]['model'],'resolution':'720p','duration':duration}
    roles='。'.join(appearance(ch,c['start'])for ch in c['cast']) or '只拍环境与物件，人物不入镜'
    lead=c['entry'];act=c['action'];finish=c['exit']
    place=c['head']
    setting=place+'。'+c['light']+'手绘赛璐璐，硬边色块，墨线有轻重。'
    cast=roles+'。只展示指定景别内的局部，不补全画外人物。'
    if c.get('performers'):
        cast=''.join(p['name']+'。'+p['features']+p['gesture'] for p in c['performers'])
        if c['id']=='D01-04':
            cast='水兵主观视角，只见自己的卷白袖和偏暖的裸手，右腕两圈绳。'+c['performers'][0]['gesture']
        cast+='手腕接同一人的前臂和袖口，手指各自分明，左右手、肤色、衣料和手套保持一致。'
    talk=c['audio'][0]if c['audio']else None
    if talk and (talk['continued']or talk['carries']or len(talk['ja'].split('「')[-1])>seconds*9 or k=='h3'):
        sound=c['sound']+'。对白由剪辑铺设连续声轨，人物按本拍表演，不合成台词。'
    elif talk:
        sound=c['sound']+'。日语只说一次，角色名不念。'+talk['ja']
    else:sound=c['sound']+'。无对白。'
    if 2300<=c['start']<2436:sound='全静音，包括环境声和对白。'
    dur=f'{seconds:g}'
    rule='无字幕、配乐、叠字或额外转场。严禁重复动作和进入下一剧情。'
    if duration>seconds:
        rule+=f'{dur}秒后只保留末态的呼吸或环境微动，直至{duration}秒结束。'
    cam=c['camera']
    if c['join']!='cut':cam='延续上镜轴线、光源和机位。'+cam
    bind='。'.join(x['tag']+' '+x['caption']+'（'+x['role']+'）' for x in inputs)
    if k=='seedance':
        payload.update(duration=str(duration),image_urls=slots,aspect_ratio='16:9',generate_audio=True,n=1,seed=620000+c['index'])
        prompt=f'{setting}\n{bind}\n{cast}\n{cam}。一镜到底。0秒，{lead}。随即，{act}。到{dur}秒，{finish}。\n声音　{sound}{rule}'
    elif k=='horse':
        payload.update(image_urls=slots,aspect_ratio='16:9',n=1,seed=720000+c['index'])
        prompt=f'{bind}。\n{setting}{cast}\n保持受力方向，{cam}。只用{dur}秒完成这个动作。{lead}，{act}，落在「{finish}」。\n{sound}{rule}'
    elif k=='veo':
        payload.update(image_url=slots[0],duration=str(duration)+'s',aspect_ratio='16:9',generate_audio=True)
        prompt=f'Single continuous take. Maintain the supplied cel drawing, anatomy and screen direction.\n{setting}{cast}\nCamera — {cam}。Start — {lead}。Motion — {act}。At {dur}s — {finish}。\nSound — {sound}{rule}'
    else:
        payload['start_image_url']=slots[0]
        boundary='接到指定尾帧，最后保持构图。' if len(slots)==2 else '按首帧空间关系延展。'
        if len(slots)==2:payload['end_image_url']=slots[-1]
        if k=='kling':
            payload.update(dynamic_range='sdr')
            prompt=f'{boundary}首帧　{lead}。\n主体运动　{act}。在{dur}秒收势于{finish}。\n摄影　{cam}，单镜不切。{setting}{cast}\n{sound}{rule}'
        elif k=='wan':
            payload.update(resolution='720P',aspect_ratio='16:9',seed=920000+c['index'],generate_audio=True)
            prompt=f'{setting}{cast}起幅为{lead}。{boundary}\n镜头运动　{cam}。主体运动　{act}。{dur}秒时画面稳定在{finish}。\n音效与对白　{sound}{rule}'
        else:
            payload.update(resolution='768P')
            prompt=f'{setting}{cast}\n{cam}。{boundary}按顺序完成一拍，0秒 {lead} → {act} → {dur}秒 {finish}。\n声音设计　{sound}{rule}'
    payload['prompt']=prompt
    return dict(inputs=inputs,payload=payload,request_seconds=duration,trim_tail=round(duration-seconds,1))

def compile_plan():
    script,art,sc,frames,lines,assets,legacy,stale=base_material()
    items=cuts(sc,frames,lines,assets)
    opening=run_path(str(HERE/'continuity_v02/acting.py'))['apply'](items,frames,lines,assets,frame,tc)
    # Only route metadata is inherited. Dialogue, action and timing come from the manuscript and cue sheet.
    catalog=read(P/'screen_tests/prompts.json')['models']
    models={k:catalog[k]for k in MODELS}
    models['veo']['description']='本项目上轮已用单图 image_url 出片，本版沿用该字段。'
    models['kling']['description']='用首帧引导，有衔接分镜时另传尾帧。画幅随首帧。'
    for c in items:
        c['profiles']={k:profile(c,k,models,frames) for k in MODELS}
        c['default']='kling' if c['end_board']or c['start_from'] else 'seedance'
    paths={x['rel']for x in [*frames,*assets.values()]}
    paths.update(c[field]['rel'] for c in items for field in ('composition','opening_pose') if field in c)
    files={r:sha(P/r)for r in sorted(paths)}
    state=read(P/'project_state.json')
    return dict(format='short-shots-1',version='V06-02',opening=opening,fps=24,seconds=300,models=models,
                script_revision=script['revision'],production_key=script['published_key'],art_revision=art['revision'],
                art_sha=sha(P/'01_charter/art_direction.json'),timeline_sha=sha(P/'02_script/script_timeline.json'),
                bindings=state['steps']['key_storyboard'].get('binding_revision',0),files=files,scenes=sc,
                storyboard=BOARD,frames=frames,legacy=legacy,stale_count=stale,lines=lines,clips=items)
if __name__=='__main__':
    result=compile_plan()
    file=HERE/'plan.json';tmp=file.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
    run_path(str(HERE/'continuity_v02/acting.py'))['publish_board'](result)
    tmp.replace(file)
    print(len(result['clips']),len(result['models'])*len(result['clips']),file.stat().st_size,sha(file)[:10])
