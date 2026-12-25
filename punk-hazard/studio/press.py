"""Compose the twelve- and twenty-four-page reading editions. Uses the original plates uncut.
The scene and radio timelines are intentionally independent of the book."""
import os, random, math
from pathlib import Path
from reportlab import rl_config
rl_config.useA85=0
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from book import R, folio, lines, speakers, links, dim
from chron import complete, combined, sequence, leaves
W,H=432,612
B=35
paper='#F7F4ED'
shadow='#E1DBD1'
navy='#102434'
night='#101D2B'
gray='#536065'
gold='#C6A16F'
ocean='#14637A'
brick='#A83A27'
ivory='#F7EED8'
azure='#95D4DF'
ember='#FFA17F'
PATH=R/'output/pdf/Whistle.pdf'
def fonts():
    apple=Path('/System/Library/Fonts')
    reg={
      'Song':('Supplemental/Songti.ttc',6),
      'Bold':('Supplemental/Songti.ttc',1),
      'Black':('Supplemental/Songti.ttc',0),
      'Grotesk':('STHeiti Light.ttc',1),
      'Small':('STHeiti Medium.ttc',1),
      'Bask':('Supplemental/Baskerville.ttc',0),
      'It':('Supplemental/Baskerville.ttc',2),
      'JP':('BIZ_UDMincho-regular.ttf',0),
    }
    folder=Path(os.environ.get('WHISTLE_FONT_DIR',R/'.work/type'))
    for key,(file,i) in reg.items():
        font=folder/(key+'.ttf')
        index=0
        if not font.is_file():
            font,index=apple/file,i
            if key=='JP':
                font=next(Path('/System/Library/AssetsV2').glob('com_apple_MobileAsset_Font*/*.asset/AssetData/BIZ_UDMincho-regular.ttf'),font)
        if not font.exists():
            raise RuntimeError(f'Provide {key}.ttf in WHISTLE_FONT_DIR (see README).')
        fm.registerFont(TTFont(key,str(font),subfontIndex=index))
def width(s,font,size,space=0):
    return fm.stringWidth(s,font,size)+max(0,len(s)-1)*space

class Reader:
    def __init__(self,target,long=False,screen=False):
        self.screen=screen
        self.collection=complete if long else folio
        self.lines=combined if long else lines
        self.sequence=sequence(self.collection)
        self.long=long
        self.total=24 if long else 12
        self.index='page'+str(self.total)
        self.c=c=canvas.Canvas(str(target),pagesize=(W,H),pageCompression=1,invariant=True,lang='zh-Hans')
        c.setTitle('第十日的汽笛 | 十日目の汽笛'+('　十日合订本' if long else ''))
        c.setCreator('庞克哈萨德 / 数字图文版')
        c.setAuthor('庞克哈萨德 · 非官方同人短篇')
        c.setSubject('青雉与赤犬的十日之战。'+('十幅彩色图版，十页双色漫画，' if long else '九幅彩色图版，')+'中日双语对白。')
        c.setKeywords('ONE PIECE, Punk Hazard, 青雉, 赤犬, 非官方同人图文')
        c.setViewerPreference('DisplayDocTitle','true')
        self.n=0
        self.events=[]
        self.images=[]
        self.spoken=[]
        self.black=False
    def sheet(self,dark=False):
        if self.n:self.c.showPage()
        self.n+=1
        self.black=dark
        self.canvasColor=night if dark else paper
        self.type=paper if dark else navy
        self.quiet='#BFCBCF' if dark else gray
        self.soft='#546370' if dark else '#D3CABC'
        self.warm=gold if dark else brick
        self.box(0,0,W,H,self.canvasColor)
        self.c.bookmarkPage('page'+str(self.n))
        if self.n==1:self.c.addOutlineEntry('第十日的汽笛','page1')
    def box(self,x,y,w,h,fill):
        self.c.setFillColor(HexColor(fill))
        self.c.rect(x,H-y-h,w,h,fill=1,stroke=0)
    def rule(self,x,y,to,ty,color=None,size=.5):
        c=self.c
        c.setStrokeColor(HexColor(color or self.soft))
        c.setLineWidth(size)
        c.line(x,H-y,to,H-ty)
    def text(self,x,y,t,size=11,font='Song',color=None,align='left',space=0):
        f=fm.getFont(font)
        missing={a for a in t if ord(a) not in f.face.charToGlyph}
        if missing:raise ValueError((font,missing))
        w=width(t,font,size,space)
        base=x-w*({'left':0,'right':1,'center':.5}[align])
        if base<-.1 or base+w>W+.1 or y>H or y<size*.75:raise ValueError(('bounds',self.n,t,base,w,y))
        c=self.c
        c.saveState()
        obj=c.beginText(base,H-y)
        obj.setFillColor(HexColor(color or self.type))
        obj.setFont(font,size)
        if space:obj.setCharSpace(space)
        obj.textOut(t)
        c.drawText(obj)
        c.restoreState()
        return w
    def center(self,y,t,size=10,font='Song',color=None,space=0):
        return self.text(W/2,y,t,size,font,color,'center',space)
    def ring(self,x,y,r):
        # Two opposed open chain links, compass points and a single rivet.
        c=self.c
        c.saveState()
        c.translate(x,H-y)
        c.scale(r/22,r/22)
        c.setFillColor(HexColor(navy))
        c.circle(0,0,22,stroke=0,fill=1)
        c.setStrokeColor(HexColor(ivory))
        c.setLineWidth(1.22)
        for i in range(4):
            c.line(0,19,0,15)
            c.rotate(90)
        c.rotate(45)
        for i,col in enumerate((ember,azure)):
            c.setLineWidth(1.55)
            c.roundRect(-4,-15.7,8,13.8,4,stroke=1,fill=0)
            c.setFillColor(HexColor(col))
            c.circle(-12,0,2.1,fill=1,stroke=0)
            c.rotate(180)
        c.setLineWidth(2.36)
        c.line(0,-6,0,6)
        c.restoreState()
    def plate(self,name,y,w=W,x=0):
        src='art/'+name+'.png'
        iw,ih=dim(src)
        h=w*ih/iw
        if y+h>H+.01 or x+w>W+.01:raise ValueError((name,y,h))
        embedded=str(R/src)
        if self.screen:
            # Embed JPEG streams for the portable PDF. Leave source plates, dimensions and print PDF intact.
            import io,subprocess
            embedded=io.BytesIO(subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',embedded,
                '-map','0:v:0','-frames:v','1','-c:v','mjpeg','-q:v','2','-pix_fmt','yuvj444p','-threads','1',
                '-f','image2pipe','pipe:1']))
        self.c.drawImage(ImageReader(embedded),x,H-y-h,w,h,mask=None,showBoundary=False)
        self.images.append(name)
        return y+h
    def top(self,label):
        self.text(B,27,'庞克哈萨德',8,'Small',self.quiet,space=.75)
        self.text(W-B,27,label,8,'Grotesk',self.quiet,'right',1)
        self.rule(B,37,W-B,37)
    def section(self,ch):
        key=folio[ch-1]['id'] if type(ch) is int else ch
        return self.collection[self.sequence[key]-1]
    def bookmark(self,ch):
        a=self.section(ch)
        self.c.bookmarkPage(a['id'])
        self.c.addOutlineEntry(a['title'],a['id'])
    def chapter(self,ch,y,book=True):
        a=self.section(ch)
        if book:self.bookmark(ch)
        i=self.sequence[a['id']]
        self.text(B-1,y+34,f'{i:02}',33,'Bask',self.warm)
        self.rule(B+45,y+4,B+45,y+38)
        self.text(B+57,y+11,a['day']+'　/　'+a['place'],8.75,'Grotesk',self.quiet,space=.61)
        self.text(B+56,y+36,a['title'],19.5,'Bold',space=.51)
        return y+55
    def foot(self,ch,rule=True):
        n=self.n
        if rule:self.rule(B,H-36,W-B,H-36)
        tag=self.section(ch)['title']
        label='第十日的汽笛'
        if n%2==0:
            self.text(B,H-17,f'{n:02}',11,'Bask',self.quiet)
            self.text(W-B,H-17,label,7.5,'Grotesk',self.quiet,'right',1.03)
        else:
            self.text(B,H-17,tag,7.5,'Grotesk',self.quiet,space=1)
            self.text(W-B,H-17,f'{n:02}',11,'Bask',self.quiet,'right')
        self.c.linkRect('目录',self.index,(B,5,W-B,34),relative=0,thickness=0)
    def wrap(self,text,size,w,font='Song',space=.11):
        n=len(text); k=0
        punct='、。，；：？！…）」〉】”’'
        while k<n:
            j=k+1
            while j<=n and width(text[k:j],font,size,space)<=w+.005:j+=1
            j-=1
            if 0<n-j<8:j-=8-(n-j)
            if j<n:
                for pos in range(j,max(k+8,j-9),-1):
                    if text[pos-1] in '。？！；，、' and text[pos] not in punct:
                        j=pos
                        break
            while j>k+1 and j<n and (text[j] in punct or text[j-1] in '「（『《“‘'):j-=1
            if j<n and text[j] in '的了':j-=2
            if j<n and text[j-1] in '一这那':j-=1
            if j<=k:raise ValueError((w,text))
            yield text[k:j]
            k=j
    def body(self,ch,y,start=0,end=None,size=11.4,leading=18.1,gap=7.7,talk=36.1,margin=B,limit=None):
        entries=self.section(ch)['copy'][start:end]
        top=y
        for x in entries:
            if x[0]=='@':
                self.say(x[1:],margin,y,W-2*margin)
                y+=talk
            else:
                self.events.append(x)
                assert x[0]!='＊'
                for row in self.wrap(x,size,W-2*margin):
                    self.text(margin,y+size,row,size,space=.11)
                    y+=leading
            y+=gap
        last=y-gap
        print('  p.%02d  %2d blocks  %.1f .. %.1f'%(self.n,len(entries),top,last))
        if limit and last>limit:raise ValueError(('overflow',self.n,last,limit))
        return last
    def say(self,key,x,top,w):
        self.events.append('@'+key)
        self.spoken.append(key)
        ja,zh=self.lines[key]
        cold=key.startswith('K')
        col=(azure if cold else ember) if self.black else (ocean if cold else brick)
        self.rule(x+.7,top+2.3,x+.7,top+29.5,col,1.3)
        self.text(x+9,top+12.1,speakers[key[0]],8.6,'Small',col,space=.34)
        start=x+39
        for row,hei,size,font,shade in [(zh,12.4,11.6,'Bold',self.type),(ja,28.25,9.12,'JP',self.quiet)]:
            rowW=self.text(start,top+hei,row,size,font,shade)
            if rowW>w-39:raise ValueError((row,rowW,w))
    def sea(self,y,tint,scale=1.):
        # Thin engraved contour lines. The small gaps open up toward the horizon.
        rng=random.Random(481+self.n)
        c=self.c
        c.saveState()
        for i in range(15):
            height=y+(i*1.04+i*i*.301)*scale
            c.setStrokeColor(HexColor(tint));c.setLineWidth(.28+i*.017)
            x=-13
            while x<W:
                x+=rng.uniform(1.,15.)
                reach=rng.uniform(5.,17.+6*i)
                p=c.beginPath()
                j=0
                while j<reach:
                    u=x+j
                    lift=.15+.19*i
                    v=math.cos((u-4*i)*.082)*.46+math.sin(u*.024+1.31*i)*.93+math.cos(u*.233+i)*.23
                    h=H-height+v*lift
                    if not j:p.moveTo(u,h)
                    else:p.lineTo(u,h)
                    j+=1.5
                if j:c.drawPath(p)
                x+=reach
        c.restoreState()
    def steam(self,x,y,f=1.):
        # The distant silhouette is drawn with vector strokes at its printed size.
        c=self.c
        c.saveState()
        c.translate(x,H-y)
        c.scale(f,f)
        c.setFillColor(HexColor(navy))
        c.setStrokeColor(HexColor(navy))
        p=c.beginPath()
        p.moveTo(-19,2.7);p.lineTo(19,3.5);p.lineTo(15,0);p.lineTo(-16,0);p.close()
        c.drawPath(p,fill=1,stroke=0)
        c.rect(-10,2.5,18,2.5,stroke=0,fill=1)
        c.rect(-8,4,9,2,stroke=0,fill=1)
        c.rect(-6,4.8,1.9,4.6,stroke=0,fill=1)
        c.rect(-2.5,4.8,1.9,4.6,stroke=0,fill=1)
        c.setLineWidth(.48)
        c.line(-12.5,2,-12.5,11)
        c.line(9,3,9,14)
        c.line(6,10,12,10)
        c.setLineWidth(.21)
        c.line(-19,2.8,-12.5,11);c.line(9,14,18.5,3.5)
        p=c.beginPath()
        p.moveTo(9,14);p.curveTo(4,11,-6,9.6,-12.5,11)
        c.drawPath(p,stroke=1)
        c.restoreState()
    def lead(self,key,t,tag):
        self.c.linkRect(key,tag,(B,H-t-5,W-B,H-t+11),relative=0,thickness=0)
    def finish(self):
        assert self.spoken==list(self.lines)
        assert self.events==[x for ch in self.collection for x in ch['copy']]
        assert len(set(self.images))==len(self.images)==(20 if self.long else 9)
        assert self.n==self.total
        self.c.save()

def comic(p,key):
    """One complete strip and its three-line coda."""
    p.sheet()
    a=p.section(key)
    p.bookmark(key)
    i=p.sequence[a['id']]
    p.text(B,30,f'{i:02}',17,'Bask',p.warm)
    p.rule(B+27,17,B+27,31)
    p.text(B+39,30,a['title'],13.9,'Bold',space=.82)
    p.text(W-B,28,a['day']+'　/　'+a['place'],8.8,'Grotesk',p.quiet,'right',.64)
    end=p.plate(a['art'],46,310,61)
    assert abs(end-511)<.5
    for j,v in enumerate(a['copy']):
        p.events.append(v)
        face='Bold' if key=='tracks' and j==1 else 'Song'
        shade=ocean if face=='Bold' else p.type
        assert p.center(531+j*17.55,v,11,face,shade,.12)<W-2*B
    p.foot(key)

def watermark(p,y):
    c=p.c
    c.saveState()
    c.translate(W/2,H-y)
    for i in range(4):
        r=10+10*i+4*i*i
        v=r*.125
        c.setLineWidth(.53-i*.082)
        c.setStrokeColor(HexColor(('#427786','#618E96','#83A2A7','#9AAFB1')[i]))
        for start,span in [(9+2*i,152-i),(178-2*i,119+4*i),(307,47-i)]:
            c.arc(-r,-v,r,v,start,span)
    c.setFillColor(HexColor(ocean))
    c.ellipse(-1.55,8.6,1.55,13.8,stroke=0,fill=1)
    c.restoreState()

def watch(p):
    key='watch'
    p.sheet()
    p.bookmark(key)
    p.plate(p.section(key)['art'],15,388,22)
    p.sheet()
    p.top('玻璃圆顶　/　拂晓前')
    y=p.chapter(key,63,False)
    y=p.body(key,y+10,0,2,size=11.7,leading=20,gap=10,limit=195)
    y=p.body(key,y+13,2,5,gap=7.5,talk=36.6,limit=330)
    y=p.body(key,y+13,5,7,size=11.7,leading=20,gap=6.2,limit=391)
    watermark(p,417)
    y=p.body(key,454,7,size=11.7,leading=20.5,gap=10.4,talk=37,limit=569)
    p.foot(key)

def brim(p):
    key='brim'
    p.sheet(True)
    p.top('管桥　/　日落')
    y=p.chapter(key,66)
    y=p.body(key,y+10,0,4,size=12,leading=21,gap=12,limit=297)
    y=p.body(key,y+17,4,6,talk=38,gap=10,limit=397)
    y=p.body(key,y+19,6,size=12,leading=21,gap=10,limit=487)
    p.rule(0,503,W,503,'#6A818C',.31)
    p.sea(505,'#445D6D',.62)
    p.foot(key)
    p.sheet(True)
    p.plate(p.section(key)['art'],15,388,22)

def full_picture(p,key):
    p.sheet(key in ('ninth','reversal'))
    p.plate(leaves['ink'][key]['art'],15,388,22)

def compose(target=PATH,long=False,screen=False):
    os.environ.setdefault('SOURCE_DATE_EPOCH','1797658200') # first printing, 2026-12-19
    fonts();target.parent.mkdir(parents=True,exist_ok=True)
    work=target.with_suffix('.pending.pdf')
    p=Reader(work,long,screen)
    # Cover
    p.sheet(True)
    p.text(22,27,'ONE PIECE',10.8,'Bask',ivory,space=1.75)
    p.text(W-22,27,'庞克哈萨德　/　非官方同人短篇',8.75,'Grotesk',ivory,'right',.45)
    p.plate('First-Clash' if long else 'The-Decision',46)
    p.sea(539,'#3B5966',.93)
    p.center(345,'十日目の汽笛',12,'JP',gold,5.)
    p.center(418,'第十日的汽笛',45,'Black',ivory,4.1)
    p.rule(64,458,170,458,'#55727B')
    p.rule(262,458,368,458,'#55727B')
    p.ring(W/2,458,15)
    p.center(511,'青雉   /   赤犬',15.5,'Bold',ivory,2.16)
    if long:p.center(589,'十日合订本',8.55,'Grotesk',ivory,3.9)
    else:p.center(589,'PUNK HAZARD',8.45,'Bask',ivory,2.7)
    p.c.linkRect('目录',p.index,(0,H-43,W,612),thickness=0)
    # The first two sections are a facing pair.
    p.sheet()
    if long:
        p.plate('The-Decision',15,310,61)
        y=p.chapter(1,203)
        p.body(1,y+4,size=11.44,leading=17.8,gap=6.7,talk=32.69,limit=569)
    else:
        p.top('库赞　/　萨卡斯基')
        y=p.chapter(1,62)
        y=p.body(1,y+9,size=12.1,leading=20.8,gap=14.2,talk=39.25,limit=560)
    p.foot(1)
    p.sheet()
    p.plate('The-Anchor',0)
    y=p.chapter(2,237)
    p.body(2,y+6,size=11.65,leading=18.7,gap=9.7,talk=34,limit=566)
    p.foot(2)
    if long:
        full_picture(p,'chain')
        comic(p,'coat')
        comic(p,'tracks')
    # Attack diptych. The callout belongs to the portrait above it.
    p.sheet()
    p.top('研究所　/　正午')
    y=p.chapter(3,57)
    y=p.body(3,y+2,end=3,size=11.35,leading=17.65,gap=5.5,limit=219)
    p.plate('Red-Meridian',234,183,30)
    p.plate('Blue-Meridian',234,183,219)
    p.say('S4',41,524,172)
    p.say('K5',230,524,174)
    p.foot(3)
    if long:full_picture(p,'inlet')
    p.sheet()
    p.top('第四日　/　研究所上空')
    p.body(3,80,5,6,size=12,leading=21,margin=47,limit=169)
    p.plate('Fault-Line',182)
    p.body(3,446,6,size=12,leading=21,margin=47,limit=545)
    p.foot(3)
    if long:
        comic(p,'stepping')
        comic(p,'blade')
        watch(p)
        brim(p)
    # Night. The two adversaries have closed the distance.
    p.sheet(True)
    p.plate('The-Ninth-Tide',0)
    y=p.chapter(4,233)
    p.body(4,y+1,size=11.3,leading=17.6,gap=7,talk=33,limit=566)
    p.foot(4)
    if long:full_picture(p,'ninth')
    p.sheet(True)
    p.plate('The-Return',21,380,26)
    # The final exchange faces the colour plate.
    p.sheet()
    p.top('第十日　/　系船柱')
    y=p.chapter(5,60)
    p.body(5,y+4,size=12,leading=20.8,gap=10.6,talk=38,limit=564)
    p.foot(5)
    if long:full_picture(p,'reversal')
    # End of the fight.
    p.sheet()
    p.plate('The-Last-Order',0)
    y=p.chapter(6,237)
    p.body(6,y+5,0,6,size=11.8,leading=18.75,gap=9.7,talk=35.5,limit=567)
    p.foot(6)
    # Let the one unspoken question have the whole sea.
    p.sheet()
    p.top('第十日　/　那艘船')
    p.body(6,110,6,7,size=11.6,margin=54)
    v=folio[5]['copy'][7]
    p.events.append(v)
    words=v[1:].split('，')
    p.center(205,words[0]+'，',17.6,'Bold',ocean,.82)
    p.center(240,words[1],17.6,'Bold',ocean,.82)
    p.steam(304,350,1.07)
    p.rule(0,351,W,351,'#ABB9BC',.39)
    p.sea(353,'#9BAEB2',1.05)
    p.body(6,503,8,9,size=11.6,margin=54)
    p.foot(6)
    p.sheet()
    y=p.chapter(7,28)
    p.body(7,y+3,0,4,size=11.5,leading=18.8,gap=8,talk=33.5,limit=255)
    p.plate('No-Return-Ticket',265)
    p.body(7,496,4,size=11.25,leading=17,gap=4.7,limit=566)
    p.foot(7)
    # Contents, provenance and selected sources. No network access needed to read.
    p.sheet(True)
    p.c.addOutlineEntry('目次与出处',p.index)
    p.text(B,52,'目次',21,'Bold',ivory,space=2.2)
    p.text(W-B,52,'第十日的汽笛',10,'Song',gold,'right',1.2)
    p.rule(B,67,W-B,67)
    pages=(2,3,5,6,7,10,11,12,14,16,19,21,23) if long else (2,3,4,6,8,9,11)
    assert len(pages)==len(p.collection)
    for j,(d,num) in enumerate(zip(p.collection,pages)):
        y=82+j*15.75 if long else 92+j*28.1
        p.text(B,y,f'{j+1:02}',11.2,'Bask',gold)
        p.text(B+33,y,d['title'],10.42 if long else 11.7,'Bold',paper,space=.58)
        p.text(W-76,y,d['day']+'　'+d['place'],8.6,'Grotesk',p.quiet,'right')
        p.text(W-B,y,f'{num:02}',12.7,'Bask',paper,'right')
        p.lead(d['id'],y,'page'+str(num))
    p.rule(B,284,W-B,284)
    p.text(B,321,'关于这十天',15,'Bold',ivory,space=1.2)
    t=341
    for item in [
       '原作《ONE PIECE》由尾田荣一郎创作。争夺元帅、十日决斗、冰火两岸，以及萨卡斯基获胜、库赞离开海军与失去左腿，均有原作背景。',
       '这篇非官方短篇想象了决斗的经过。船笛与锚链、每次出招、两人的想法和对白、海峡的形成与战后的离港，均属补写。'+('十幅彩画和十页漫画' if long else '九幅彩色插画')+'由生成式工具绘制。',
       '下列链接可核对原作背景。点击目录可跳转到对应章节，点击正文页码可返回此页。']:
        for row in p.wrap(item,9.63,W-2*B):
            p.text(B,t,row,9.63,'Song',paper,space=.11);t+=14.84
        t+=6
    assert t<495,t
    p.rule(B,479,W-B,479)
    entries=[('manga','漫画第 67 卷'),('tv','动画第 570 话'),('ship','奥哈拉往事'),('k','库赞资料'),
             ('s','萨卡斯基资料'),('ten','第 650 话导读'),('evac','奥哈拉事件整理'),('leg','库赞经历整理')]
    for i,(key,name) in enumerate(entries):
        x=B+[0,95,193,291][i%4]
        y=506+24.5*(i//4)
        w=p.text(x,y,name,8.89,'Grotesk',azure)
        p.rule(x,y+4,x+w,y+4,'#7D9B9E',.33)
        p.c.linkURL(links[key],(x,H-y-5,x+w,H-y+11),relative=0,thickness=0)
    p.ring(W/2,577,15)
    p.rule(116,577,185,577)
    p.rule(247,577,316,577)
    p.finish()
    work.replace(target)
    print(target.name,target.stat().st_size,'bytes',p.n,'pages')
if __name__=='__main__':
    compose()
    compose(PATH.with_name('TenDays.pdf'),True)
