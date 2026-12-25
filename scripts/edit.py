"""Retiming and source selection. The motion pass is implemented in cadence.py."""
from dataclasses import dataclass
from pathlib import Path
import csv
import json
import math
import os
import re

import numpy as np

from produce import ROOT, CONFIG, schedule, inspect
from balance import NEUTRAL, read

FILM=ROOT/'film'
PLATES=FILM/'takes'


@dataclass(frozen=True)
class Frame:
    number:int
    scene:str
    offset:int
    length:int
    take:str
    local:int
    # Exact position in the 24 Hz plate before snapping to a drawing.
    position:float=-1.0


@dataclass
class Reel:
    take:str
    first:int
    stop:int
    base:int


def positions(duration,spec):
    """End-exclusive source interval, optional [destination offset, source ID] anchors."""
    if len(spec) not in (3,4) or duration<2:
        raise ValueError(f'Bad length or spec {spec}')
    take,start,stop,*pins=spec
    if not re.fullmatch('[a-zA-Z0-9-]+',take) or not 0<=start<stop:
        raise ValueError(f'Invalid take {spec}')
    anchors=[(0,start),*(pins[0] if pins else []),(duration-1,stop-1)]
    if not all(type(v)==int for pair in anchors for v in pair):
        raise ValueError('Frame indices must be integers')
    if any(a>=c or b>d for (a,b),(c,d) in zip(anchors,anchors[1:])):
        raise ValueError(f'Non-monotone anchors for {take}: {anchors}')
    x,y=zip(*anchors)
    return [(take,float(i)) for i in np.interp(np.arange(duration),x,y)]


def retime(duration,spec):
    """Nearest drawn cel, with half-way ties going to the next cel."""
    return [(take,math.floor(t+.5)) for take,t in positions(duration,spec)]


def timeline(name,source=None):
    path=FILM/('edit.json' if name=='strait' else 'clash-edit.json')
    source=json.loads(path.read_text(encoding='utf-8')) if source is None else source
    shots=schedule(name)
    wanted={s['scene'] for s in shots if s['scene']!='black'}
    if wanted!=set(source):
        raise ValueError(f'Decision list does not match shots: {wanted^set(source)}')
    rows=[]
    sakuga = (name == 'strait' and os.environ.get('STRAIT_RETAKE') == '5')
    shot_num = 0
    for shot in shots:
        slug=shot['scene']
        length=shot['end']-shot['first']
        intervals=[]
        if slug=='black':
            intervals=[('-',-1)]*length
        elif sakuga:
            shot_num += 1
            n24 = max(2, round(length * 24 / 60))
            intervals = positions(length, [f's{shot_num:02d}-{slug}', 0, n24])
        else:
            spec=source[slug]
            parts=spec['parts'] if isinstance(spec,dict) else [[length,*spec]]
            for end,*piece in parts:
                intervals+=positions(end-len(intervals),piece)
        if len(intervals)!=length:
            raise ValueError(f'Gap in edit: {slug}')
        for i,(take,index) in enumerate(intervals):
            rows.append(Frame(shot['first']+i,slug,i,length,take,math.floor(index+.5),index))
    return rows


def flatten(rows):
    """Express possibly disjoint source ranges as one monotone input stream."""
    reels,indices=[],[]
    end=0
    for row in rows:
        if row.take=='-':
            indices.append(-1)
            continue
        if not reels or reels[-1].take!=row.take or row.local<reels[-1].stop-1:
            reels.append(Reel(row.take,row.local,row.local+1,end))
        r=reels[-1]
        r.stop=row.local+1
        end=r.base+r.stop-r.first
        indices.append(end-1)
    return reels,indices


def validate(rows,takes):
    fps=24
    info={}
    for row in rows:
        take=row.take
        if take=='-':continue
        if take not in info:
            if take=='geometry':
                info[take]=(1920,1080,192)
            else:
                path=takes/(take+'.mp4')
                if not path.is_file():raise FileNotFoundError(path)
                v=next(s for s in inspect(path) if s['codec_type']=='video')
                if v['r_frame_rate']!=f'{fps}/1' or v['width']*9!=v['height']*16:
                    raise ValueError(f'{take} must be 16:9 at 24 fps')
                info[take]=(int(v['width']),int(v['height']),int(v['nb_frames']))
        if not 0<=row.local<info[take][2]:
            raise ValueError(f'Take out of range {row}')
    return info


def background(row):
    """Keep the clean plates local to their own original take and foreground pose."""
    if os.environ.get('STRAIT_RETAKE')=='5':
        return '',-1
    if row.scene=='opening' and row.take=='art01a' and 0<=row.number<25:
        return 'art01a',75
    if 2208<=row.number<=2210 and row.scene=='meet' and row.take=='art09a' and row.position==88:
        return 'art09a',86
    if 2338<=row.number<=2343 and row.scene=='knuckle' and row.take=='art28b' and row.position==67:
        return 'art10a',88
    if 3473<=row.number<=3474 and row.scene=='howl' and row.take=='art15a' and row.position==72:
        return 'art15a',73
    if row.number==3515 and row.scene=='hunt' and row.take=='art15a' and row.position==95:
        return 'art15a',94
    if row.scene=='shatter' and row.take=='art16a' and 3754<=row.number<3848:
        return 'art16a',75
    if row.scene=='shadow' and row.take=='art26b' and 4032<=row.number<4100:
        return 'art19a',2
    return '',-1


def underpaintings(rows):
    """Return only the clean plates required for this render, in stable order."""
    plates=sorted({background(row) for row in rows}-{('',-1)})
    return [Reel(take,frame,frame+1,0) for take,frame in plates]


# These ranges use the 60 Hz feature clock. "tint" means that changing
# the drawing affects light and colour but will not replace the actors.
# "ink" marks hand-timed threshold drawings which take over the image.
# Keep the CSV, the viewer and the execution ranges on the same schedule.
STAGING = [
    (0,25,'overlay','breaker','拳锋、水花和海岸分层处理。'),
    (25,101,'tint','clasp','五根手指扣住衣袖。冰晶绕过指腹长向肩头，热流沿裂隙回涌。环境色来自'),
    (101,150,'tint','rupture','全景接上同一只手和衣袖。冰壳沿前臂破裂，熔拳从冰卫头顶掠过。环境色来自'),
    (150,201,'backdrop','bastion','冰卫俯身撑冰，熔拳抵住晶壁，95 块碎冰依次脱离。天空和海面来自'),
    (201,292,'tint','takeoff','镜头从冰面转到熔卫身后，冰卫撑地跃起，空中翻身。环境色来自'),
    (292,357,'tint','plunge','从冰卫肩后看到下方的熔卫。五支冰枪穿过掌边的雾气，沿各自的轨迹飞出。环境色来自'),
    (357,429,'tint','plunge','摄影机从五条抛物线之间掠过，俯视海面上的熔卫。环境色来自'),
    (429,520,'tint','vault','熔卫挡开冰枪，碎片嵌入侧壁。岩台翻起，枪杆折断，熔卫蹬上岩台。环境色来自'),
    (520,558,'overlay','parry','三维腕甲、拳锋和冰屑与人物原画合成。'),
    (568,638,'tint','turnkick','冰洞、两名守卫和靴子的动作由三维场景生成。环境色来自'),
    (638,712,'tint','landfall','两名守卫在空中分开。熔卫两脚先后落地，裂纹从落脚处扩散。环境色来自'),
    (712,940,'tint','downpour','熔卫举臂发射火核，镜头越过云层，跟随第一枚火核落向海面。环境色来自'),
    (940,1068,'tint','shorebreak','两步落脚，四枚火核入水。镜头越过前浪，跟随冰卫潜入水下。环境色来自'),
    (1068,1131,'tint','whitecap','两股浪花合在一起，中间的冰尖越过浪顶。环境色来自'),
    (1131,1240,'tint','subglacial','摄影机潜在冰下，两名守卫从火光两侧跑过，第二枚火核击穿冰层。环境色来自'),
    (1240,1330,'tint','breakoff','冰卫沿抬起的冰架向高处跑，熔卫在岸边滑退。环境色来自'),
    (1330,1407,'tint','uphill','镜头从冰卫指尖转到冰枪上方，再跟随枪尖接近熔拳。环境色来自'),
    (1407,1418,'tint','uphill','同一只熔拳继续向前，裂纹从接触点向冰面边缘扩展。环境色来自'),
    (1418,1488,'tint','splinters','镜头转到碎裂的冰面后，冰卫低头从熔拳下方闪过。环境色来自'),
    (1488,1522,'tint','grip','冰卫抬起手掌，接住熔拳。两只手抵在一起，蒸汽从指缝间冒出。环境色来自'),
    (1522,1630,'tint','counterturn','反踢和冰牢使用三维人物与冰壳。环境色来自'),
    (1630,1749,'tint','descent','冰球坠落、两次反弹和冰卫落地由三维场景生成。环境色来自'),
    (1749,1768,'tint','hatch','三维冰壳分为 275 块。天空色调来自'),
    (1768,1869,'overlay','hatch','碎裂的冰壳和滑行的冰卫与炎兽原画合成。'),
    (1869,1908,'overlay','uplift','冰粒随原画里的手掌聚拢。'),
    (1908,1967,'tint','uplift','冰卫、冰台和晶隼由三维场景生成。天空色调来自'),
    (1967,2019,'tint','gorge','摄影机追着晶隼越过冰柱。三维羽片随着拍翼动作翻转。天光来自'),
    (2019,2080,'tint','snap','摄影机位于炎兽口内。晶隼和两排牙齿由三维场景生成。冷光来自'),
    (2080,2090,'ink','finish','翼缘收拢成两圈黑白弧线，交替反色。'),
    (2092,2191,'tint','crossing','镜头拉远，两兽在半空中碎裂。两人跃起，从大冰块下方穿过。天空取色来自'),
    (2191,2208,'tint','ricochet','两名守卫和飞散的冰晶由三维场景生成。环境色来自'),
    (2208,2221,'overlay','ricochet','三维冰晶叠在拳锋与衣袖前。'),
    (2221,2281,'tint','ricochet','格挡、反弹和落地由三维场景生成。环境色来自'),
    (2281,2338,'tint','encase','冰壳沿弯曲的手指向手腕生长。摄影机沿着指节转向肩头，环境色来自'),
    (2338,2344,'overlay','encase','三维的冰拳和前臂接到冰卫肩上，露出眼睛。'),
    (2352,2360,'overlay','outrush','同一只三维冰拳从画面左边掠过，冰卫转身送拳。'),
    (2360,2372,'tint','outrush','拳锋从镜头旁擦过。冰流旋转着冲向对岸，天光来自'),
    (2372,2409,'tint','delivery','熔卫落地，岩屑从靴底飞起。披风和手臂跟随肩头转动。环境色来自'),
    (2409,2448,'tint','delivery','摄影机越过熔卫肩头，贴着熔拳飞向对岸的冰卫。环境色来自'),
    (2448,2485,'tint','hammerblow','两只拳头抵在一起，熔流沿着指节卷向冰面。环境色来自'),
    (2485,2486,'ink','finish','保留三维双拳的彩色残影，再叠加第一张反色图。'),
    (2486,2491,'ink','finish','手腕与指节从暗部显现，拳锋之间的亮光逐渐扩大。'),
    (2491,2498,'ink','finish','冲击波向两边展开，随后收成一道十字光。'),
    (2498,2501,'ink','finish','亮光铺满画面，四角留有放射状的线条。'),
    (2501,2585,'tint','breakline','冰架沿三道裂缝断开，浪柱和冰块由三维场景生成。海面色调来自'),
    (2585,2756,'tint','bore','摄影机穿入三维浪管，再转到冰壁外看向熔拳。环境色来自'),
    (2756,2904,'tint','ridgerun','跑动、冰枪抛射和挡拳使用同一套人物骨架。天空色调来自'),
    (2904,3066,'tint','intercept','两名守卫、拳锋和冰壁由三维场景生成。环境色来自'),
    (3066,3245,'tint','shelf','冰架、岸壁和人物由三维场景生成。冰面色调来自'),
    (3245,3342,'tint','flight','冰卫、冰台和晶隼由三维场景生成。天空色调来自'),
    (3342,3412,'tint','glide','晶隼穿过两列冰柱，羽片、冰屑和岩台都在同一三维场景里。天光色调来自'),
    (3412,3428,'overlay','gust','三层冰羽从熔卫面前扫过，羽尖甩出冰屑。保留人物与熔核原画。'),
    (3473,3475,'overlay','gust','上颚先抬起，热焰擦过獠牙，露出后方的喉火。'),
    (3515,3582,'backdrop','skydive','海峡上方的晶隼、炎兽和近景的浪头由三维场景生成。远处的冰崖和天空来自'),
    (3582,3635,'tint','skimming','晶隼、炎兽和五道浪脊由三维场景生成。天空色调来自'),
    (3635,3696,'overlay','pinions','晶羽依照炎兽的颚部轨迹飞出。'),
    (3696,3742,'tint','reentry','晶隼从燃烧的羽片下冲出，转向冰壁外侧。天空色调来自'),
    (3754,3848,'overlay','rime','熔拳触到晶隼的喙尖，316 块翼片和喙片在同一机位下飞散。'),
    (3848,3971,'overlay','bowspray','碎壳、迎面扑来的深水浪和飞沫与熔拳原画合成。'),
    (3971,4032,'tint','salvo','冰枪刺中熔拳，碎片和水汽从拳面各个落点散开。天空色调来自'),
    (4032,4100,'overlay','overhang','三维熔拳投下的影子掠过冰面。'),
    (4100,4149,'tint','narrows','镜头后撤，冰卫穿过冰屑，冰墙在他身后抬起。环境色来自'),
    (4149,4198,'tint','narrows','冰卫踏出水花，镜头追过他，跟随浪头掠向海面。环境色来自'),
    (4198,4314,'tint','narrows','镜头绕到浪前。两壁先后冻结，熔拳冲开水雾，融开沿途凸起的冰棱。环境色来自'),
]


def source_role(name,row):
    if row.take=='-':return 'black',''
    if row.take=='geometry':return 'geometry',''
    if name=='strait':
        if os.environ.get('STRAIT_RETAKE')=='5':
            return 'drawing','sakuga_2d'
        for begin,end,role,module,_ in STAGING:
            if begin<=row.number<end:return role,module
    return 'drawing',''


def export(rows,path,name):
    from cadence import sample_map
    with path.open('w',encoding='utf-8') as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow(('master_frame','scene','shot_frame','source','source_frame_24',
                    'from_24','to_24','phase','background','background_frame_24','source_role','module'))
        for r,(a,b,fraction) in zip(rows,sample_map(rows),strict=True):
            w.writerow((r.number,r.scene,r.offset,r.take,r.local,a,b,fraction,*background(r),*source_role(name,r)))


# Direction, threshold, amber/red tint and amount. These hand-timed flashes
# are tied to the 60 Hz timeline, irrespective of the drawing cadence.
def exposures():
    with (FILM/'impacts.csv').open(encoding='utf-8') as stream:
        return {int(r['frame']):tuple(float(r[k]) for k in ('polarity','anime','tint','weight'))
                for r in csv.DictReader(stream)}


HITS=exposures()
# Timelines of physical impulses. Amplitude in thousandths of frame height.
PULSES=[(2,6),(106,12),(179,9),(222,5),(448,8),(553,8),(622,13),(666,4),(947,11),(1091,9),
        (1425,10),(1572,5),(1694,6),(1756,10),(1941,5),(2081,13),(2153,10),(2227,10),
        (2460,11),(2486,18),(2723,9),(2888,7),(3010,13),(3150,4),(3283,4),(3478,7),
        (3613,6),(3667,7),(3746,10),(3814,9),(3910,6),(4011,11),(4069,5),(4294,12)]


def cue(row,lens,grade,short=False):
    slug=row.scene
    f=row.number
    u=row.offset/max(1,row.length-1)
    travel=.57*u+.43*u*u*(3-2*u)
    start,stop,x,y,rays,streaks=lens.get(slug,(1,1,.5,.5,0,0))
    sakuga=(not short and os.environ.get('STRAIT_RETAKE')=='5')
    punch=shake_x=shake_y=theta=0.
    hit_burst=0.
    for at,amount in (() if short else PULSES):
        t=f-at
        if not -2<=t<=18:continue
        weight=.001*amount*math.exp(-abs(t)*(.55 if t<0 else .175))*(1.65 if sakuga else 1.0)
        punch+=weight*2.69
        shake_x+=weight*.55*math.sin(1.065*t+.33)
        shake_y+=weight*.88*math.cos(.84*t-.73)
        theta+=weight*.31*math.sin(.59*t+.29)
        if sakuga and -1<=t<=8:
            hit_burst=max(hit_burst,min(1.,(amount/11.)*math.exp(-abs(t)*.32)))
    if sakuga:
        # Smooth, continuous 60 Hz framing for full-1080p 2D sakuga plates:
        # preserve 1:1 full-frame reference layout and true 2D cel colors while delivering sharp strike impact.
        base_start=1.012+min(0.045,max(0.,start-1.)*.14)
        base_stop=1.012+min(0.055,max(0.,stop-1.)*.14)
        zoom=base_start+(base_stop-base_start)*travel+punch
        x=.5+(x-.5)*.16
        y=.5+(y-.5)*.16
        rays=max(rays*.55,hit_burst*.46)
        streaks=max(streaks*.55,hit_burst*.54)
        if slug in ('strike','kick','breach','visor','blast','ram','shatter','chase','sprint'):
            rays=max(rays,.12+.18*math.sin(math.pi*u))
            streaks=max(streaks,.15+.22*math.sin(math.pi*u))
        aspect=1902/1080
        ca,sa=abs(math.cos(theta)),abs(math.sin(theta))
        half_x=(aspect*ca+sa)*9/32
        half_y=(aspect*sa+ca)*.5
        k=min(1./zoom,.5/half_x,.5/half_y)
        safety=abs(theta)*1.79
        gap=min((1.-k)*.5,safety*.5)
        def contain_s(c,half_span):
            edge=max(gap+k*.5,half_span*k)
            return max(edge,min(1.-edge,c))
        cx=contain_s(.5+(x-.5)*(1.-k)+shake_x,half_x)
        cy=contain_s(.5+(y-.5)*(1.-k)+shake_y,half_y)
        glow=1.05 if slug in ('beast','giant','charge','pressure','blast','howl','ram','strike','breach','visor') else .75
        hit=HITS.get(f,(0,0,0,0))
        fade={4311:.3583,4312:.6013,4313:.8565}.get(f,0)
        center=(.665,.5) if slug=='beak' else (.51,.53) if slug=='blast' else (.50,.5)
        return [*NEUTRAL[:4],cx,cy,k,theta,f,rays,streaks,glow,*hit,*center,fade,.035]
    zoom=start+(stop-start)*travel+punch
    if slug=='opening':
        zoom=1.034+.031*u+.029*math.exp(-((f-2.)/2.13)**2)
        # Strike the next composition at the end of the shutter.
        exit=max(0.,(f-22.)/2.)
        zoom+=.258*exit*exit+.058*math.exp(-((f-1.95)/1.17)**2)
        x=.41+.032*exit
        y=.62-.073*exit
        theta+=.012*math.sin(4.3*u)-.071*exit*exit
        rays=.084+.815*math.exp(-((f-24.)/1.61)**2)
    if slug=='strike':
        # Release into the guard, recoil, then track the retreating fighter.
        push=max(0.,(f-134.)/15.)
        recoil=math.exp(-((f-129.)/2.7)**2)
        zoom+=.064*recoil+.294*push**2
        x-=.486*push
        y-=.172*push
        theta+=.09*push**2
        rays+=.634*push**2+.597*recoil
    if slug=='rise':
        up=math.exp(-((f-238.)/12.6)**2)
        zoom=1.025+.038*up+.244*u*u
        x=.45
        y=.011
        rays+=.529*up
        streaks+=.361*up
        theta+=.024*math.sin(math.pi*u)*up
    if slug=='dive':
        rays+=.23*math.sin(math.pi*u)
        theta+=.055*math.sin(math.pi*u)
    if slug=='under':
        theta+=.115*math.sin(math.pi*1.47*u)
        x+=.21*math.sin(1.79*math.pi*u)
        zoom+=.29*u*u+.042*math.exp(-((f-1159)/4.6)**2)
        zoom+=.16*math.exp(-((f-1226)/6.8)**2)
        rays+=.62*max(0.,(u-.68)/.32)**2
    if slug=='lances' and f>=1396:
        w=(f-1396.)/10.
        zoom+=.31*w
        x=.62-.427*w
        y=.49-.151*w
        theta+=.047*w
    if slug=='collision' and f==2091:
        # Last cel of the white-out before the three-dimensional reverse.
        zoom=3.091+punch*.491
        x=.5+.01/(1-1/zoom)
        y=.5-.176/(1-1/zoom)
        theta-=.02
        rays+=.571*math.exp(-((f-2097.)/2.13)**2)
        streaks*=math.exp(-((f-2097.)/4.17)**2)
    if slug=='meet':
        # The incoming shoulder and the guard move in separate planes on
        # frames 2208..2210. Match the eyeline before returning to one cel.
        keys=[(2191,1.31,.506,.442),(2205,1.39,.514,.439),
              (2206,1.419,.389,.412),(2208,1.53,.402,.416),
              (2211,1.51,.443,.432),(2212,1.339,.421,.445),
              (2214,1.313,.534,.459),(2216,1.286,.489,.471),
              (2217,1.241,.451,.476),(2219,1.236,.395,.485),
              (2220,1.249,.391,.496)]
        times,lens_x,aim_x,aim_y=zip(*keys)
        zoom=float(np.interp(f,times,lens_x))
        x=.5+(float(np.interp(f,times,aim_x))-.5)/(1.-1./zoom)
        y=.5+(float(np.interp(f,times,aim_y))-.5)/(1.-1./zoom)
        streaks+=.45*math.sin(math.pi*u)
    if slug=='knuckle' and row.take=='art10a':
        # Follow the new centre of the eyes across drawings 88 to 91.
        # The crop begins on the same trajectory as the shoulder insert.
        keys=[(.531,.474,.422),(.536,.47,.429),(.541,.468,.431),
              (.549,.464,.437),(.548,.469,.42),(.537,.464,.401),
              (.524,.458,.379),(.496,.447,.327)]
        cx,cy,extent=keys[f-2344]
        zoom=1./extent
        x=.5+(cx-.5)/(1.-extent)
        y=.5+(cy-.5)/(1.-extent)
        theta=shake_x=shake_y=0.
        rays=streaks=0.
    if slug=='kick' and 576<=f<=617:
        # As the camera clears the lip of the ice, cross the axis on the
        # rising knee and accelerate through the far end of the tunnel.
        z=min(1.,max(0.,(f-577.)/25.))
        zoom+=.43*math.sin(math.pi*z)**2+.15*math.exp(-((f-604.)/6.1)**2)
        x=.529-.14*z
        y=.42+.041*math.sin(.17*f)
        theta+=.14*math.sin(.153*(f-576))
        rays+=.57*math.exp(-((f-603.)/5.)**2)
    if slug=='tunnel':
        # A continuous lens rush carries the last hold of the fireball.
        # Its impulsive growth falls two frames ahead of the reverse angle.
        lead=max(0.,min(1.,(f-2699.)/5.))
        zoom+=.34*lead**2*(3.-2.*lead)
        theta+=.061*lead
        rays+=.32*lead
    if slug=='melt':
        close=max(0.,(f-2735.)/20.)
        pull=math.exp(-((f-2731.)/4.1)**2)
        zoom+=.36*pull+.21*close**1.52
        theta+=.111*pull-.112*close**2
        rays+=.37*pull+.67*close
    if slug=='volley':
        # Bank with the leading spear. The rest of the salvo passes the
        # lens at different depths while the punch is winding up.
        slide=min(1.,max(0.,(f-2832.)/52.))
        lean=math.sin(slide*math.pi)
        zoom+=.205*lean+.18*math.exp(-((f-2876.)/7.4)**2)
        theta+=.145*math.sin(slide*math.pi*2.1)*lean
        x=.75-.42*math.sin(slide*3.55)*lean
        y=.44+.26*math.sin(slide*6.07)
        if f>=2886:
            zoom+=.23*math.exp(-((f-2886.)/9.)**2)
            x=.53+.19*(f-2886)/18.
            y=.41+.07*(f-2886)/18.
            theta-=.08*(2904.-f)/18.
    if slug=='evade':
        # The dolly keeps turning as the cape crosses the line of action.
        # Move the axis from shoulder to wrist during the final extension.
        a=math.sin(math.pi*u)
        fold=max(0.,(f-2965.)/8.)
        zoom+=.31*a+.62*fold**2+.28*(1.-u)**7
        theta+=.30*math.sin(2.43*math.pi*u)*a-.209*fold
        x=.52+.183*math.sin(6.76*u)-.368*fold**2
        y=.52-.15*math.cos(6.28*u)+.313*fold
        rays+=.38*fold
    if slug=='ram':
        wind=max(0.,1.-(f-2974.)/23.)
        recoil=math.exp(-((f-3014.)/13.)**2)
        jolt=math.exp(-((f-3027.)/9.)**2)
        plant=math.exp(-((f-2989.5)/1.64)**2)
        zoom+=.326*wind+.291*recoil+.231*jolt+.153*plant
        theta+=.059*plant
        x=.38+.277*wind-.088*recoil+.17*jolt
        y=.53-.11*wind+.091*math.sin(.33*(f-3003.))*recoil
        theta+=-.159*wind+.10*math.sin(.247*(f-3003.))*recoil
        rays+=.58*recoil
    if slug=='bite':
        # Measure this move in image-plane coordinates. Chase the ridge
        # of the muzzle, starting just before the jaws close. Keep a
        # four-frame hold before the splintered quills break away.
        keys=[(3635,1.286,.518,.493,-.043),(3636,1.307,.516,.494,-.041),
              (3640,1.41,.509,.499,-.069),(3644,1.64,.48,.438,-.109),
              (3645,1.591,.516,.447,-.077),(3646,1.541,.518,.439,-.076),
              (3647,1.522,.516,.441,-.079),(3648,1.521,.409,.433,-.083),
              (3650,1.469,.397,.432,-.083),
              (3651,1.453,.428,.46,-.081),(3652,1.496,.442,.468,-.069),
              (3654,1.568,.444,.478,-.057),
              (3655,1.509,.482,.533,-.043),(3656,1.548,.485,.53,-.042),
              (3660,1.586,.479,.519,-.037),(3661,1.602,.472,.514,-.027),
              (3663,1.589,.498,.516,-.003),
              (3666,1.648,.493,.49,-.047),(3668,1.648,.493,.49,-.047),
              (3672,1.723,.498,.497,-.087),(3675,1.717,.501,.496,-.063),
              (3676,1.718,.538,.513,-.049),(3680,1.718,.538,.513,-.049),
              (3681,1.819,.565,.541,-.021),(3682,1.764,.621,.568,-.042),
              (3684,1.764,.621,.568,-.042),(3685,1.821,.632,.587,-.036),
              (3686,1.947,.651,.602,-.019),(3687,1.959,.65,.605,-.019),
              (3691,2.006,.659,.61,-.032),(3693,2.067,.691,.617,-.063),
              (3695,2.356,.687,.613,-.073)]
        times,magnification,cx,cy,roll=zip(*keys)
        zoom=float(np.interp(f,times,magnification))
        x=.5+(float(np.interp(f,times,cx))-.5)/(1.-1./zoom)
        y=.5+(float(np.interp(f,times,cy))-.5)/(1.-1./zoom)
        theta=float(np.interp(f,times,roll))
    if slug=='shatter':
        # The open mouth is the fulcrum of the recoil. Slow the lens
        # between the stress pulses while the cracks advance along the wing.
        t=row.offset
        motion=[(0,1.639,.543,.461,-.074),(3,1.478,.526,.474,.008),
                (6,1.451,.521,.491,.032),(10,1.399,.514,.469,.016),
                (13,1.329,.501,.454,-.017),(14,1.325,.499,.453,-.022),(18,1.247,.488,.449,-.016),
                (23,1.172,.492,.449,.004),(28,1.16,.495,.449,.01),
                (33,1.145,.49,.455,-.001),(38,1.121,.497,.46,.002),
                (43,1.122,.487,.452,.003),(48,1.105,.494,.459,-.003),
                (53,1.106,.49,.452,.002),(56,1.144,.5,.46,-.021),
                (58,1.19,.513,.471,.017),(61,1.129,.518,.491,-.02),
                (62,1.126,.519,.49,-.018),(63,1.126,.519,.49,-.018),
                (65,1.127,.521,.485,-.011),(70,1.166,.531,.454,.034),
                (75,1.184,.543,.461,.012),(80,1.206,.55,.471,.016),
                (85,1.228,.554,.481,.01),(90,1.241,.566,.477,.013),
                (93,1.241,.563,.477,.009)]
        times,lens_x,aim_x,aim_y,roll=zip(*motion)
        if 19<=t<=53 or 69<=t<93:
            i=(t-18)%5
            t+=min(2,i)*2.41-.964*i
        clamp=float(np.interp(t,[27,38,52,54,64,71,93],[0,.52,.62,0,0,.716,.819]))
        centre=(1.121,.492,.454) if t<60 else (1.154,.53,.457)
        zoom,cx,cy=[float(np.interp(t,times,col))*(1.-clamp)+c*clamp
                    for col,c in zip([lens_x,aim_x,aim_y],centre)]
        zoom+=punch*.261
        x=.5+(cx-.5)/(1.-1./zoom)
        y=.5+(cy-.5)/(1.-1./zoom)
        shake_x*=.45
        shake_y*=.45
        theta+=float(np.interp(t,times,roll))*(1.-clamp)
        rays+=.419*math.exp(-((f-3760.4)/1.57)**2)
    if slug=='maw':
        zoom+=.49*max(0.,(u-.68)/.32)**2
        rays+=.37*max(0.,(u-.66)/.34)
    if slug=='shadow' and f>=4085:
        # Same face size and eye line on both sides of the lens crossing.
        w=(f-4085.)/14.
        zoom+=.565*w*w
        x=.502
        y=.69-.065*w
        theta+=.041*w
        streaks+=.375*w
    if slug=='chase':
        w=max(0.,1.-u*1.59)
        zoom+=.73*w*w+.15*math.sin(u*math.pi)**2
        x=.498+.08*w*math.sin(math.pi*u*4.59)
        y=.518-.334*w
        theta+=.04*w+.083*math.sin(u*math.pi*2.51)
        streaks+=.41*w
    if slug=='sprint' and f>=4182:
        w=(f-4182.)/15.
        zoom+=.114*w**2
        x=.38+.29*w*w
        y=.52+.114*w
        theta-=.055*w
    if slug=='wake':
        zoom+=.41*max(0,(u-.74)/.26)**2
        theta+=.14*u*u
    if slug=='canyon':
        pan=math.exp(-((f-4219.)/3.32)**2)
        zoom+=.061*pan
        x+=.31*math.tanh((f-4219.)/2.6)*pan
        theta+=.037*pan
        zoom+=1.12*max(0,(u-.88)/.12)**2
    if slug=='summon' and f<1908:
        # Run up the sleeve into the answering shot, then lead the glowing
        # palm out of frame as the first crystals detach.
        keys=[(1869,2.939,.572,.312,-.142),(1870,2.416,.502,.341,-.087),
              (1871,2.288,.487,.351,-.061),(1873,2.496,.452,.292,.027),
              (1877,1.932,.462,.371,.129),(1882,1.467,.531,.456,.058),
              (1887,1.409,.535,.424,-.016),(1892,1.286,.487,.471,-.09),
              (1896,1.279,.491,.473,-.094),(1897,1.321,.514,.46,-.073),
              (1900,1.321,.519,.459,-.071),(1902,1.437,.538,.425,-.025),
              (1906,1.446,.541,.424,-.023),(1907,1.51,.559,.418,.012)]
        knots,*tracks=zip(*keys)
        zoom,cx,cy,theta=[float(np.interp(f,knots,a)) for a in tracks]
        x=.5+(cx-.5)/(1.-1./zoom)
        y=.5+(cy-.5)/(1.-1./zoom)
    if slug=='giant':
        # Twenty-four changes in the furnace silhouette. The dolly catches up
        # with the fist, runs abreast of it, then falls into its bow wave.
        # The spray and the damped follow-through are integrated at 60 Hz.
        poses=[(1.16,.614,.462),(1.34,.638,.458),(1.54,.604,.476),
               (1.77,.566,.434),(1.84,.486,.508),(1.96,.502,.47),
               (2.01,.438,.492),(2.05,.409,.435),(2.03,.377,.455),
               (1.856,.397,.521),(1.773,.407,.533),(1.544,.372,.529),
               (1.341,.382,.534),(1.29,.406,.521),(1.26,.407,.531),
               (1.24,.408,.547),(1.26,.399,.535),(1.263,.396,.547),
               (1.21,.424,.525),(1.22,.412,.536),(1.25,.399,.54),
               (1.263,.415,.506),(1.31,.409,.544),(1.32,.407,.524),(1.35,.413,.509)]
        t=row.offset
        index=t//5
        # Settle a little more on the first frame after each new drawing.
        phase=min(24.,index+(.093 if t%5==4 else .062 if t%5>0 else 0.))
        if f==3877:phase=5.223
        if f==3887:phase=7.823
        if 3888<f<3893:phase=8.+.012*(t%5)
        if 3893<=f<3968 and t%5:phase=index+.181+.008*(t%5)
        if f==3927:phase=15.329
        if f==3957:phase=21.294
        if f>=3968:phase=23.13+.41*(f-3968)
        length,ox,oy=(float(np.interp(phase,range(len(poses)),v)) for v in zip(*poses))
        zoom=length+punch
        x=.5+(ox-.5)/(1.-1./zoom)
        y=.5+(oy-.5)/(1.-1./zoom)
        theta+=.033*math.sin(2.69*phase)*math.exp(-t/75.)
        rays+=.195*math.exp(-((t-30)/13.)**2)
    if slug=='launch':
        # Track the outgoing kick. The lens drops to ground level just
        # before the heel lands, then follows a crack running along the rock.
        follow=min(1.,row.offset/8.)
        if f<636:
            zoom+=.134+.514*math.sin(.5*math.pi*follow)
            theta+=.132*follow
            x=.519+.266*follow
            y=.476-.106*follow
        else:
            rise=math.exp(-((f-662.)/7.8)**2)
            fall=math.exp(-((f-639.)/4.91)**2)
            zoom+=.24*rise+.16*fall+.124*math.exp(-((f-709.)/4.2)**2)
            zoom+=.117*math.exp(-((f-655.)/2.9)**2)
            theta-=.063*fall-.026*rise
            x=.51-.312*fall+.069*rise
            y=.69+.091*rise-.216*fall
            streaks+=.41*fall+.22*rise
    if slug=='meteor':
        zoom+=.13*math.sin(u*math.pi*1.63)**2
    if slug=='charge':
        zoom+=.18*math.sin(u*math.pi)**2
        theta+=.105*math.sin(math.pi*u)
        x-=.245*(1.-travel)**3+.42*travel
        y+=.131*math.sin(5.21*u)
    if slug=='beast':
        # Leave the jaw on camera right as the guard slides into frame.
        keys=[(1768,1.151,.57,.42,.02),(1777,1.25,.593,.417,-.009),
              (1778,1.28,.59,.424,0.),(1779,1.504,.624,.458,.043),
              (1782,1.413,.562,.481,-.021),(1786,1.518,.52,.51,-.003),
              (1789,1.527,.341,.571,.047),(1793,1.515,.311,.591,.016),
              (1795,1.432,.304,.663,-.042),(1798,1.404,.307,.643,-.059),
              (1800,1.544,.241,.579,-.046),(1804,1.517,.257,.584,-.061),
              (1807,1.411,.211,.563,-.033),(1812,1.313,.154,.513,.034),
              (1817,1.189,.046,.504,.024),(1822,1.115,.021,.537,.008),
              (1828,1.105,.041,.569,-.006),(1834,1.152,.011,.537,.001),
              (1839,1.171,.011,.497,.003),(1868,1.288,.017,.539,.009)]
        abscissa,*track=zip(*keys)
        zoom,x,y,theta=[float(np.interp(f,abscissa,v)) for v in track]
    if slug=='howl' and 3463<=f<3476:
        # Roll toward the rising tooth line before the wide-open jaw.
        # The second cel has its own framing at the end of this move.
        keys=[(3463,1.096,.36,.49,0.),(3467,1.11,.358,.49,-.009),
              (3468,1.203,.332,.486,-.043),(3471,1.209,.33,.49,-.049),
              (3472,1.21,.329,.492,-.051),(3473,1.237,.326,.509,-.061),
              (3474,1.26,.326,.516,-.074),(3475,1.107,.36,.49,0.)]
        abscissa,*track=zip(*keys)
        zoom,x,y,theta=[float(np.interp(f,abscissa,v)) for v in track]
    if slug=='orb':
        y=.45+.13*math.sin(u*math.pi)
    # The rotate-and-crop operation in finish.metal works in image-height
    # units. A roll may require extra overscan even when the view is centred.
    aspect=16/9 if short else 1902/1080
    ca,sa=abs(math.cos(theta)),abs(math.sin(theta))
    half_x=(aspect*ca+sa)*9/32
    half_y=(aspect*sa+ca)*.5
    k=min(1./zoom,.5/half_x,.5/half_y)
    safety=abs(theta)*1.79
    gap=min((1.-k)*.5,safety*.5)
    def contain(c,half_span):
        edge=max(gap+k*.5,half_span*k)
        return max(edge,min(1.-edge,c))
    cx=contain(.5+(x-.5)*(1.-k)+shake_x,half_x)
    cy=contain(.5+(y-.5)*(1.-k)+shake_y,half_y)
    glow=1.12 if slug in ('beast','giant','charge','pressure','blast','howl','ram') else .76
    if short:glow=.08 if row.take=='geometry' else .44
    hit=(0,0,0,0) if short else HITS.get(f,(0,0,0,0))
    fade=0 if short else {4311:.3583,4312:.6013,4313:.8565}.get(f,0)
    center=(.665,.5) if slug=='beak' else (.51,.53) if slug=='blast' else (.50,.5)
    vignette=0. if short else .092
    # Keep the ice fist travelling from screen left to right on both cuts.
    if row.take=='art28b' or (row.take=='art10a' and row.local>=85):
        k=-k
    return [*grade.get(slug,NEUTRAL)[:4],cx,cy,k,theta,-1-f if short else f,rays,streaks,glow,*hit,*center,fade,vignette]


def write_map(name,rows,indices,path,neutral=False,flow=False):
    short=name=='clash'
    lens={} if short else json.loads((FILM/'lens.json').read_text())
    grade={} if neutral or short else read(FILM/'anime.csv')
    if not short and not neutral and set(lens)!=set(grade):
        raise ValueError('Lens and grade tables have different shot lists')
    plates={(p.take,p.first):i for i,p in enumerate(underpaintings(rows),1)}
    phases=[0.]*len(rows)
    if flow:
        from cadence import sample_map
        phases=[phase for a,b,phase in sample_map(rows)]
    with path.open('w',encoding='utf-8') as out:
        for row,index,phase in zip(rows,indices,phases,strict=True):
            values=cue(row,lens,grade,short)
            if len(values)!=20 or not np.isfinite(values).all():
                raise ValueError(f'Bad shader args at {row.number}')
            out.write(str(index)+' '+' '.join(f'{v:.8f}' for v in [*values,phase,plates.get(background(row),0)])+'\n')
