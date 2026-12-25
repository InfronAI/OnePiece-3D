"""Editable lines, captions and manual page sequence for Half a Step."""
from base import HERE, ROOT, OUT
from voices import CUES, CUTS
from listening import mark
from listening_extra import long_reading
from chron import speakers
from after import LENGTH
import csv,json

# Each page has an independent stretch of the soundtrack the reader can choose to hear.
# No audio time/metadata drives a change of illustration.
SECTIONS=[
 (0,'第一日','旧港','军舰退出港湾。甲板上的人还在挥手，岸上的人已经放下了手。','K1 S1 K2 S2'),
 (14.8,'第一日','半步','萨卡斯基的脚跟一抬，库赞就知道他要往哪儿出拳。他只退了半步。','K3'),
 (23.88,'第一日','锚链','先是鞋底一凉。萨卡斯基腾起脚，海面下的木桩替他挨了这一下。','S3 K4'),
 (34.87,'第二日','空袖','三根冰棱挂在袖口，一根也没断。库赞明白了。里头没人。','K13 S13'),
 (44.4,'第三日','脚印','鞋跟朝着海，雪却堆在脚尖后头。这一路，库赞都是倒着走的。','K14'),
 (52.9,'第四日','脱帽','帽子离开头顶的时候，第一批岩浆已经飞到了云层上。','S4'),
 (60.68,'第四日','指尖','两根手指点进水里。浪尖刚要卷过来，就停在了天上。','K5'),
 (69.7,'第五日','落脚','海里长出一条路。前脚落下，后脚踩过的那块岩石就沉了。',''),
 (76.07,'第五日','正中','库赞这一次没退。两人的拳头抵在一起。海面被压下去一圈。',''),
 (80.2,'第六日','背面','冰刀带着叶脉裂开了。库赞在一块碎冰里，看见了身后那只拳头。','S14'),
 (85.46,'第六日','天窗','库赞抓住横梁，借势荡了过去。两个人几乎同时低头。',''),
 (91.7,'第七日','换班','食堂的屋顶漏了。第五滴水落进碗里，墙那边才有了动静。','K10 S10 K11 S11'),
 (119.7,'第八日','差了半尺','四天前飞出去的那顶帽子。冰墙烧穿了一个洞，离帽檐正好半尺。','K12 S12'),
 (133.7,'第九夜','一片羽毛','一滴水从指尖甩出去，拉成一片冰羽。翼尖在海面划出一道白线。','K6'),
 (142.17,'第九夜','红莲','鞋底只踩着一寸宽的栏杆。第一颗铆钉松了。','S5'),
 (144.31,'第九夜','折翼','库赞两指一拧。冰雉偏了半步，从熔岩下方翻上来，合起双翼。',''),
 (146.15,'第九夜','借力','萨卡斯基反手扣住栏杆。库赞手一撑，翻到对岸。最后一截桥落进海里。',''),
 (151.82,'第十日','回路','又是那条锚链。这回，萨卡斯基先把链环拧了半圈。水底的气泡追着库赞的左脚跑。',''),
 (156.54,'第十日','松手','热气漫过裤脚。冰攀到领口。谁都没松手。','S6 K7'),
 (167.2,'第十日','停在这里','烟囱倒了。那只拳头停了下来。','S7 K8 S8'),
 (185.74,'第十日','汽笛','那艘船又回来了。库赞弯下腰，给自己做了一条冰腿。','S9 K9'),
 (199.95,'第十日','离岸','离跳板只差半步。库赞转过身，朝另一头走了。',''),
 (210.38,'现在','空椅子','新海军本部。天快亮了。萨卡斯基签完最后一份公文，顺手在桌边敲了两下。',''),
 (220.18,'现在','第二声','海的另一边，缆绳上的木滑轮碰了一下桅杆。第二声还没响，库赞已经醒了。','')]
def transcript():
    prev,_=long_reading()
    spoken={k:(a,b,zh,jp) for a,b,k,zh,jp in prev if k}
    for k,begin,end,t,lv,p,rv,dec,jp,zh in CUES:
        spoken[k]=(t,round(t+end-begin,3),zh,jp)
    def d(k):return (*spoken[k][:2],k,*spoken[k][2:])
    def f(a,b,zh,ja):return (a,b,'',zh,ja)
    a=[prev[0]]+[d(x) for x in 'K1 S1 K2 S2 K3'.split()]
    a.extend([
      f(21.63,23.86,'库赞后仰，指尖擦过锚链。','クザンは身を反らし、指先で鎖に触れる。'),
      d('S3'),prev[8],d('K4'),
      f(32.12,34.84,'水下的木桩被扯断了。','水の中で、杭が折れる。'),
      d('K13'),
      f(36.74,39.47,'第二日。冰棱挂在空荡荡的袖口。','二日目。袖につらら。上着の中は空っぽだ。'),
      d('S13'),
      f(41,43.93,'萨卡斯基贴着地面滑了过来。','サカズキが地を滑るように迫る。'),
      prev[14],prev[15],
      f(49.61,50.51,'头顶上！','頭上だ！'),d('K14'),
      f(51.68,52.82,'脚印冻在了冰里。','足跡が氷に閉じ込められた。'),
      prev[17],d('S4'),
      f(58.02,60.76,'军帽被掀飞。火弹钻入云层。','帽子が飛び、火の玉が雲を突き抜ける。'),
      d('K5'),
      f(62.49,65.78,'两根手指冻住了整片浪头。','二本の指が、波を丸ごと凍らせる。'),prev[22],prev[23],prev[24],
      f(76.2,79.79,'拳头相抵。巨浪从两人脚下翻开。','拳と拳。二人の足元から、大波が広がる。'),
      f(80.31,82.97,'第六日。树叶在一口气里冻成冰刀。','六日目。ひと息で木の葉が氷の刃になる。'),
      f(83.02,83.96,'断面里，另一只拳。','断面に、もう一つの拳。'),d('S14'),
      f(85.55,88.18,'库赞攀住横梁。玻璃在脚下开裂。','クザンが梁につかまる。足元でガラスが割れる。'),prev[29],
      *prev[30:37],
      f(116.34,119.12,'库赞又竖起一根手指。还欠一声。','クザンがもう一本、指を立てた。あと一回。'),
      *prev[38:44],d('K6'),prev[45],d('S5'),
      f(144.4,146.09,'冰雉合拢双翼，兜住岩浆。','氷の雉が翼でマグマを包み込む。'),
      f(146.16,148.47,'一枚铆钉弹了出去。','リベットが一本、弾け飛ぶ。'),
      f(148.52,151.76,'两人借力翻开。桥面折进浪里。','二人が身を翻す。橋が折れ、波に沈んだ。'),
      *prev[49:55],
      f(170.71,173.48,'赤犬的拳头停在半空。','赤犬の拳が宙で止まる。'),
      *prev[56:66],
      f(210.58,213.19,'现在。新海军本部，天快亮了。','現在。新しい海軍本部。夜が明ける。'),
      f(213.24,216.21,'萨卡斯基签完最后一份公文。','サカズキが最後の書類に署名する。'),
      f(216.46,219.19,'换班了。他顺手敲了两下。','交代の時刻。いつものように、二度たたく。'),
      f(219.24,220.14,'对面是空的。','向かいは空席だ。'),
      f(220.24,223.6,'海的另一边。木滑轮敲在桅杆上。','海の向こう。滑車がマストに一度ぶつかる。'),
      f(223.78,226.79,'第二声还没响，库赞已经醒了。','二度目を待たずに、クザンは目を覚ましていた。'),
      f(227.42,230.82,'他站起身，拍了拍雪。','立ち上がって、雪を払う。'),
      f(231.1,234.67,'起风了。','風が出てきた。')])
    assert [v[2] for v in a if v[2]]==[k for *_,sp in SECTIONS for k in sp.split()]
    for i,z in enumerate(a):
        assert 0<=z[0]<z[1]<=LENGTH
        if i:assert z[0]>=a[i-1][1],(a[i-1],z)
    return a

def ledger():
    a=transcript()
    p=HERE/'dialogue';p.mkdir(exist_ok=True)
    ref={k:[l,r] for k,l,r,*_ in CUES}
    words={k:dict(who=speakers[k[0]],zh=zh,ja=ja,start=t,end=b,source='参考片喊招' if k in ref else '合成试配') for t,b,k,zh,ja in a if k}
    pages=[dict(no=i+1,day=day,title=title,note=note,lines=ids.split(),a=t,b=SECTIONS[i+1][0] if i+1<len(SECTIONS) else LENGTH) for i,(t,day,title,note,ids) in enumerate(SECTIONS)]
    for q in pages:
        for k in q['lines']:
            assert q['a']<=words[k]['start']<words[k]['end']<=q['b'],k
    (p/'book.json').write_text(json.dumps(dict(words=words,pages=pages),indent=1,ensure_ascii=False)+'\n')
    (p/'transcript.json').write_text(json.dumps(a,indent=1,ensure_ascii=False)+'\n')
    with (p/'HalfStep.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        tab=csv.writer(fp)
        tab.writerow(('编号','角色','日语','中文','起点','终点','本版声源','参考片起点','参考片终点'))
        for t,b,k,zh,ja in a:
            if not k:continue
            tab.writerow((k,words[k]['who'],ja,zh,mark(t).replace(',','.'),mark(b).replace(',','.'),words[k]['source'],*ref.get(k,['',''])))
    def srt(rows,key='JP'):
        for mode in ('zh','ja','both'):
            lines=[]
            for i,(t,b,k,zh,ja) in enumerate(rows,1):
                role=speakers[k[0]]+'　' if k else ''
                txt={'zh':role+zh,'ja':('クザン　' if k[0:1]=='K' else 'サカズキ　' if k else '')+ja,'both':role+zh+'\n'+ja}
                lines.append(str(i)+'\n'+mark(t)+' --> '+mark(b)+'\n'+txt[mode]+'\n')
            (p/('HalfStep_'+key+'.'+mode+'.srt')).write_text('\n'.join(lines),encoding='utf-8-sig')
    srt(a)
    edit=[];t0=0.
    for l,r in CUTS:
        edit+=[(t-l+t0,b-l+t0,k,zh,ja) for t,b,k,zh,ja in a if k in ref and l<=t<r]
        t0+=r-l-.23
    assert len(edit)==8 and edit[-1][1]<t0+.23
    srt(edit,'Action')
    print(len(a),'cues',len(words),'lines',len(ref),'source takes',len(pages),'chapters')
    return pages,words
if __name__=='__main__':ledger()
