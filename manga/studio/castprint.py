"""Complementary print edition for the recut archival-voice reading."""
import sys
import volume as v
from volume import put,mark,rule,block,url,SHEET,RED,BLUE,COLOR,ASH,EDGE
import radiotext as radio
import balloons as bl
from castbook import CREDITS
from reportlab.pdfgen import canvas
PDF=bl.BASE/'output/pdf/HalfStep_Cast.pdf'
def colophon(c,w):
    mark(c,'colophon','录音　原句的出处')
    block(c,0,0,v.A,v.B,SHEET)
    put(c,28,38,'录 音 手 记','H',10.5,ASH,tracking=1.66)
    put(c,427,38,'03′56″','B',13,COLOR,'right',1.)
    rule(c,28,50,428,50,COLOR,.8)
    put(c,24,107,'一句话，隔着海。','SX',37)
    put(c,28,141,'同一句「库赞」，落在离港的汽笛之前，就成了挽留。','SB',12.4,COLOR,tracking=.3)
    put(c,28,171,'原句版收录了两期综艺、四段动画和参考片中的短句。每段对白保留原来的','S',11.0)
    put(c,28,189,'语速和音高。音乐、拟音和回声重新制作。点下表的出处，可访问收录来源。','S',11.0)
    for x,t in ((28,'收录来源'),(312,'首次出现'),(401,'句数')):
        put(c,x,231,t,'HB',10.1,ASH)
    rule(c,28,241,428,241,COLOR,.72)
    names={1:'综艺　三大将的深夜电台　2020 年 9 月',4:'综艺　三大将的深夜电台　2021 年 1 月',
       0:'参考片　冰与火的交锋',7:'动画　卡普与库赞的交锋',10:'动画　顶上战争，赤犬的训话',
       12:'动画　青雉与斯摩格',13:'动画　库赞与黑胡子一行'}
    groups={i:[] for i in CREDITS}
    for row in w.values():groups[row['origin']].append(row['start'])
    for j,i in enumerate(sorted(groups,key=lambda m:min(groups[m]))):
        t=263+j*32
        put(c,28,t,names[i],'SB',11.6,RED if i==0 else BLUE)
        put(c,312,t,v.stamp(min(groups[i])),'H',10.4)
        put(c,421,t,str(len(groups[i])),'B',13,COLOR,'right')
        rule(c,28,t+10,428,t+10,EDGE,.36)
        url(c,28,t-16,398,24,CREDITS[i][2])
    put(c,28,505,'谁的声音','SX',16)
    copy=[
        '动画中，子安武人为库赞配音，立木文彦为萨卡斯基配音。两位在节目中也',
        '以角色身份对谈。这里的二十三句对白剪自既有演出，并非为本作新录。',
        '参考片中的八句喊招没有可核实的声优署名。本版未合成或克隆人声。']
    for j,line in enumerate(copy):put(c,28,533+j*19,line,'S',11.12)
    rule(c,28,593,428,593,COLOR,.62)
    put(c,28,619,'《半步》是非官方同人短篇。不同场合的台词在本篇中重新编排。','S',11.3)
    put(c,28,639,'封面与正文为 AI 生成的静态画稿。原作、角色与录音归各自权利人所有。','S',11.3)
    put(c,28,677,'返回目录','H',9.6,BLUE)
    c.linkRect('目录','contents',(23,25,100,55),relative=0,thickness=0)
    put(c,428,677,'音色采样　VSCO 2 Community Edition','H',9.35,BLUE,'right')
    url(c,234,660,194,26,'https://versilian-studios.com/vsco-community/')
    c.showPage()
def edition(fast=False):
    v.typefaces()
    v.PROOF.mkdir(parents=True,exist_ok=True)
    PDF.parent.mkdir(parents=True,exist_ok=True)
    dest=v.PROOF/'cast-check.pdf' if fast else PDF
    pages,words=radio.book()
    with radio.plates():
        c=canvas.Canvas(str(dest),pagesize=(v.A,v.B),pageCompression=1,invariant=1)
        c.setTitle('半步 · 原句版｜庞克哈萨德的十日')
        c.setAuthor('庞克哈萨德 · 非官方同人志')
        c.setSubject('青雉与赤犬 · 中文静态漫画，附原句剪辑来源')
        v.cover(c,archives=True);v.contents(c,archives=True)
        for p in pages:v.recto(c,p,fast)
        v.cast(c);colophon(c,words);c.save()
    print(dest.name,dest.stat().st_size)
if __name__=='__main__':edition('--proof' in sys.argv)
