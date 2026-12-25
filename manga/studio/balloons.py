"""Text plates on their own layer. All coordinates are in the print's 1024 x 1536 grid.
The artwork is never redrawn or rasterized by these routines. PDF lettering remains text.
"""
from math import sin,cos,atan2,pi,hypot
from html import escape
import json, re
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
def book():
    f=json.loads((BASE/'dialogue/book.json').read_text(encoding='utf-8'))
    return f['pages'],f['words']
def art(i):
    paths=list((BASE/'art').glob('%02d-*.png'%i))
    if i==22 and len(paths)==2: return BASE/"art"/"22-Strait.png"
    assert len(paths)==1,(i,paths)
    return paths[0]
# Optical centres, widths, heights, target point, type sizes, manual breaking for each line.
L={
'K1': (556,129,321,207,392,213,34,'喂，萨卡斯基。|奥哈拉|那艘船啊……'),
'S1': (880,992,239,201,739,913,34,'换到今天，|我照样|开炮。'),
'K2': (135,970,238,212,286,883,33,'啊啦啦。|我还什么都|没问呢。'),
'S2': (887,1390,223,158,926,1267,33,'那你想|问什么？'),
'K3': (628,525,309,232,563,729,34,'算了。海军啊，|果然不能|交到你手上。'),
'S3': (574,119,262,188,737,172,34,'连你脚下|的地一起|熔了！'),
'K4': (177,1172,285,197,33,1062,34,'这玩意儿，|一直通到|海里啊。'),
'K13':(218,284,317,201,0,0,45,'冰块·|两棘矛！'),
'S13':(197,1296,339,225,0,0,53,'大喷火！'),
'K14':(865,968,241,191,0,0,51,'冰球！'),
'S4':(761,483,430,283,0,0,52,'流星火山！'),
'K5':(229,817,382,228,0,0,49,'冰河时代！'),
'S14':(861,1194,267,207,0,0,55,'冥狗！'),
'K10':(187,146,334,243,383,238,33,'喂，萨卡斯基。|我眯一会儿。|换班了叫我啊。'),
'S10':(869,122,249,170,696,234,34,'早就轮到|你了。'),
'K11':(286,607,273,201,261,450,34,'以前，你都|会叫我|两遍的啊。'),
'S11':(902,1236,186,134,959,1090,36,'库赞。'),
'K12':(615,593,255,179,801,452,34,'啊啦啦。|你也会|打偏啊。'),
'S12':(851,1045,268,153,748,937,35,'打中了|还怎么戴？'),
'K6':(575,714,307,238,0,0,47,'冰块·|暴雉嘴！'),
'S5':(760,585,399,244,0,0,51,'犬啮红莲！'),
'S6':(139,156,230,223,290,255,33,'松手。|你的腿也要|烧掉了。'),
'K7':(887,688,236,210,712,697,33,'你才是。|脖子都要|冻住了。'),
'S7':(512,353,220,158,641,461,36,'够了。|你输了。'),
'K8':(163,738,264,184,229,551,34,'怎么不补上|最后一拳？'),
'S8':(777,1372,415,242,484,1460,34,'咱们来这儿，是为了|定下谁当元帅。|已经定了。'),
'S9':(887,649,227,158,766,515,35,'库赞。|船要开了。'),
'K9':(136,603,223,202,217,467,34,'啊。|我就不|上船了。')
}
# The square captions supply new information only where a scene needs it.
BOXES={
 1:[(22,31,32,'庞克哈萨德')],
 5:[(615,1431,32,'脚印是倒着的。')],
 8:[(309,35,31,'他的路只有一步长。')],
 9:[(60,444,32,'这次，他没退。')],
 11:[(762,1356,30,'旧食堂')],
 16:[(49,1165,31,'偏了半步。')],
 17:[(696,1462,30,'桥先松了手。')],
 18:[(45,54,30,'第一天的锚链。')],
 19:[(692,1416,30,'没人先松手。')],
 22:[(53,57,33,'离跳板还差半步。'),(619,1400,34,'他转过了身。')],
 23:[(45,49,30,'现在　新海军本部'),(690,1334,32,'换班了。')],
 24:[(27,292,31,'海的另一边。'),(548,1182,36,'第二声还没响。'),(593,1261,36,'库赞已经醒了。')]
}
MEMORY={'S15','S16','K15'}
def shape(key):
    x,y,w,h,a,b,size,body=L[key]
    tail=bool(a or b)
    # An open outline with a real pointer, rather than laying a triangle on top.
    angle=atan2((b-y)/h,(a-x)/w)
    pts=[]
    if tail:
        for j in range(101):
            t=angle+.116+(2*pi-.232)*j/100.
            dx,dy=cos(t),sin(t)
            p=.854
            ratio=1+.009*sin(5*t)+.004*cos(11*t)
            pts.append((x+w/2*ratio*dx*abs(dx+1.e-13)**(p-1),y+h/2*ratio*dy*abs(dy+1.e-13)**(p-1)))
        pts.append((a,b))
    else:
        for j in range(50):
            t=j*2*pi/50+.033*sin(j*1.313)
            v=1.+.082*sin(j*7.32) if j%2==0 else .799+.016*sin(j*2.7)
            pts.append((x+w/2*v*cos(t),y+h/2*v*sin(t)))
    if key in MEMORY:
        pts=[(x+w*u/2,y+h*v/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        tail=True
    q=body.split('|')
    lines=[(x,y+(i-(len(q)-1)*.5)*size*1.28,size,z) for i,z in enumerate(q)]
    return pts,lines,tail
def bx(num):
    for x,y,sz,label in BOXES.get(num,[]):
        w=sz*(len(label)+1.4);h=sz*1.97
        assert x+w<=1024 and y+h<=1536,(num,x+w,y+h)
        yield x,y,w,h,x+w/2,y+h/2,sz,label
def svg(page):
    p=['<svg viewBox="0 0 1024 1536" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" class="ink">']
    def label(x,y,z,t,st=False):
        attr=' class="cry"' if st else ''
        p.append(f'<text x="{x:.2f}" y="{y+z*.35:.2f}" font-size="{z}" text-anchor="middle"{attr}>{escape(t)}</text>')
    for k in page['lines']:
        pts,lines,tail=shape(k)
        poly=' '.join(f'{u:.2f},{v:.2f}' for u,v in pts)
        sw=3.8 if tail else 4.8
        p.append(f'<polygon points="{poly}" stroke-width="{sw}" stroke-linejoin="round"/>')
        for xx,yy,z,t in lines:label(xx,yy,z,t,not tail)
    for x,y,w,h,tx,ty,sz,d in bx(page['no']):
        p.append(f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h:.2f}" stroke-width="3"/>')
        label(tx,ty,sz,d)
    return ''.join(p)+'</svg>'
def check():
    pages,words=book()
    assert set(words)==set(L)
    for k,v in L.items():
        assert v[-1].replace('|','')==words[k]['zh'],(k,words[k],v)
        for x,y in shape(k)[0]:
            assert 0<=x<1024 and 0<=y<1536,(k,x,y)
    for p in pages:svg(p)
    print(len(pages),'pages |',len(words),'lines |',sum(len(z) for z in BOXES.values()),'boxes')
if __name__=='__main__':check()
