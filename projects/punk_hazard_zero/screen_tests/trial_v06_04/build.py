"""Offline prompt compiler for Ten Days V06. Reads local files only, never submits.
Run: python3.11 build.py PROJECT_DIR OUTPUT_JSON (a new file)."""
from pathlib import Path
import sys, re, math, json, hashlib
from collections import Counter

HERE = Path(__file__).resolve().parent
API = "https://media.onerouter.pro/v1/videos/generations"
PIX = "fal-ai/pixverse/v6/image-to-video"
BOARD = "06_panels/storyboard_v05_03"
STYLE = "《海贼王》庞克哈萨德篇，手绘赛璐璐电影质感，硬边分层暗面，粗细墨线随动作变化。"
NEG = "画面文字、字幕、对白气泡、画中画、人物互换、凭空多出手指、服装跳变、面部漂移、塑料三维皮肤、随机爆炸、无故摇镜"
MODELS = {
    'seedance':('Seedance 2.0','bytedance/seedance-2.0/reference-to-video','多图参考','按 @图片 顺序指定剧情、造型和环境，帧序只由剧情决定。'),
    'kling':('可灵 4.0','kling/kling-4.0/image-to-video','关键帧驱动','首帧起步，有多帧时按顺序放入中间帧及尾帧。画幅随首帧。'),
    'horse':('HappyHorse 1.1','happyhorse/happyhorse1.1/reference-to-video','多图角色参考','角色外形优先，后接动作及场景参考。按说话顺序分配表演。'),
    'veo':('Veo 3.1','google/veo3.1/image-to-video','首帧驱动','按 Infron 请求示例使用 image_url。该页字段表另写作 image_urls，执行前需核实。'),
    'wan':('万相 3.0','wan/wan3.0/image-to-video','首尾帧衔接','相邻分镜作首尾约束，单格时只给首帧。'),
    'hailuo':('海螺 2.3','fal-ai/minimax/hailuo-2.3/standard/image-to-video','首帧与运动','Standard 768p。保留原文调度，关闭自动优化，声音另配。'),
    'h3':('MiniMax H3','minimax/minimax-h3/image-to-video','首尾帧表演','动作以落点为准。单格只约束起幅，音轨另配。'),
    'pixverse':('PixVerse V6',PIX,'首帧驱动','fal 接口，关闭自动改写。提示词和负面词各限 2048 个 UTF-8 字节。')
}
def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def clock(t):
    tenths = round(t*10)
    return f'{tenths//600:02d}:{tenths//10%60:02d}' + (f'.{tenths%10}' if tenths%10 else '')

def speaker(tag):
    if tag.startswith('水兵'):return '水兵'
    return tag

def role(key):
    if key in {'R2','X01','X02','X03','X04','X06','X07','X08'}:return '库赞'
    if key in {'S2','X09','X10','X11','X13','X14','X15'}:return '萨卡斯基'
    if key.startswith('M'):return '水兵'
    return '美术'

def lighting(i):
    if i<=3:return '蓝灰冷晨，海面斜光从画左擦亮白帽和金穗，脸背光侧保留清晰轮廓。'
    if i<=6:return '港口冷色天光沿湿钢板反射，冰沿透青，熔岩只在接触处反照橙红，手脚剪影清楚。'
    if i==7:return '从冷月到白昼再到斜阳，按当前时刻作画，利用梁柱遮挡转时。'
    if i<10:return '第九日日落，石柱分隔积雪蓝光和砂地余热，脸部只留一道暖边。'
    if i==10:return '桥墩背光，紫灰薄暮穿过热雾，迎面冰白对暗红，暖光渐退到冷曙色。'
    if i<=14:return '第十日浅滩低角晨光，画左冰崖冷蓝，画右黑砂暖红，浅水只反射当前的光。'
    return '高亮白昼，海面银色反光，红蓝余色逐渐褪去。'

def look(person,n):
    if person=='库赞':
        gear='白披风、浅绿眼罩在额头' if n<=20 else '卸下披风，眼罩仍在额头' if n<=24 else '白马甲，绿眼罩在额头' if n<34 else '眼罩正被掀飞' if n<=36 else '白马甲，不戴眼罩' if n<73 else '半截眼罩按本段动作取放' if n<=88 else '右肩破损，额头裸露'
        return '库赞（青雉），瘦高黑卷发，紫衬衣黄领带，'+gear
    if person=='萨卡斯基':
        gear='白帽白披风' if n<=20 else '解下披风，白帽仍在' if n<=24 else '戴白帽，未穿披风' if n<45 else '无帽，红衣渐破'
        return '萨卡斯基（赤犬），方颌短发，暗红西装花领粉蔷薇，'+gear
    if person=='水兵':return '年轻黑发水兵，白帽蓝领，右腕绳痕' if n>3 else '黑发新兵，白帽微歪，蓝领白衫，绳圈勒右腕'
    return ''

def registry():
    profiles={}
    for key,(name,model,mode,description) in MODELS.items():
        fal=model.startswith('fal-ai/')
        profiles[key]=dict(label=name,model=model,mode=mode,description=description,
            platform='fal.ai' if fal else 'Infron', endpoint='https://queue.fal.run/'+model if fal else API,
            docs='https://fal.ai/models/'+model+'/api' if fal else 'https://api.infron.ai/models/'+model+'/api-reference')
    return profiles

def performance(ja):
    def line(s):
        who=s.split('「')[0]
        return s+('（画外电话声）' if '电话' in who else '')
    return '只说以下日语，按顺序，角色名不念。'+' '.join(map(line,ja)) if ja else '全段无人说话，保留动作和环境声。'

def technique(cues):
    steps=[]
    for cue in cues:
        action=''.join(s for s in cue['text'].splitlines() if not re.fullmatch(r'[^「」]{1,24}「.+」',s) and not s.startswith('字幕'))
        steps.append(f"{cue['offset']:g}秒　{action}")
    return '\n'.join(steps)

def pack(key,part,idx):
    cfg=MODELS[key]
    boards,arts=part['boards'],part['art']
    active=part['seconds'];duration=max(4,math.ceil(active))
    if key=='veo':duration=next(t for t in (4,6,8) if t>=active)
    if key=='hailuo':duration=6 if active<=6 else 10
    pad=round(duration-active,1)
    people=[a for a in arts if a['who']!='美术']
    places=[a for a in arts if a['who']=='美术']
    script=technique(part['beats'])
    voices=performance(part['ja'])
    loc=part['heading']+'。'+part['light']
    first=boards[0]['number']
    actors='。'.join(look(a['who'],first) for a in people)
    if actors:actors+='。未入镜者不补画，衣物变化以本段动作和分镜为准。'
    if key=='horse': ordered=people+boards+places
    elif key=='seedance':ordered=boards+arts
    elif key=='kling':ordered=boards
    elif key in ('wan','h3'):ordered=boards[:1]+(boards[-1:]if len(boards)>1 else [])
    else:ordered=boards[:1]
    assert len(ordered)<=9
    inputs=[]
    for i,src in enumerate(ordered,1):
        if key=='seedance':tag=f'@图片{i}'
        elif key=='horse':tag=f'character{i}' if i<=len(people)else f'参考图{i}'
        elif i==1:tag='首帧'
        elif i==len(ordered):tag='尾帧'
        else:tag=f'中间帧 {i-1}'
        inputs.append(dict(src,slot=f'{{{{image_{i}}}}}',tag=tag))
    slots=[x['slot'] for x in inputs]
    request=dict(model=cfg[1],duration=duration,resolution='720p')
    end=f'有效动作在{active:g}秒结束。' + (f'末尾再留{pad:g}秒环境余量，只延续水、风或衣角，不加下一动作。' if pad else '')
    finish='无字幕、无画面文字，无配乐。'+end
    director=part['camera'];sound=part['sound']
    if key=='seedance':
        bindings='\n'.join(x['tag']+' '+x['caption']+'，'+x['role'] for x in inputs)
        request.update(image_urls=slots,duration=str(duration),aspect_ratio='16:9',generate_audio=True,n=1,seed=610000+idx)
        prompt=f'{STYLE}{loc}\n{bindings}\n{actors}\n运镜与衔接　{director}\n按本段相对秒数依次表演\n{script}\n{voices}\n声音　{sound}{finish}'
    elif key=='kling':
        request.update(start_image_url=slots[0],dynamic_range='sdr')
        if len(slots)>1:request['end_image_url']=slots[-1]
        if len(slots)>2:request['image_urls']=slots[1:-1]
        framing='以首帧构图为准。' if len(inputs)==1 else '依次经过给定关键帧，镜位变化用干净切镜，人物不融化变形。'
        path='\n'.join(f"{x['tag']} · {beat['offset']:g}秒　{x['caption']}。{s.split('　',1)[-1]}"for x,beat,s in zip(inputs,part['beats'],script.splitlines()))
        prompt=f'{framing}{STYLE}{part["light"]}\n{director}\n{path}\n{voices}{sound}{finish}'
    elif key=='horse':
        request.update(image_urls=slots,aspect_ratio='16:9',seed=710000+idx,n=1)
        keys='。'.join(f"{i['tag']} 为{look(i['who'],first)}" for i in inputs[:len(people)])
        refs='、'.join(x['tag']+' '+x['caption'] for x in inputs[len(people):])
        prompt=f'{loc}{STYLE}\n{keys}\n动作及空间参照　{refs}。只让镜头中可见的说话人动嘴，听者用呼吸、眼神和握力回应。参考造型不新增出场人物。\n{voices}\n{script}\n摄影　{director}\n声音　{sound}{finish}'
    elif key=='veo':
        request.update(image_url=slots[0],duration=str(duration)+'s',aspect_ratio='16:9',generate_audio=True)
        lines=[]
        for line in part['ja']:
            name,words=line[:-1].split('「',1)
            label={'库赞':'Kuzan','萨卡斯基':'Sakazuki','水兵':'the young sailor'}[speaker(name)]
            lines.append(label+(' over the receiver' if '电话' in name else '')+' says in Japanese, '+words)
        dialogue=' '.join(lines) if lines else 'No dialogue.'
        tail=f' Keep only ambient motion for the final {pad:g}s after the {active:g}s action.' if pad else ''
        prompt=f'Keep the source drawing and its hand-inked cel shading. {part["motion"]} {dialogue} Sound cues only, no score or written text. {sound}{tail}'
    elif key=='wan':
        request.update(start_image_url=slots[0],resolution='720P',aspect_ratio='16:9',generate_audio=True,seed=910000+idx)
        if len(slots)>1:request['end_image_url']=slots[1]
        boundary='在同一构图内延展动作。' if len(slots)==1 else '最后稳在尾帧「'+boards[-1]['caption']+'」，动作按顺序演完，避免叠化。'
        prompt=f'由「{boards[0]["caption"]}」起幅。{boundary} {STYLE}{loc}\n运动路径　{director}\n{script}\n{voices}{sound}{finish}'
    elif key=='h3':
        request.update(start_image_url=slots[0],resolution='768P')
        if len(slots)>1:request['end_image_url']=slots[1]
        beats=' → '.join(f"{b['offset']:g}s {x['caption']}" for b,x in zip(part['beats'],boards))
        prompt=f'{loc}{actors}表演依据　{beats}。{director}\n{part["motion"]}\n{script}\n保持手绘赛璐璐外轮廓，台词口型克制，无字幕。{end}'
    elif key=='hailuo':
        request=dict(image_url=slots[0],duration=str(duration),prompt_optimizer=False)
        camera=part['beats'][0]['lens']
        prompt=f'从{camera}开镜。{director}\n{script}\n{part["light"]}保持首帧墨线和着色，遵循惯性，焦点跟随落点，禁止额外角色及字幕。{end}'
        assert len(prompt)<=2000
    else:
        request.pop('model')
        request.update(image_url=slots[0],style='anime',negative_prompt=NEG,generate_audio_switch=True,
            generate_multi_clip_switch=part['multi_cut'],thinking_type='disabled',seed=810000+idx)
        action=' → '.join(f"{t['offset']:g}s {x['caption']}" for x,t in zip(boards,part['beats']))
        prompt=f'{STYLE}{loc}{actors}\n{director}\n{action}。\n{part["motion"]}\n{voices}{sound}{finish}'
        assert max(len(s.encode())for s in (prompt,NEG))<=2048
    request['prompt']=prompt
    return dict(inputs=inputs,payload=request,trim_tail=pad,request_seconds=duration,
                sound_mode='后期另配' if key in ('h3','hailuo')else '原生音频' if key in ('horse','kling') else '开启')

def compile_book(project):
    script=load(project/'02_script/screenplay.json')
    art=load(project/'01_charter/art_direction.json')
    board=load(project/BOARD/'prompts.json')
    sources=load(project/'asset_sources.json')
    timeline=load(project/'02_script/script_timeline.json')['nodes']
    state=load(project/'project_state.json')
    assert script['status']=='confirmed' and script['revision']==6
    assert all(state['steps'][x]['status']=='approved' for x in ('script_beats','key_storyboard','project_charter'))
    assert art['confirmed'] and art['revision']==9 and len(art['references'])==36
    items={}
    for it in art['references']:
        path=it['rel_proj'];key=re.search(r'PH_art\d+_([A-Z]\d+)_',path)[1]
        who=role(key)
        items[key]=dict(rel=path,who=who,caption=sources[path]['title'],role='仅参考'+who+'造型' if who!='美术' else '只参考空间、光色及笔触')
    frames=board['entries']
    assert len(frames)==160 and board['art_revision']==art['revision']
    assert len(timeline)==len(script['document']['scenes'])==16
    scenes={};bi=0;dialogue_count=0;time=0
    for s,n in zip(script['document']['scenes'],timeline):
        sid=s['id'];assert sid==n['id']
        scene=dict(title=s['title'],heading=s['heading'],tempo=s['tempo'],timecode=n['timecode'],
            original_body=s['body'],seconds=s['seconds'],parts=[],dialogue=n['dialogue_zh'],dialogue_ja=n['dialogue_ja'])
        ja=n['dialogue_ja'].splitlines()
        zh=n['dialogue_zh'].splitlines()
        assert len(ja)==len(zh)
        lines=dict(zip(zh,ja));spoken=[]
        for m in re.finditer(r'(?ms)^【\+([\d.]+)秒】(.+?)(?=^【\+[\d.]+秒】|\Z)',s['body']):
            text=m[2].strip();frame=frames[bi]
            assert sid==frame['scene'] and text==frame['script_excerpt'] and frame['start_seconds']==time+float(m[1])
            assert frame['board_order']==bi+1 and frame['output'].startswith(BOARD+'/')
            assert sources[frame['output']]['sha256']==hashlib.sha256((project/frame['output']).read_bytes()).hexdigest()
            assert state['items'].get(frame['output'],{}).get('status')not in {'discarded','rejected'}
            frame['source_text']=text
            frame['zh']=[x for x in text.splitlines() if re.fullmatch(r'[^「」]{1,24}「.+」',x)]
            spoken+=frame['zh']
            frame['ja']=[lines[x]for x in frame['zh']]
            bi+=1
        assert spoken==zh
        dialogue_count+=len(spoken);time+=s['seconds'];scenes[sid]=scene
    assert bi==160 and dialogue_count==36 and time==300
    prev=0;durations=Counter()
    for ix,line in enumerate((HERE/'direction.txt').read_text().strip().splitlines()[1:],1):
        end,title,refs,director,sound,motion=line.split('|')
        end=int(end);group=frames[prev:end];first=group[0];last=group[-1];prev=end
        sid=first['scene'];assert last['scene']==sid
        start=first['start_seconds'];stop=last['end_seconds']
        assert start==(frames[first['board_order']-2]['end_seconds']if first['board_order']>1 else 0)
        scene=scenes[sid]
        part=dict(id=f"{sid}-{len(scene['parts'])+1:02d}",title=title,heading=scene['heading'],
            seconds=round(stop-start,1),timecode=clock(start)+'–'+clock(stop),start=start,end=stop,
            camera=director,sound=sound,motion=motion,light=lighting(int(sid[1:])),art=[items[k]for k in refs.split()],
            multi_cut=end in {3,6,11,20,24,27,36,46,53,56,60,67,70,77,79,86,97,100,124,132,137,150,160})
        part['boards']=[dict(number=f['board_order'],caption=f['title'],code=f['code'],rel=f['output'],role=f"剧情第{f['board_order']}格，段内{round(f['start_seconds']-start,1):g}秒")for f in group]
        part['beats']=[dict(offset=round(f['start_seconds']-start,1),text=f['source_text'],lens=f['shot_scale'])for f in group]
        for lang in ['zh','ja']:part[lang]=[t for f in group for t in f[lang]]
        part['post']=[l for f in group for l in f['source_text'].splitlines()if l.startswith('字幕')]
        part['profiles']={k:pack(k,part,ix) for k in MODELS}
        for key,vector in part['profiles'].items():
            durations[key]+=vector['request_seconds']
        scene['parts'].append(part)
    assert prev==160 and ix==54
    for scene in scenes.values():
        assert abs(sum(c['seconds']for c in scene['parts'])-scene['seconds'])<1e-6
    return dict(format='trial-plan-1',batch='trial_v06_04',edition=4,revision=script['revision'],
        art_revision=art['revision'],storyboard=BOARD,production_key=script['published_key'],
        title=script['document']['title'],state='draft',submitted=False,seconds=time,segments=ix,
        model_seconds=dict(durations),models=registry(),scenes=scenes)

if __name__=='__main__':
    assert len(sys.argv)==3 and __debug__, 'Provide the project directory and a new output file.'
    book=compile_book(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x',encoding='utf8') as f:json.dump(book,f,ensure_ascii=False,indent=1)
    print(book['segments'],book['model_seconds'])
