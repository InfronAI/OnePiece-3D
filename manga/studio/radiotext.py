"""A second, separately lettered script, keyed to the archival audio edit."""
from pathlib import Path
from contextlib import contextmanager
from copy import deepcopy
from castbook import CREDITS,FOREIGN,EXCERPTS
import balloons as bl
from vertical import COLUMNS,CAPTIONS
import csv,json
DEST=bl.BASE/'dialogue'
# Speech placement on the print sheet. JP columns follow their natural breaks.
PLACES={
 'K1':(539,115,239,155,390,201,42,'喂，|赤犬。','おい、|赤犬。'),
 'S1':(885,990,193,153,752,926,45,'嗯？','うん？'),
 'K2':(134,956,238,225,273,889,34,'那，|差不多该|开始了吧。','んじゃ、|そろそろ|始めると|するか。'),
 'S2':(867,1390,270,178,930,1268,35,'好啊。|来分个高下！','ええぞ。|勝負し|ちゃろう！'),
 'K3':(654,510,246,159,553,736,39,'啊啦啦。','あらら。'),
 'S3':(585,130,264,191,735,185,37,'你这|家伙！','おどりゃあ！'),
 'K4':(173,1163,239,157,39,1065,35,'对不住了。','ちょっと|ごめんな。'),
 'K10':(191,122,220,151,373,235,38,'热死了。','あちぃ|なあ。'),
 'S10':(846,435,185,157,673,255,40,'是啊。','そうじゃ|のう。'),
 'K11':(274,614,243,151,262,445,35,'萨卡斯基。','サカズキ。'),
 'S11':(877,1256,240,184,956,1094,36,'你这人|真是……','まったく、|お前は。'),
 'K12':(616,590,299,206,802,447,35,'你刚才，|不是挺有|把握的吗？','あんた、|むちゃくちゃ|自信満々|だったよな。'),
 'S12':(859,1045,213,147,741,939,39,'笨蛋。','バカ|タレが。'),
 'S6':(146,158,249,229,291,257,35,'我……|你是说|我错了？！','わしが…|わしが|間違う|ちょる|言うんか！'),
 'K7':(874,701,248,202,711,699,35,'谁的错，|你自己|想想。','誰が|悪いか、|想像しろ。'),
 'S7':(512,351,220,158,641,461,35,'说实话|就行。','正直で|ええん|じゃぞ。'),
 'K8':(159,749,268,199,229,554,34,'唉，真是|输给你了。','ええ、|こりゃ|参った|なあ。'),
 'S8':(772,1377,197,153,492,1455,44,'是吗。','そうか。'),
 'S9':(890,640,204,158,771,513,42,'库赞！','クザン！'),
 'K9':(139,616,196,143,217,468,41,'算了。','もう|いいや。'),
 'S15':(230,1144,353,118,0,0,34,'我们这些海兵啊……','わしら|海兵は|のう…'),
 'S16':(201,347,318,186,0,0,31,'背负着全世界|的正义，|和海贼战斗。','背中に|世界の|正義を|背負って、|海賊と|戦うとる|んじゃ。'),
 'K15':(849,548,292,181,0,0,34,'如今我也在|按自己的心意|活着！','俺も今、|やりてェ|ように|生きて|んだ！')}
NOTES={
1:'军舰退出了港湾。海军要选出一位元帅。船上的人给两位大将都留了座。',
3:'萨卡斯基腾身而起。水下的木桩替他挨了这一下。那条锚链，库赞从一开始就没打算松开。',
12:'两人隔着一堵墙坐下。以前在船上，到了交班的时候，谁醒着，谁就在墙上敲两下。',
13:'萨卡斯基一拳打穿了冰墙。那顶失踪了四天的军帽，帽檐一点也没烧焦。',
19:'铁链绷得笔直。脚下的海水烧开了，寒气却在向萨卡斯基的心口爬。',
20:'库赞终于认了输。那只悬在半空的拳头慢慢松开。一滴水，落在两个人中间。',
21:'军舰来接人了。库赞弯下腰，给自己做了一条冰腿。萨卡斯基等在跳板旁。',
22:'还差半步就能上船。库赞转过了身。隔着海峡，想起一位老同僚说过的话。',
23:'现在。新海军本部，天快亮了。萨卡斯基签完最后一份公文，顺手在桌边敲了两下。对面只有把空椅子。',
24:'海的另一边，缆绳上的木滑轮碰了一下桅杆。第二声还没响，库赞已经醒了。'}
@contextmanager
def plates():
    """Scope a language revision to one export, then restore the other script."""
    tables=[bl.L,COLUMNS,bl.BOXES,CAPTIONS]
    saved=deepcopy(tables)
    try:
        for k,row in PLACES.items():bl.L[k]=row[:-1];COLUMNS[k]=row[-1]
        bl.BOXES[22]=[(53,57,33,'离跳板还差半步。'),(660,929,34,'他转过了身。')]
        bl.BOXES[12]=[(55,1396,30,'换班的暗号，敲两下。')]
        CAPTIONS[12]=['交代の合図は二度。']
        yield
    finally:
        for d,before in zip(tables,saved,strict=True):d.clear();d.update(before)
def book():
    pages,words=bl.book()
    original={k:(n,a,b,t,ja,zh) for k,n,a,b,t,_,ja,zh in FOREIGN}
    assert set(PLACES)==set(original) and len(original)==23
    for k,nump in [('S15',22),('S16',23),('K15',24)]:pages[nump-1]['lines'].append(k)
    new={}
    for p in pages:
        p['note']=NOTES.get(p['no'],p['note'])
        for k in p['lines']:
            if k in original:
                n,a,b,t,ja,zh=original[k]
                assert PLACES[k][-1].replace('|','')==ja,(k,ja)
                assert PLACES[k][-2].replace('|','')==zh,(k,zh)
                new[k]=dict(who='青雉' if k.startswith('K') else '赤犬',ja=ja,zh=zh,start=t,end=round(t+b-a,3),source=CREDITS[n][0],origin=n)
            else:new[k]=dict(**words[k],origin=0)
            assert p['a']<=new[k]['start']<new[k]['end']<=p['b'],k
    assert len(new)==31
    return pages,new
def time(t,sep=','):
    s,ms=divmod(round(t*1000),1000)
    return f'00:{s//60:02}:{s%60:02}{sep}{ms:03}'
def transcript(words):
    ref=json.loads((DEST/'transcript.json').read_text())
    # Keep the narrative subtitle cues that describe action. The private ending
    # gains three voice-over lines. They play once across a quiet gap and a page break.
    result=[row for row in ref if not row[2] and row[0]<204]
    result[0][1]=2.006
    def edit(start,a,b,zh,ja):
        row=next(z for z in result if z[0]==start)
        row[:]=[a,b,'',zh,ja]
    edit(164.14,164.82,166.97,'链环崩开。忽然，潮声消失了。','鎖が弾ける。潮騒が消えた。')
    edit(116.34,116.37,119.22,'库赞伸出两根手指，又弯下去一根。','クザンは二本指を立て、一本だけ折る。')
    result.extend([
     [5.28,7.994,'','两位大将，一个元帅席位。','二人の大将。元帥の座は一つ。'],
     [15.1,16.98,'','萨卡斯基抬起了脚跟。','サカズキの踵が浮く。'],
     [18.95,21.4,'','库赞退开半步。','クザンは半歩だけ退く。'],
     [102.08,105.42,'','从前，两人在同一条船上轮班。','かつて同じ船で当直を交代した。'],
     [107.19,108.69,'','交班的暗号。','交代の合図。'],
     [204.14,207.06,'','库赞在跳板前转身。两个人，一条船。','クザンはタラップの手前で背を向ける。'],
     [209.78,210.63,'','现在。','現在。'],
     [216.53,219.24,'','新海军本部。换班了。萨卡斯基敲了两下。','新しい海軍本部。交代の時間。指が机を二度たたく。'],
     [219.25,220.17,'','对面是空的。','向かいの席は空だ。'],
     [220.24,223.48,'','隔海。木滑轮撞了一下桅杆。','海の向こう。滑車がマストに一度ぶつかる。'],
     [223.51,225.96,'','第二声还没响，库赞已经醒了。','二度目を待たず、クザンは目を覚ました。'],
     [231.16,234.67,'','他拍掉雪，朝风里走去。','雪を払って、風の中を歩き出す。']])
    for k,d in words.items():result.append([d['start'],d['end'],k,d['zh'],d['ja']])
    result.sort()
    for i,(a,b,*_) in enumerate(result):
        assert 0<=a<b<=236 and (not i or result[i-1][1]<=a),(i,result[i-1:i+1])
    return result
def write_srt(rows,label='Cast'):
    for typ in ['ja','zh','both']:
        lines=[]
        for i,(a,b,k,zh,ja) in enumerate(rows,1):
            cn='青雉　' if k.startswith('K') else '赤犬　' if k else ''
            jp='クザン　' if k.startswith('K') else 'サカズキ　' if k else ''
            txt={'zh':cn+zh,'ja':jp+ja,'both':cn+zh+'\n'+ja}
            lines.append(f'{i}\n{time(a)} --> {time(b)}\n{txt[typ]}\n')
        (DEST/f'HalfStep_{label}.{typ}.srt').write_text('\n'.join(lines),encoding='utf-8-sig')
def compile():
    pages,words=book()
    cuts=transcript(words)
    (DEST/'cast.json').write_text(json.dumps(dict(words=words,pages=pages,sources=CREDITS),indent=1,ensure_ascii=False)+'\n')
    (DEST/'cast-transcript.json').write_text(json.dumps(cuts,indent=1,ensure_ascii=False)+'\n')
    write_srt(cuts)
    for name,_,parts in EXCERPTS+[('Ninth','',[(133.44,151.94)])]:
        offset=0;items=[]
        for left,right in parts:
            for a,b,k,z,j in cuts:
                if k and a>=left and b<=right:items.append([a-left+offset,b-left+offset,k,z,j])
            offset+=right-left-.23
        assert items and items[-1][1]<=offset+.23
        write_srt(items,name)
    source={k:(i,a,b) for k,i,a,b,*_ in FOREIGN}
    with (DEST/'HalfStep.csv').open('r',encoding='utf-8-sig') as fp:
        for row in list(csv.reader(fp))[1:]:
            if row[-1]:source[row[0]]=(0,float(row[-2]),float(row[-1]))
    with (DEST/'HalfStep_Cast.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        rows=csv.writer(fp)
        rows.writerow(('页','编号','人物','中文','日语','本篇入点','本篇出点','来源类别','原录音起点','原录音终点','收录来源','链接'))
        for p in pages:
            for k in p['lines']:
                v=words[k];i,a,b=source[k];desc,where,url=CREDITS[i]
                rows.writerow([p['no'],k,v['who'],v['zh'],v['ja'],time(v['start'],'.'),time(v['end'],'.'),desc,time(a,'.'),time(b,'.'),where,url])
    print('Cues',len(cuts),'new lines',len(FOREIGN),'total lines',len(words),'sources',len(CREDITS))
if __name__=='__main__':compile()
