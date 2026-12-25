"""Independent sound dramas. These tables also drive the listening-room transcript."""
from chron import combined, data, complete
# These four durations are fixed on the audio timeline, independent of the book.
SPAN={'Wake':18,'Glass':22,'Watch':28,'Brim':14}
WATCH=[
 [.12,2.94,'','第七日。旧食堂里，两个背靠同一堵墙的人。','七日目。食堂跡。同じ壁の両側に、二人。'],
 [3.18,9.72,'K10'],
 [10.07,12.25,'S10'],
 [12.93,16.68,'K11'],
 [17.04,20.09,'','雪水落进桌底下的铁饭碗。','雪解け水が、テーブルの下の食器に落ちる。'],
 [20.48,22.67,'','第四滴。第五滴。','四滴目。五滴目。'],
 [22.89,24.39,'S11'],
 [24.64,27.42,'','库赞伸出两根指头，弯下去一根。','クザンが二本の指を立て、一本を折る。']]
BRIM=[
 [.15,1.67,'','第八日。冰墙里，冻着一顶军帽。','八日目。氷の壁に閉じ込められた軍帽。'],
 [1.7,3.55,'','岩浆击穿冰墙，离帽檐差了半尺。','マグマが氷を貫き、つばのすぐ脇をかすめる。'],
 [3.67,6.97,'K12'],
 [7.26,9.85,'S12'],
 [10.04,13.69,'','库赞笑了。他拍了拍桥上的栏杆。','クザンが笑う。橋の手すりを軽く叩く。']]
WAKE=[
 [.19,2.32,'','第二日。暴雨。三支冰矛。','二日目。豪雨の中、三本の氷の槍。'],
 [2.47,5.21,'','钉在墙上的大衣是空的。','壁に縫い止められた上着は、もぬけの殻だ。'],
 [5.39,9.03,'','一记上勾拳，贴着鼻尖擦过。','拳が鼻先をかすめる。'],
 [9.58,12.28,'','第三日。萨卡斯基循着脚印追向海边。','三日目。サカズキが足跡を追って海へ。'],
 [12.49,14.68,'','背后，冰裂了一声。','背後で、氷の割れる音。'],
 [14.87,17.82,'','库赞一直在倒着走，手指贴着冷却管。','クザンは冷却管に触れたまま、後ろ向きに歩いていた。']]
GLASS=[
 [.15,3.39,'','第五日。熔岩入海。','五日目。溶岩が海に落ちる。'],
 [3.54,6.32,'','赤犬踩过刚刚凝固的岩壳。','固まったばかりの岩を踏んで、赤犬が駆ける。'],
 [6.5,10.09,'','海面上，只剩青雉脚下的一块冰。','海に浮かぶのは、青キジの足元の氷だけ。'],
 [10.61,13.32,'','第六日。青雉呼出一把冰刀。','六日目。青キジの吐く息が氷の刃に変わる。'],
 [13.45,15.73,'','断刃上，映出另一只拳头。','折れた刃に、もう片方の拳が映る。'],
 [15.85,18.48,'','赤犬没躲开。','赤犬は、かわせなかった。'],
 [18.69,21.89,'','两个人砸穿了食堂的玻璃圆顶。','二人の体が食堂のガラス屋根を突き破る。']]
SHORT={'Watch':WATCH,'Brim':BRIM,'Glass':GLASS,'Wake':WAKE}

def fill(plain):
    return [[a,b,k,*(reversed(combined[k]) if k else words)] for a,b,k,*words in plain]
def layout():
    """Start, end, original source, destination. Keep the original 129s edition intact."""
    return [(0,34.9,'Whistle',0),(0,18,'Wake',34.9),(34.9,51.7,'Whistle',52.9),
            (0,22,'Glass',69.7),(0,28,'Watch',91.7),(0,14,'Brim',119.7),(51.7,129,'Whistle',133.7)]
def long_reading():
    rows=[]
    for start,stop,key,at in layout():
        source=SHORT[key] if key in SHORT else data('script/captions.json')
        for a,b,k,*rest in source:
            if a<start or a>=stop:continue
            assert b<=stop
            rows.append([round(a-start+at,3),round(b-start+at,3),k,*rest])
    assert all(a<b<=c for (a,b,*_),(c,*_) in zip(rows,rows[1:]))
    assert [r[2] for r in rows if r[2]]==list(combined)
    begins=[0,21.61,34.9,44.4,52.9,69.7,80.2,91.7,119.7,133.7,151.82,170.59,185.74]
    chapters=[[a,ch['id'],ch['title'],ch['day']] for a,ch in zip(begins,complete,strict=True)]
    return fill(rows),chapters
