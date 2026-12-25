"""Reading edition. The drawings stay intact. Type, balloons and links are live PDF objects."""
from pathlib import Path
import sys, os, math
from reportlab import rl_config
rl_config.useA85=0
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from balloons import BASE,book,art,shape,bx,check
from reportlab.lib.utils import ImageReader
P,W=book()
COLOR='#121414'; RED='#BD3926'; BLUE='#155B6A'; ASH='#626463'
SHEET='#FAF8F1'; EDGE='#B6B2A4'
A,B=456,716
SITE='https://one-piece.com/character/'
ROOT=BASE.parent
PATH=BASE/'output/pdf/HalfStep.pdf'
PROOF=BASE/'tmp/pdfs'
WEB=BASE/'press/web'
def typefaces():
    sysfonts=Path('/System/Library/Fonts')
    library=Path(os.environ.get('HALFSTEP_FONTS',BASE/'press/fonts'))
    for label,(f,i) in {
     'S':('Supplemental/Songti.ttc',6),'SB':('Supplemental/Songti.ttc',1),'SX':('Supplemental/Songti.ttc',0),
     'H':('STHeiti Light.ttc',1),'HB':('STHeiti Medium.ttc',1),'B':('Supplemental/Baskerville.ttc',0),
     'I':('Supplemental/Baskerville.ttc',2),'J':('BIZ_UDMincho-regular.ttf',0)}.items():
        if (library/(label+'.ttf')).is_file():font=library/(label+'.ttf');i=0
        else:
            font=sysfonts/f
            if label=='J':font=next(Path('/System/Library/AssetsV2').glob('com_apple_MobileAsset_Font*/*.asset/AssetData/BIZ_UDMincho-regular.ttf'),font)
        fm.registerFont(TTFont(label,str(font),subfontIndex=i))
def stamp(t):
    i=int(t)
    return f'{i//60:02d}′{i%60:02d}″'
def put(c,x,y,txt,font='H',size=11,color=COLOR,align='left',tracking=0):
    width=fm.stringWidth(txt,font,size)+max(0,len(txt)-1)*tracking
    x=x if align=='left' else x-width/2 if align=='mid' else x-width
    assert x>=-.05 and x+width<A+.1,(txt,x,width)
    c.setFillColor(HexColor(color))
    z=c.beginText(x,B-y);z.setFont(font,size);z.setCharSpace(tracking);z.textOut(txt);z.setCharSpace(0);c.drawText(z)
    return width
def rule(c,x,y,X,Y,ink=EDGE,h=.45):
    c.setStrokeColor(HexColor(ink));c.setLineWidth(h);c.line(x,B-y,X,B-Y)
def block(c,x,y,w,h,ink):
    c.setFillColor(HexColor(ink));c.rect(x,B-y-h,w,h,0,1)
def mark(c,t,name):
    c.bookmarkPage(t)
    c.addOutlineEntry(name,t,level=0,closed=False)
def url(c,x,y,w,h,u):
    c.linkURL(u,(x,B-y-h,x+w,B-y),relative=0,thickness=0)
def web_art(i):return WEB/(art(i).stem+'.jpg')
def picture(c,i,x,y,w,h,fast=True):
    img=web_art(i) if fast else art(i)
    c.drawImage(str(img),x,B-h-y,w,h,mask='auto')
def typeset(c,p,x,y,w):
    ratio=w/1024
    c.saveState()
    c.translate(x,B-y);c.scale(ratio,ratio)
    c.setFillColorRGB(1,1,1);c.setStrokeColorRGB(.025,.025,.025)
    c.setLineJoin(1)
    def word(tx,ty,size,label,font):
        c.saveState()
        c.setFillColorRGB(.025,.025,.025)
        c.setFont(font,size)
        c.drawCentredString(tx,-ty-size*.35,label)
        c.restoreState()
    for key in p['lines']:
        pts,lines,tail=shape(key)
        path=c.beginPath();path.moveTo(pts[0][0],-pts[0][1])
        for u,v in pts[1:]:path.lineTo(u,-v)
        path.close()
        c.setLineWidth(3.8 if tail else 4.8);c.drawPath(path,fill=1,stroke=1)
        for u,v,size,d in lines:word(u,v,size,d,'HB' if tail else 'SX')
    for l,t,w,h,u,v,s,d in bx(p['no']):
        c.setLineWidth(3);c.rect(l,-t-h,w,h,1,1);word(u,v,s,d,'SB')
    c.restoreState()
def recto(c,p,fast=True):
    n=p['no'];tag=f'p{n:02}'
    mark(c,tag,f"{n:02}   {p['day']}　{p['title']}")
    block(c,0,0,A,B,'#FFFEFB')
    # Plate headers borrow just a little colour from the jacket.
    ink=BLUE if n in (2,3,5,7,9,10,12,14,16,19,21,24) else RED
    block(c,12,11.8,4,11,ink)
    put(c,23,21.8,p['day'],'SB',12,ink,tracking=1.5)
    put(c,83,21.7,p['title'],'SX',12.6,COLOR,tracking=1)
    put(c,441,21.4,'庞克哈萨德    /    半步','H',9.2,ASH,'right',.95)
    x=12;y=31.5;w=A-2*x
    picture(c,n,x,y,w,1.5*w,fast)
    typeset(c,p,x,y,w)
    n0='目录'
    put(c,14,703,n0,'H',8.9,ASH,tracking=1.1)
    c.linkRect('回到目录','contents',(10,5,49,32),relative=0,thickness=0)
    # The only scene text is inside the panel. A folio quietly marks each turn.
    put(c,A/2,704,f'{n:02}','B',15,COLOR,'mid',.72)
    rule(c,185,699,205,699,ink,.53);rule(c,251,699,271,699,ink,.53)
    put(c,442,703,stamp(p['a']),'H',9.4,ASH,'right',.2)
    c.showPage()
def proof(c):
    for p in P:recto(c,p,True)
    c.bookmarkPage('contents')
    put(c,25,42,'整册核对','S')
    c.showPage()
def cover(c,archives=False):
    mark(c,'cover','半步')
    picture(c,0,0,0,A,684,False)
    block(c,0,684,A,32,COLOR)
    put(c,17,704,'庞克哈萨德','SB',12,'#FFFEFB',tracking=3.3)
    put(c,441,704,'原句版    /    非官方同人志' if archives else '冰与火的十日    /    非官方同人志','H',9.5,'#F8F5E9','right',.24)
    c.showPage()
def contents(c,archives=False):
    mark(c,'contents','目录')
    block(c,0,0,A,B,SHEET);pad=31
    put(c,pad,39,'庞克哈萨德　·　同人短篇','H',10,ASH,tracking=1.75)
    put(c,425,39,'PUNK  HAZARD','B',10.5,ASH,'right',1.65)
    rule(c,pad,52,425,52,COLOR,.8)
    put(c,25,128,'半步','SX',68,COLOR,tracking=3.2)
    put(c,424,105,'十天前，船上为两个人留了位置。','SB',13,COLOR,'right',.4)
    put(c,424,128,'十天后，船回来了。','SB',13,COLOR,'right',.4)
    put(c,pad,195,'目  录','SX',16)
    put(c,424,195,'分格从右往左读　·　点篇名跳页','H',9.5,ASH,'right')
    rule(c,pad,207,425,207,COLOR,.85)
    for i,p in enumerate(P):
        x=pad+(i//12)*210
        y=234+(i%12)*30
        num=p['no'];ink=RED if num<=12 else BLUE
        put(c,x,y,f'{num:02}','B',12.5,ink)
        put(c,x+25,y-.7,p['day'],'H',9.2,ASH)
        put(c,x+71,y,p['title'],'SB',11.9)
        put(c,x+182,y-.45,stamp(p['a']),'H',8.8,ASH,'right')
        rule(c,x,y+10,x+182,y+10,EDGE,.32)
        c.linkRect(p['title'],f'p{num:02}',(x,B-y-9,x+184,B-y+17),relative=0,thickness=0)
    put(c,pad,624,'画外','SX',15)
    for i,(title,path) in enumerate([('两人的现在','portraits'),('原句的出处' if archives else '八句喊招与录音来源','colophon')]):
        x=102+i*163
        put(c,x,622,title,'H',10,COLOR,tracking=.5)
        rule(c,x,628,x+109,628,BLUE,.55)
        c.linkRect(title,path,(x,B-630,x+117,B-606),relative=0,thickness=0)
    rule(c,pad,652,425,652,COLOR,.65)
    put(c,pad,677,'每页右下角标着对应段落在广播剧里的起点。全剧长 3 分 56 秒。','H',10,ASH)
    c.showPage()

def cast(c):
    mark(c,'portraits','画后　此刻的两人')
    put(c,28,37,'人 物 设 定','H',10.6,ASH,tracking=1.5)
    put(c,427,37,'ONE PIECE.com','B',12,COLOR,'right',.8)
    rule(c,28,50,428,50,COLOR,.76)
    put(c,25,105,'此刻的两人','SX',39)
    put(c,28,139,'库赞戴上了圆眼镜。萨卡斯基换了白西装。','S',12.4,COLOR,tracking=.6)
    cols=[('kuzan','kuzan-img.jpg','库赞','青雉','クザン',BLUE,'针织帽、圆镜和下巴上的短须。','冰藏在左边的长靴里。'),
          ('Sakazuki','Sakazuki-Sakazuki_main_egghead.png','萨卡斯基','赤犬','サカズキ',RED,'黑手套、白色西服和旧军帽。','右脸的伤留到了今天。')]
    for j,(slug,f,name,title,ja,ink,a,b) in enumerate(cols):
        x=28+j*208;w=192
        base=BASE/'art/cast'
        block(c,x,164,w,2.25,ink)
        put(c,x,193,title,'HB',12,ink,tracking=1)
        put(c,x+w,193,ja,'J',10.5,ASH,'right')
        # Original art has wide transparent/white margins. Clip only those margins
        # on the PDF surface to let both full-height figures breathe.
        drawsize=276;drawh=drawsize*998/1200
        c.saveState()
        rect=c.beginPath();rect.rect(x-6,B-448,w+12,248);c.clipPath(rect,stroke=0)
        img=ImageReader(str(base/f))
        c.drawImage(img,x+(w-drawsize)*.5,B-211-drawh,drawsize,drawh,mask='auto')
        c.restoreState()
        rule(c,x,452,x+w,452)
        c.drawImage(str(base/(slug+'-face.jpg')),x,B-537,71,71)
        put(c,x+83,494,name,'SX',20,COLOR)
        put(c,x+83,517,'正文　'+str(24-j)+' 页','H',9.8,ASH)
        put(c,x,566,a,'S',11.2)
        put(c,x,584,b,'S',11.2)
        put(c,x,620,'ONE PIECE.com  /  '+slug,'B',10.7,ink)
        rule(c,x,625,x+w-32,625,ink,.42)
        url(c,x,177,w,454,SITE+slug+'/')
    rule(c,28,653,428,653,COLOR,.7)
    put(c,28,675,'本页全身图与头像来自 ONE PIECE.com 角色资料页。点击人物可查看原出处。','H',9,ASH)
    put(c,28,692,'© 尾田栄一郎／集英社・フジテレビ・東映アニメーション','J',8.8,ASH)
    c.showPage()

def colophon(c):
    mark(c,'colophon','录音说明与出处')
    block(c,0,0,A,B,SHEET)
    put(c,28,37,'收 录 手 记','H',10.5,ASH,tracking=1.5)
    put(c,427,37,'03′56″','H',12,COLOR,'right',.6)
    rule(c,28,50,427,50,COLOR,.76)
    put(c,25,106,'八声喊招','SX',39)
    put(c,28,144,'船越开越远，岛上有些声音却能传到另一头。','S',13,tracking=.56)
    for x,t in ((29,'剧中'),(95,'人物'),(152,'招式'),(262,'日语')):
        put(c,x,187,t,'HB',10,ASH,tracking=.5)
    rule(c,28,198,427,198,COLOR,.65)
    hits=[row for row in W.values() if row['source']=='参考片喊招']
    for i,d in enumerate(hits):
        t=222+i*29;ink=BLUE if d['who']=='青雉' else RED
        put(c,28,t,stamp(d['start']),'H',10,COLOR)
        put(c,95,t,d['who'],'HB',10.5,ink)
        put(c,152,t,d['zh'].rstrip('！'),'SB',12,COLOR)
        ja=d['ja'].rstrip('！')
        put(c,262,t,ja,'J',min(10.4,158/max(1,len(ja))))
        rule(c,28,t+10,427,t+10,EDGE,.36)
    put(c,28,471,'声音从哪里来','SX',16)
    rows=[
    '八句日语喊招取自参考短片，经过人声分离、剪辑和空间混音。未能核实',
    '这些片段的配音者。其余二十句剧情对白为合成试配，未克隆声优声线。',
    '钢琴、大提琴和竖琴在尾声中接续汽笛的旋律。音效与乐谱为本篇制作。']
    for j,t in enumerate(rows):put(c,28,497+18*j,t,'S',11.35)
    put(c,28,570,'参考片　哔哩哔哩　BV1MBmdzrEgv','H',10.1,BLUE)
    url(c,28,555,183,20,'https://www.bilibili.com/video/BV1MBmdzrEgv/')
    put(c,263,570,'音色　VSCO 2 Community Edition','H',9.9,BLUE)
    url(c,261,555,164,20,'https://versilian-studios.com/vsco-community/')
    rule(c,28,598,427,598,COLOR,.68)
    put(c,28,623,'关于本篇','SX',14)
    put(c,28,647,'《半步》是对十日之战的非官方补写。分镜、细节和对白为同人创作。','S',11.5)
    put(c,28,666,'封面与正文为 AI 生成的静态画稿。角色及原作归各自权利人所有。','S',11.5)
    put(c,28,689,'返回目录','H',9.45,BLUE)
    c.linkRect('目录','contents',(23,17,106,42),relative=0,thickness=0)
    c.showPage()
def edition(fast=False):
    typefaces();check();PATH.parent.mkdir(parents=True,exist_ok=True)
    PROOF.mkdir(parents=True,exist_ok=True)
    dest=PROOF/'galley.pdf' if fast else PATH
    c=canvas.Canvas(str(dest),pagesize=(A,B),pageCompression=1,invariant=1)
    c.setTitle('半步｜庞克哈萨德的十日')
    c.setAuthor('庞克哈萨德 · 非官方同人志')
    c.setSubject('青雉与赤犬 · 中文静态漫画，附日语广播剧收录说明')
    cover(c);contents(c)
    for p in P:recto(c,p,fast)
    cast(c);colophon(c)
    c.save()
    print(dest,dest.stat().st_size)
if __name__=='__main__':edition('--proof' in sys.argv)
