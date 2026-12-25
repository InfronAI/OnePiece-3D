"""Compile the offline reading edition and standalone listening room."""
import html, json, re, struct
from chron import R,data,folio,lines,speakers,complete,combined,original,leaves
def emit(path,s): (R/path).write_text(s.strip()+'\n',encoding='utf-8')
esc=html.escape
links={
    'tv':'https://one-piece.com/anime/570/index.html',
    'manga':'https://one-piece.com/comics/o67/index.html',
    'ship':'https://one-piece.com/anime/278/index.html',
    'k':'https://one-piece.com/character/kuzan/',
    's':'https://one-piece.com/character/Sakazuki/',
    'ten':'https://granvenus.com/archives/2320',
    'leg':'https://shinumae.oops.jp/onepiece/kuku',
    'evac':'https://granvenus.com/archives/2245'
}
def ref(k,text):return '<a href="'+links[k]+'" target="_blank" rel="noopener noreferrer">'+text+'<span aria-hidden="true">↗</span></a>'
icons={
 'book':'<path d="M12 6C9 4 5 4 2 5v14c3-1 7-1 10 1 3-2 7-2 10-1V5c-3-1-7-1-10 1zm0 0v14"/>',
 'phones':'<path d="M3 16v-4a9 9 0 1 1 18 0v4M3 14c0-1 1-2 2-2h2v8H5q-2 0-2-2zM21 14c0-1-1-2-2-2h-2v8h2q2 0 2-2z"/>',
 'list':'<path d="M7 5h14M7 12h14M7 19h14M3 5h.5M3 12h.5M3 19h.5"/>',
 'isle':'<path d="M2 16l6-10 4 5 3-7 7 12H2zm1 4q3-2 6 0t6 0 6 0"/>',
 'stretch':'<path d="M4 14v6h6m10-10V4h-6M4 20l6-6m10-10-6 6"/>',
 'close':'<path d="m5 5 14 14M19 5 5 19"/>',
 'play':'<path fill="currentColor" d="M6 4v16l13-8z"/>',
 'pause':'<path stroke-width="4" d="M8 4v16M16 4v16"/>',
 'back':'<path d="M4 4v16M19 4 6 12l13 8z" fill="currentColor"/>',
 'next':'<path d="M20 4v16M5 4l13 8-13 8z" fill="currentColor"/>',
 'down':'<path d="M4 16v4h16v-4M12 3v12m-5-5 5 5 5-5"/>',
 'top':'<path d="M12 21V3m-7 7 7-7 7 7"/>'
}
def icon(k):return f'<svg class="ic" aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{icons[k]}</svg>'
def listen_route():return 'ten-days.html' if (R/'sound/TenDays.mp3').is_file() else 'radio.html'
def head(title,current,extra=''):
    nav=[('index.html','book','有声画册' if (R/'sound/reader/recordings.json').exists() else '读短篇'),(listen_route(),'phones','听广播剧' if (R/'sound/Whistle.mp3').exists() else '听试配')]
    if (R/'world/Drift.mp4').is_file():nav.append(('island.html','isle','看岛屿'))
    items=''.join('<a href="'+f+'"'+(' aria-current="page"' if current==key else '')+'>'+icon(key)+label+'</a>' for f,key,label in nav)
    return f"""<!doctype html>
<html lang="zh-Hans"><head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title} · 庞克哈萨德</title>
<meta name="description" content="青雉与赤犬在庞克哈萨德的十日决斗。一篇非官方图文短篇，附独立日语广播剧。">
<link rel="icon" href="seal.svg" type="image/svg+xml">
<link rel="stylesheet" href="page.css">{extra}</head>
<body id="top" class="{current}">
<a class="skip" href="#main">跳到正文</a>
<header class="mast"><div class="line">
<a class="brand" href="index.html"><img width="40" height="40" src="seal.svg" alt=""><b>庞克哈萨德<small lang="en">Punk Hazard</small></b></a>
<nav class="editions" aria-label="作品">{items}</nav>
</div></header>"""
def foot():
    return f"""<footer class="tail line"><p>第十日的汽笛<span>　/　</span>非官方同人作品</p><a href="#top">返回顶部 {icon('top')}</a></footer>"""
def dim(src):
    with (R/src).open('rb') as f:
        f.seek(16)
        return struct.unpack('>II',f.read(8))
def art(name,alt,n,cls=''):
    url='art/'+name+'.png'
    w,h=dim(url)
    loading='fetchpriority="high"' if n==1 else 'decoding="async" loading="lazy"'
    return f"""<a href="{url}" class="print {cls}" data-art="{n}" aria-label="放大插画　{esc(alt)}"><img src="{url}" alt="{esc(alt)}" width="{w}" height="{h}" {loading}><span class="enlarge">{icon('stretch')}</span></a>"""
def hero():
    a={'art':'First-Clash','alt':'青雉和赤犬都还披着白色海军大衣。冰和岩浆两拳相撞，拳锋之间露出远处的一根烟囱。'}
    return f"""<section class="hero" aria-labelledby="title">
{art(a['art'],a['alt'],1)}
<div class="hero-type">
<span class="overline" lang="ja">十日目の汽笛</span>
<h1 id="title">第十日的汽笛</h1>
<p>青雉 <i></i> 赤犬</p>
</div></section>"""
def para(v):
    if v.startswith('@'):
        k=v[1:];who=k[0]
        ja,zh=combined[k]
        return f'<div class="says role{who}"><b>{speakers[who]}</b><div><p>{esc(zh)}</p><p lang="ja">{esc(ja)}</p></div></div>'
    if v.startswith('＊'):return '<p class="thought">'+esc(v[1:])+'</p>'
    return '<p>'+esc(v)+'</p>'
def chapter(pos,c):
    n=original.get(c['id'])
    style=('pg'+str(n)) if n else ('leaf left' if c['id'] in ('coat','stepping','watch') else 'leaf right')
    heading=f"""<div class="chapter-head"><span class="num" aria-hidden="true">{pos:02}</span>
<div><span class="when">{c['day']} <i></i> {c['place']}</span><h2>{c['title']}</h2></div></div>"""
    body='\n'.join(map(para,c['copy']))
    pic='' if n==1 else art(c['art'],c['alt'],pos)
    if n==1:
        body=body.replace(para('@K1'),'</div>'+art(c['art'],c['alt'],101,'portrait')+'<div class="prose">'+para('@K1'))
    if n==3 and (R/'art/Blue-Meridian.png').exists() and (R/'art/Red-Meridian.png').exists():
        body=body.replace(para('@S4'),'</div><div class="duo">'+
          art('Red-Meridian','赤犬仰头出拳，岩浆炮弹升向云层。',31)+
          art('Blue-Meridian','青雉单手触水，巨浪在他身后化为冰脊。',32)+'</div><div class="prose">'+para('@S4'))
    insert=leaves['ink'].get(c['id'])
    tail=''
    if insert:
        marker=para(insert['after'])
        assert body.count(marker)==1
        page=art(insert['art'],insert['alt'],200+pos,'supplement')
        if n==5:
            # Separating the ending lets a pair of images face the text on wide screens.
            body=body.replace(marker,marker+'</div></div>'+page+'<div class="word coda"><div class="prose">')
        else:
            body=body.replace(marker,marker+'</div>'+page+'<div class="prose">')
        if n==3:
            tail,pic=pic,''
    return f"""<section id="{c['id']}" class="chapter {style}">{pic}
<div class="word">{heading}<div class="prose">{body}</div></div>{tail}</section>"""
def notes():
    return f"""<details class="notes"><summary>原作交代了什么？<span>　创作说明与出处</span></summary>
<p>这篇同人短篇从甚平讲给路飞的消息写起。{ref('tv','动画第 570 话')}提到两位大将的决斗，{ref('manga','漫画第 67 卷梗概')}交代了争夺元帅之位的地点，以及岛上冰火共存的景象。</p>
<p>决斗持续十天，{ref('s','萨卡斯基')}获胜，{ref('k','库赞')}离开海军。十日之战与后来披露的左腿伤情，可参看{ref('ten','第 650 话导读')}和{ref('leg','库赞经历整理')}。</p>
<p>开篇提到的避难船来自{ref('ship','奥哈拉往事')}，相关情节见{ref('evac','奥哈拉事件整理')}。船、锚链与汽笛之间的联系、具体过招、岛上地貌形成的过程、人物心思和所有对白，均为本篇补写。战后的离港时间、方式和伤情细节也属于想象。</p>
<p>原作《ONE PIECE》由尾田荣一郎创作。本作是非官方同人创作。画作由生成式工具绘制，日语对白采用本地设计的合成声线。原版声优未参与本作，作品中没有使用原剧录音。</p>
</details>"""
def render():
    ids=[x[1:] for c in folio for x in c['copy'] if x.startswith('@')]
    assert ids==list(lines),'chapter lines must agree with the dialogue track'
    toc='\n'.join(f'<li><a href="#{c["id"]}"><em>{n:02}</em><b>{c["title"]}</b><span>{c["day"]}</span></a></li>' for n,c in enumerate(complete,1))
    body='\n'.join(chapter(n,c) for n,c in enumerate(complete,1))
    paper=''.join(f'<a class="paper" href="output/pdf/{file}.pdf" download>{icon("down")} {name} <small>PDF　/　{pages} 页</small></a>' for file,name,pages in [('TenDays','十日合订本',24),('Whistle','七章初版',12)] if (R/'output/pdf'/(file+'.pdf')).exists())
    from soundbook import dress
    emit('index.html',dress(head('第十日的汽笛','book')+f"""<main id="main">
{hero()}
<div class="strip line">
<div class="contents"><details id="toc"><summary>{icon('list')} 目录</summary><ol>{toc}</ol></details></div>
<div class="lede"><span>ONE PIECE</span> 　非官方同人短篇　·　十日合订本</div>
<button type="button" id="locale" aria-pressed="false" aria-label="显示日文对白"><span lang="ja">あ</span> <b>日文对白</b></button>
</div>
<article class="story">{body}</article>
<div class="end"><i></i><img width="30" height="30" src="seal.svg" alt="完"><i></i></div>
<div class="after"><a class="listen" href="{listen_route()}">{icon('phones')} {'收听日语广播剧' if (R/'sound/Whistle.mp3').exists() else '听两版码头对白'} <span>↗</span></a>
{paper}{notes()}</div></main>
{foot()}
<dialog id="plate" aria-label="画作原图"><form method="dialog"><button aria-label="关闭原图">{icon('close')}</button></form><div class="full-image"></div></dialog>
<script src="read.js"></script></body></html>""",icon))
    markdown(folio,'Whistle')
    markdown(complete,'TenDays')

def markdown(story,name):
    pdf='output/pdf/'+name+'.pdf'
    md=['# 第十日的汽笛','','《ONE PIECE》庞克哈萨德非官方同人图文短篇。全部对白、过招与场面均属补写。','']
    if name=='TenDays':md+=['![第一日　初次交锋](../art/First-Clash.png)','']
    for n,c in enumerate(story,1):
        ink=leaves['ink'].get(c['id']) if name=='TenDays' else None
        plate=['!['+c['alt']+'](../art/'+c['art']+'.png)','']
        end_plate=ink and c['id']=='inlet'
        md+=['## '+c['day']+'　'+c['title'],'']
        if not end_plate:md+=plate
        for v in c['copy']:
            if v=='@S4':
                md+=['![赤犬冲天出拳](../art/Red-Meridian.png)','',
                     '![青雉冰封海浪](../art/Blue-Meridian.png)','']
            if v[0]=='@':
                ja,zh=combined[v[1:]]
                md+=['**'+speakers[v[1]]+'**　'+zh+'  ',ja,'']
            else:md+=[v if v[0]!='＊' else '*'+v[1:]+'*','']
            if ink and v==ink['after']:md+=['!['+ink['alt']+'](../art/'+ink['art']+'.png)','']
        if end_plate:md+=plate
    md+=['---','',f'[原作第 67 卷梗概]({links["manga"]})和[动画第 570 话]({links["tv"]})可核对地点及决斗背景。完整出处与补写范围见[阅读版](../index.html)末页。']
    if (R/pdf).is_file():md+=['',f'[下载双语画册](../{pdf})']
    emit('script/'+name+'.md','\n'.join(md))
if __name__=='__main__':render()
