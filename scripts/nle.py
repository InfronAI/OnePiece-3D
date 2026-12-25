"""Portable OpenTimelineIO cuts. Write with the standard library, check with OTIO."""
from pathlib import Path
import argparse
import json

from produce import OUT, CONFIG, schedule

MARKS={
    'strait':[(557,568,'格挡与反色'),(622,623,'踢击'),(2080,2092,'冰焰相撞'),
              (2485,2501,'双拳冲击'),(3741,3754,'晶隼反击'),(4314,4551,'黑场')],
    'clash':[(144,146,'武器接触'),(146,149,'白闪')],
}


def marks(name,variant):
    base=MARKS[name]
    if name!='strait' or variant=='render':return base
    # Contact on the 3D blocking pass is later than the animated parry.
    return sorted([*base[1:],
                   (23,25,'叠入手部特写'),
                   (31,32,'五指扣紧'),(38,39,'袖面结冰'),
                   (101,102,'扣臂转到全景'),(120,121,'冰壳开始破裂'),(127,128,'冰卫松手后撤'),
                   (150,151,'转到冰壁侧面'),(154,155,'冰卫双脚着地'),(160,161,'右掌撑冰'),
                   (162,163,'熔拳抵住冰壁'),(177,178,'冰壁崩开'),
                   (201,202,'转入低机位'),(217,218,'手掌离冰'),(222,223,'冰卫离地'),
                   (289,292,'冰雾转俯拍'),(361,362,'越过冰卫肩头'),
                   (338,339,'第一支冰枪飞出'),(438,439,'第一支枪擦身落地'),(445,446,'熔拳拦枪'),
                   (461,462,'碎冰从地面弹起'),(467,468,'冰片嵌入侧壁'),(478,479,'熔卫跨向岩台'),
                   (488,489,'枪尖钉入岩面'),(492,493,'岩台落脚'),(504,505,'蹬离岩台'),
                   (549,550,'熔拳触及腕甲'),(558,568,'格挡反色'),
                   (657,658,'熔卫后脚落地'),(662,663,'前脚踏裂岩面'),
                   (727,728,'第一枚火核离手'),(942,943,'冰卫第一步踏水'),
                   (949,950,'冰卫第二步踏水'),(955,956,'第一枚火核触水'),
                   (978,979,'第二枚火核触水'),(985,986,'第三枚火核触水'),
                   (993,994,'第四枚火核触水'),(1043,1053,'掌下生冰'),
                   (1112,1113,'中央冰尖穿过浪顶'),
                   (1160,1161,'远处火核落在冰面'),(1200,1201,'近处火核触冰'),
                   (1215,1216,'冰层被击穿'),(1248,1249,'冰架掀起'),
                   (1346,1347,'三支冰枪离手'),(1389,1390,'第一支冰枪撞上熔拳'),
                   (1417,1419,'冰墙破裂'),(1437,1438,'冰卫闪过熔拳'),
                   (1497,1498,'掌心接拳'),(1520,1522,'转向俯拍'),(1527,1528,'双手分开'),
                   (1537,1538,'反踢'),(1660,1661,'冰球触礁'),
                   (1686,1687,'第一次回落'),(1695,1696,'第二次回落'),
                   (1767,1769,'破壳'),(1913,1914,'晶隼离掌'),
                   (1967,1968,'侧拍晶隼飞离冰台'),(2019,2020,'转入炎兽口中'),
                   (2062,2063,'喙尖越过獠牙'),(2070,2071,'羽翼触牙'),
                   (2092,2093,'炎兽咬住晶隼的喙'),(2134,2135,'冰翼开始碎裂'),
                   (2174,2175,'冰卫蹬离冰台'),(2177,2178,'熔卫蹬离岩台'),
                   (2208,2211,'横拳掠过镜头'),(2281,2282,'拇指开始结冰'),
                   (2301,2302,'冰壳包住手指'),(2338,2339,'转到冰卫肩头'),
                   (2357,2358,'冰拳离腕'),(2362,2363,'冰流掠过镜头'),
                   (2371,2372,'切向熔卫靴底'),(2381,2382,'熔卫后撤落地'),
                   (2428,2429,'对岸冰拳开始结晶'),(2455,2456,'冰拳与熔拳相撞'),
                   (2496,2497,'冲击光收成十字'),(2523,2524,'冰架开裂'),
                   (2726,2727,'熔拳触冰'),(2762,2763,'熔卫踏上冰坡'),
                   (2841,2842,'冰枪离手'),(2875,2876,'枪尖击中熔拳'),(2969,2970,'熔拳击中冰甲'),
                   (3003,3004,'冰壁受击'),(3382,3383,'晶隼翼尖撞碎冰柱'),
                   (3415,3422,'冰翼掠过熔卫'),(3463,3464,'炎兽从焰心现身'),(3473,3475,'炎兽张口'),
                   (3515,3516,'喉火叠化到海峡'),(3576,3577,'晶隼压翼俯冲'),
                   (3585,3586,'晶隼羽片切入水面'),(3611,3612,'晶翼掠出浪花'),
                   (3646,3647,'第一片晶羽脱离'),(3693,3696,'火羽从獠牙前掠过'),
                   (3710,3711,'喙尖重回画面'),(3714,3715,'燃烧的羽片离开画面'),
                   (3809,3810,'熔拳触到喙尖'),(3810,3811,'喙尖碎片脱离'),
                   (3933,3934,'左侧浪峰越过画面中线'),
                   (3987,3988,'第一支冰枪破碎'),(4003,4004,'水汽升起'),(4014,4015,'末轮冰枪命中'),
                   (4159,4160,'靴底触水，浪头向前推进'),
                   (4168,4169,'冰卫出画前的最后一帧'),(4306,4307,'熔拳冲到镜头前')])


def time(value,rate):
    return dict(OTIO_SCHEMA='RationalTime.1',value=float(value),rate=float(rate))


def span(start,end,rate):
    return dict(OTIO_SCHEMA='TimeRange.1',start_time=time(start,rate),duration=time(end-start,rate))


def item(schema,title,**values):
    return dict(OTIO_SCHEMA=schema,metadata={},name=title,source_range=None,
                effects=[],markers=[],enabled=True,color=None)|values


def clip(path,title,start,end,count,rate,metadata=None,markers=()):
    ref=dict(OTIO_SCHEMA='ExternalReference.1',metadata={},name=path,available_range=span(0,count,rate),
             available_image_bounds=None,target_url=path)
    cues=[]
    for lo,hi,label in markers:
        if lo>=end or hi<=start:continue
        # Clip markers live in the clip's source coordinates.
        cues.append(dict(OTIO_SCHEMA='Marker.2',metadata={},name=label,comment='',
                         marked_range=span(max(start,lo),min(end,hi),rate),
                         color='CYAN' if label=='黑场' else 'ORANGE'))
    return item('Clip.2',title,source_range=span(start,end,rate),metadata=metadata or {},markers=cues,
                media_references={'DEFAULT_MEDIA':ref},active_media_reference_key='DEFAULT_MEDIA')


def project(name,variant):
    fps,width,height,base,_,title=CONFIG[name]
    cuts=schedule(name)
    length=cuts[-1]['end']
    variant='anime' if variant is True else 'render' if variant is False else variant
    movie=base+{'anime':'_anime','render':'','jp':'_JP'}[variant]+'.mp4'
    version={'anime':'动画成片','render':'3D 预演','jp':'日语配音'}[variant]
    cues=marks(name,variant)
    pictures=[]
    for i,shot in enumerate(cuts,1):
        first,end=shot['first'],shot['end']
        meta=dict(strait=dict(scene=shot['scene'],chapter=shot['chapter'],first=first,end=end))
        pictures.append(clip(movie,f"{i:02d}  {shot['title']}",first,end,length,fps,
                             metadata=meta,markers=cues))
    samples=length*48000//fps
    if variant=='jp':
        from cast import sheet
        lines=[(c['first']*800,c['end']*800,c['zh']+'  /  '+c['ja']) for c in sheet()]
        mix=clip('Strait_JP.wav','日语版混音',0,samples,samples,48000,markers=lines)
    else:
        mix=clip(name+'.wav','全片混音',0,samples,samples,48000)
    video=item('Track.1','V1  '+version,kind='Video',children=pictures)
    audio=item('Track.1','A1  立体声',kind='Audio',children=[mix])
    meta=dict(strait=dict(width=width,height=height,frame_rate=fps,frames=length))
    return dict(OTIO_SCHEMA='Timeline.1',metadata=meta,name=f'{title} · {version}',
                global_start_time=time(0,fps),tracks=item('Stack.1','tracks',children=[video,audio]))


def projects():
    for name,config in CONFIG.items():
        for kind,suffix in [('anime','_anime'),('render',''),('jp','_JP')]:
            if kind=='jp' and name!='strait':continue
            yield OUT/(config[3]+suffix+'.otio'),name,kind


def write():
    for path,name,variant in projects():
        data=project(name,variant)
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def validate(otio):
    """Check all ranges and relative paths on disk and after a library round trip."""
    def fits(outer,inner):
        # OTIO contains(TimeRange) is strict at both endpoints. First/last
        # cuts and their markers may legitimately share an edit boundary.
        return (inner.start_time>=outer.start_time and
                inner.end_time_exclusive()<=outer.end_time_exclusive())
    for file,title,variant in projects():
        cuts=schedule(title)
        fps=CONFIG[title][0]
        frames=cuts[-1]['end']
        original=otio.adapters.read_from_file(str(file))
        parsed=otio.adapters.read_from_string(otio.adapters.write_to_string(original))
        for seq in [original,parsed]:
            if len(seq.tracks)!=2 or seq.duration().rescaled_to(fps).value!=frames:
                raise ValueError('Track or duration mismatch: '+file.name)
            v,a=seq.tracks
            if not(len(v)==len(cuts) and len(a)==1 and v.kind=='Video' and a.kind=='Audio'):
                raise ValueError('Missing media in '+file.name)
            if variant=='jp':
                from cast import sheet
                actual=[(t.marked_range.start_time.value,t.marked_range.end_time_exclusive().value)
                        for t in a[0].markers]
                if actual!=[(r['first']*800,r['end']*800) for r in sheet()]:
                    raise ValueError('Incorrect line timing')
            for track in (v,a):
                if track.duration().rescaled_to(fps).value!=frames:raise ValueError('Truncated '+track.name)
                for c in track:
                    link=Path(c.media_reference.target_url)
                    if link.is_absolute() or len(link.parts)!=1 or not (OUT/link).is_file():
                        raise ValueError('Broken media link: '+str(link))
                    if not fits(c.available_range(),c.source_range):raise ValueError('Unavailable frames')
                    for marker in c.markers:
                        if not fits(c.source_range,marker.marked_range):raise ValueError('Invalid marker')
            for c,s in zip(v,cuts,strict=True):
                rr=c.range_in_parent()
                if rr.start_time.value!=s['first'] or rr.end_time_exclusive().value!=s['end']:
                    raise ValueError('Shifted edit: '+s['scene'])
        print(file.name,frames,'frames at',fps,'Hz,',len(cuts),'clips, 1 WAV')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--validate',action='store_true',help='Read with OpenTimelineIO (optional dependency)')
    args=p.parse_args()
    if args.validate:
        import opentimelineio as otio
        validate(otio)
    else:write()
