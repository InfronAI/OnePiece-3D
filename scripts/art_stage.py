"""Create a local prompt and an edit decision template from original design sheets.

This stage never submits a job. The project can be rebuilt and inspected offline.
"""
import argparse
from pathlib import Path
import json
import shutil
from produce import BUILD,ROOT,schedule

SPACE=BUILD/'infron'
ART=ROOT/'film'/'art'
LOOK='''原创海上幻想动作短片。日本院线级二维手绘动作动画，流畅有力的深色墨线、精密的角色原画，动画电影般的动势和构图。大块干净的两阶赛璐璐阴影，精细手绘水粉场景，冷蓝色环境光。冰有高亮白色边缘和深青色暗部，火焰外轮廓深红内部橙黄，缠绕焦黑滚烟。高速动作极具张力，有力的预备、瞬间爆发、受力回弹。连续动态，发丝衣摆跟随运动。'''
REF={
    'cast':'保持角色设计与服饰颜色。冰卫为银白高马尾、面颊青纹、冰蓝宽袖蓝白披风，熔卫为黑色发髻、棕红短须、深绛红长衣披风及金色袖带。两位都是成年男子。',
    'strait':'海峡环境和画风，冷色巨浪、左岸冰川、右岸熔岩与深蓝雷雨云，白色飞沫。根据镜头改变景别和角度。',
    'spirits':'冰晶巨隼与熔岩狼的外形和色彩。鹰隼全身和羽毛由透蓝的寒冰构成，喙长而尖。狼头由火焰熔岩构成，尖耳，长吻，张开大口时可见两排漆黑尖牙和金橙色的喉火。'
}
def prepare(board,name,resolution,seed,additional=''):
    if not name.replace('-','').isalnum():raise ValueError(name)
    for folder in ('input','jobs'):(SPACE/folder).mkdir(exist_ok=True,parents=True)
    if (SPACE/'receipts'/(name+'.json')).exists(): raise ValueError('Take already submitted')
    cuts={e['scene']:e for e in schedule('strait')}
    duration=board['seconds']
    if not 4<=duration<=15:raise ValueError('invalid duration')
    refs,images=[],[]
    for i,art in enumerate(board['art'].split()):
        if art not in REF:raise ValueError(art)
        path=ART/(art+'.png')
        shutil.copyfile(path,SPACE/'input'/path.name)
        images.append(path.name)
        refs.append(f'@Image{i+1} '+REF[art])
    prior=0
    markers=[]
    frames=[]
    lines=[]
    items=board['cuts']
    for index,(slug,stop,note) in enumerate(items):
        first,last=cuts[slug]['first'],cuts[slug]['end']
        if index>0 and first!=markers[-1][2]:raise ValueError('discontinuous shots')
        a,b=round(prior*24),round(stop*24)
        if a>=b:raise ValueError('No frames')
        markers.append([slug,first,last,a,b])
        frames.extend(round(first+(last-first-1)*i/max(1,b-a-1)) for i in range(b-a))
        lines.append(f'第{1+index}镜 {prior:g}–{stop:g}秒。{note}')
        prior=stop
    assert prior==duration
    tags=f"共{len(items)}个镜头，按给定时间硬切，均占满横屏，严格依次完成。只画分镜中出现的人物和物体。"
    prompt='\n'.join(filter(bool,[LOOK,*refs,tags,board.get('notes',''),*lines,additional,
        "禁止出现角色设定图、拼图、字幕、文字、标志、水印、边框、黑场、三维游戏建模、写实人物、旁白、对白或音乐。"]))
    spec=dict(model="reference25",images=images,videos=[],inline=True,aspect_ratio='16:9',
              duration=duration,resolution=resolution,seed=seed,prompt=prompt,markers=markers,
              guide='art',frames=frames)
    path=SPACE/'jobs'/(name+'.json')
    path.write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
    print(name,resolution,str(duration)+' s',len(prompt),'characters',list(x[0] for x in markers))
    return path
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('boards',nargs='+')
    ap.add_argument('--suffix',default='a')
    ap.add_argument('--seed',type=int,default=93186)
    ap.add_argument('--res',choices=['720p','1080p'],default='1080p')
    ap.add_argument('--extra',default='')
    args=ap.parse_args()
    boards=json.loads((ROOT/'film'/'boards.json').read_text())
    alternates=ROOT/'film'/'alternates.json'
    if alternates.exists():boards.update(json.loads(alternates.read_text()))
    for tag in args.boards:
        prepare(boards[tag],'art'+tag+args.suffix,args.res,args.seed,args.extra)
