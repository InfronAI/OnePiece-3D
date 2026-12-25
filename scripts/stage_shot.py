"""Render only original 3D scenes for a video edit. This command makes no requests."""
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess as sp
from guides import groups
from produce import ROOT, BUILD, CONFIG, check, schedule

STAGE=BUILD/'infron'
LEAD="""请把@Video1的原创低多边形三维预演完整重绘成二维手绘动画。以它作为动态分镜，逐镜匹配原视频的空间构图、剪辑点、镜头速度和动作接触的准确时刻，不增删镜头。大幅提升人物细节与背景质感，把所有三维平面和尖锐多边形换成传统作画。画面具有日本院线手绘动作动画的精致度，手绘墨线有清晰粗细变化，阴影分为两至三档大色块，背景是细腻的厚涂海景，远处积雨云有空气透视。冷暗风暴光下，冰层透蓝，有不规则白色裂隙、半透明层次和细小反光。火焰具有黑红结壳、深红外焰和金橙内焰，流动翻滚，热气扭曲周围空气。浪花成片起伏，飞沫有重力。速度线只在快速运动时出现。"""
CAST="""只画视频中出现的人物，保持成年人的身材和稳定五官。冰卫有银白长马尾、青绿眼睛、脸颊两道蓝纹，穿灰蓝色宽袖、深蓝裤靴和冰蓝披风。熔卫肤色古铜，深棕发髻、棕红短须，身穿暗红色披风、绛色长衣和金色袖边。衣摆有惯性，表情专注。保持参考中出现的各人物身份、服装配色、人数和左右位置，不能增加新人物。"""
END="""不要三维建模感、塑料质地、镜头光斑、字卡、字幕、符号、界面、商标、水印和分屏。无音乐、无旁白、无对白。横屏全幅。"""

def segment(slug):
    lookup=dict(groups())
    if slug in lookup:return lookup[slug]
    shots=[x for x in schedule('strait') if x['scene']==slug and slug!='black']
    if not shots:raise ValueError(f"Unknown reel or shot {slug}")
    return shots

def prompt(cuts,seconds,extra,has_cast):
    a,b=cuts[0]['first'],cuts[-1]['end']
    beats=[f"{(s['first']-a)*seconds/(b-a):.2f}–{(s['end']-a)*seconds/(b-a):.2f}秒，{s['action']}。" for s in cuts]
    return '\n'.join(filter(bool,[LEAD,CAST if has_cast else '整段没有人物。',*beats,extra,END]))

def make(slug,name,res,seed,extra='',actors=True,clay=False,width=960,duration=None,model='reference25',art=()):
    if not name.replace('-','').replace('_','').isalnum():raise ValueError(name)
    cuts=segment(slug)
    fps=CONFIG['strait'][0]
    a,b=cuts[0]['first'],cuts[-1]['end']
    seconds=duration or max(4,round((b-a)/fps))
    if not (4<=seconds<=15):raise ValueError('Video must fit a 4–15 second input')
    path=STAGE/'input'/(name+'.mp4')
    job=STAGE/'jobs'/(name+'.json')
    if (STAGE/'receipts'/(name+'.json')).exists():raise ValueError('Use a fresh name for a new take.')
    for directory in (path.parent,job.parent):directory.mkdir(parents=True,exist_ok=True)
    # Map each cut separately so sub-second inserts always have their own frames.
    count=seconds*24
    frames=[]
    markers=[]
    for cut in cuts:
        first=round(count*(cut['first']-a)/(b-a))
        end=round(count*(cut['end']-a)/(b-a))
        markers.append([cut['scene'],cut['first'],cut['end'],first,end])
        last=cut['end']-1
        frames.extend(round(cut['first']+(last-cut['first'])*i/max(1,end-first-1)) for i in range(end-first))
    assert len(frames)==count and min(frames)==a and max(frames)==b-1
    height=round(width*9/32)*2
    command=[str(BUILD/'film'),'film/strait.csv',str(fps),str(width),str(height),str(a),str(b),
             '1',str(int(clay)),','.join(map(str,frames))]
    with sp.Popen(command,stdout=sp.PIPE) as proc:
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{width}x{height}',
                '-r','24','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                '-c:v','libx264','-threads','4','-crf','18','-preset','veryfast','-colorspace','bt709',
                '-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',str(path)],stdin=proc.stdout,check=True)
        if proc.wait():raise RuntimeError("Staging failed")
    check(path,width,height,24,count,False)
    styles={'cast':'两位原创角色的服装、五官和笔触','strait':'海峡环境、光色和冰川的绘制风格',
            'spirits':'晶隼和熔岩狼的外形与色彩'}
    refs=[]
    for item in art:
        if item not in styles:raise ValueError('Unsupported art direction')
        src=ROOT/'film'/'art'/(item+'.png')
        shutil.copyfile(src,path.parent/src.name)
        refs.append(src.name)
    instruction=''.join(f'@Image{i+1}仅供参考{styles[key]}。' for i,key in enumerate(art))
    if instruction:instruction+='不出现设定图本身。'
    spec=dict(model=model,videos=[path.name],inline=True,aspect_ratio='adaptive',duration=seconds,resolution=res,
              seed=seed,prompt=prompt(cuts,seconds,instruction+extra,actors),markers=markers,
              images=refs,frames=frames,guide='clay' if clay else 'color')
    job.write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
    return job
if __name__=="__main__":
    os.chdir(ROOT)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('slug');p.add_argument('take')
    p.add_argument('--resolution',choices=('480p','720p','1080p'),default='720p')
    p.add_argument('--seed',type=int,default=838413);p.add_argument('--additional',default='')
    p.add_argument('--no-cast',action='store_true');p.add_argument('--clay',action='store_true')
    p.add_argument('--width',type=int,choices=[960,1280],default=960)
    p.add_argument('--seconds',type=int);p.add_argument('--model',default='reference25')
    p.add_argument('--art',nargs='+',choices=('cast','strait','spirits'),default=[])
    o=p.parse_args()
    sp.run(['make','build/film'],check=True)
    print(make(o.slug,o.take,o.resolution,o.seed,o.additional,not o.no_cast,o.clay,o.width,o.seconds,o.model,o.art))
