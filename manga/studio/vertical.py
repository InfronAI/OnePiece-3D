"""Japanese type plate. One complete vertical run per hand-broken column.
The browser uses the font's vertical punctuation, kana, and prolonged-sound marks.
The SVG never alters the artwork underneath it.
"""
from html import escape
from balloons import L, shape, bx, book, BOXES

# Read columns from right to left. Pipes are editorial breaks and never enter the text.
COLUMNS={
'K1':'なあ、|サカズキ。|オハラの、|あの船さ。',
'S1':'今でも、|わしは|撃つぞ。',
'K2':'あらら。|まだ、|なんにも|聞いちゃ|いねえよ。',
'S2':'なら、|なんじゃ。',
'K3':'もういい。|やっぱり、|おまえに|海軍は|任せらん|ねえな。',
'S3':'足場ごと、|溶かし|ちゃる！',
'K4':'そいつは、|海まで|続いて|んだよ。',
'K13':'アイス|ブロック・|両棘矛！',
'S13':'大噴火！',
'K14':'アイス|ボール！',
'S4':'流星|火山！',
'K5':'アイス・|エイジ！',
'S14':'冥狗！',
'K10':'なあ、|サカズキ。|ちょっと|寝るわ。|交代のとき、|起こして|くれよ。',
'S10':'とっくに、|おどれの|番じゃ。',
'K11':'昔は二度、|起こして|くれた|のにな。',
'S11':'クザン。',
'K12':'あらら。|おまえ|でも、|外すん|だな。',
'S12':'当てたら、|かぶれん|じゃろう|が。',
'K6':'アイス|ブロック・|フェザント|ベック！',
'S5':'犬噛|紅蓮！',
'S6':'手を離せ。|足まで|焼けるぞ。',
'K7':'おまえこそ。|首まで|凍るぜ。',
'S7':'もうええ。|おどれの|負けじゃ。',
'K8':'とどめは、|どうした。',
'S8':'元帥を|決めに|来たんじゃ。|もう、|決まった。',
'S9':'クザン。|船が|出るぞ。',
'K9':'ああ。|おれは、|もう乗ら|ねえよ。'
}
CAPTIONS={
 1:['パンクハザード'], 5:['足跡が逆だ。'], 8:['道はたった一歩分。'],
 9:['今度は、退かない。'],11:['旧食堂'],16:['半歩、ずれた。'],
 17:['先に折れたのは橋だ。'],18:['初日の錨の鎖。'],19:['二人とも、離さない。'],
 22:['タラップまであと半歩。','背を向けた。'],23:['現在　新海軍本部','交代だ。'],
 24:['海の向こう。','二度目が鳴る前に、','クザンは目を覚ました。']
}

def runs(k):
    x,y,w,h,a,b,_,_=L[k]
    cols=COLUMNS[k].split('|')
    spoken=bool(a or b)
    # The edge of each optical line respects the inward arrows on a shout balloon.
    leading=1.21 if spoken else 1.16
    w0,h0=(w*.902,h*.84) if spoken else (w*.758,h*.724)
    mid=.5*(len(cols)-1)
    visible=[len(z)-(.48 if z[-1] in '、。' else .10 if z[-1]=='！' else 0.) for z in cols]
    for z in range(46*2 if spoken else 63*2,38,-1):
        pt=z*.5
        power=2.28 if spoken else 1.98
        def safe(i):
            sx=(abs(i-mid)*leading+.407)*pt/(w0*.5)
            sy=max(.1,visible[i]-.29)*pt/h0
            return sx**power+sy**power<1.
        if all(safe(i) for i in range(len(cols))):break
    for i,s in enumerate(cols):
        u=x+(mid-i)*pt*leading
        top=y-.5*pt*visible[i]
        yield u,top,pt,s

def jp_plate(page):
    p=['<svg viewBox="0 0 1024 1536" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" lang="ja" class="ink japan">']
    for k in page['lines']:
        pts,_,tail=shape(k)
        sw=3.8 if tail else 4.8
        poly=' '.join(f'{u:.2f},{v:.2f}' for u,v in pts)
        p.append(f'<polygon points="{poly}" stroke-width="{sw}" stroke-linejoin="round"/>')
        for x,y,sz,s in runs(k):
            style="vertical" if tail else "vertical yell"
            p.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{sz}" class="{style}">{escape(s)}</text>')
    for (x,y,w,h,u,v,sz,_),s in zip(bx(page['no']),CAPTIONS.get(page['no'],[]),strict=True):
        w2=min(1008-x,max(w,sz*(len(s)+.8)))
        # Do not cover nearby faces with a longer translation.
        if page['no'] not in (1,16,17,19,22,24):w2=w
        size=min(sz,(w2-.8*sz)/(len(s)-(.32 if s.endswith('。') else 0)))
        p.append(f'<rect x="{x}" y="{y}" width="{w2:.2f}" height="{h:.2f}" stroke-width="3"/>')
        p.append(f'<text x="{x+w2/2:.2f}" y="{v+size*.35:.2f}" font-size="{size:.2f}" text-anchor="middle">{escape(s)}</text>')
    return ''.join(p)+'</svg>'

def validate():
    pages,words=book()
    assert set(COLUMNS)==set(words)
    assert set(CAPTIONS)==set(BOXES)
    for k,row in COLUMNS.items():
        assert row.replace('|','')==words[k]['ja'],(k,row,words[k])
        assert all(len(col)>0 and col[0] not in '！。、・' for col in row.split('|'))
    for page in pages:jp_plate(page)
if __name__=='__main__':
    validate()
    print({k:list(runs(k))[0][2] for k in COLUMNS})
