"""Static reading edition. All illustrations are permanent on the page.
A reader can play a complete recording, an individual scene or one dry line.
There is no audio-to-image mapping or timed navigation.
"""
import re,html,base64,hashlib,subprocess as sp,json
from pathlib import Path
from chron import R,combined,speakers,data
from listening_extra import long_reading
SOURCES=R/'sound'/'reader'
VOICE='sound/reader/'
MASTER='sound/TenDays.mp3'
STANDALONE=R.parent/'out'/'TenDays_Soundbook.html'

def clips():
    return [f'ch{n:02}' for n in range(1,14)]+list(combined)

def playicon(icon):
    return '<span aria-hidden="true" class="reader-sign">'+icon('play')+icon('pause')+'</span>'

def control(icon,kind,key,title,txt):
    src=VOICE+key+'.mp3' if key else MASTER
    name=html.escape(title,quote=True)
    return (f'<button type="button" class="{kind}" data-sound="{src}" data-description="{name}" '
        f'aria-label="播放{name}" aria-pressed="false">{playicon(icon)}{txt}</button>')

def dress(markup,icon):
    if not (SOURCES/'recordings.json').exists():return markup
    listing=data('sound/reader/recordings.json')
    if set(listing)!=set(clips()):raise ValueError('Please rebuild the reader audio')
    chapters=long_reading()[1]
    markup=markup.replace('<title>第十日的汽笛 ·','<title>第十日的汽笛 · 有声画册 ·').replace(
        '</head>','<link rel="stylesheet" href="soundbook.css"></head>')
    markup=markup.replace('aria-label="放大插画　','aria-label="看画听音　')
    markup=markup.replace('<span class="enlarge">','<span class="enlarge" aria-hidden="true"><span>看画听音</span>')
    samples="""<section class="cast-notes" aria-label="原版声优资料">
      <h3>原版声优试听</h3>
      <p>以下链接在新窗口打开事务所的公开样音。两位声优未参与本作，画册内的对白均为日语合成试配。</p>
      <div>
        <a class="roleK" href="https://tsf-official.com/talent/takehito-koyasu/#voice" rel="noopener noreferrer" target="_blank"><strong>青雉</strong>子安武人 <span aria-hidden="true">↗</span></a>
        <a class="roleS" href="https://osawa-inc.co.jp/men/tachikifumihiko/#mp3jWrap_3" rel="noopener noreferrer" target="_blank"><strong>赤犬</strong>立木文彦 <span aria-hidden="true">↗</span></a>
      </div>
    </section>"""
    markup=markup.replace('<details class="notes">',samples+'<details class="notes">',1)
    markup=markup.replace('非官方同人短篇　·　十日合订本','非官方同人有声画册')
    whole=control(icon,'read-all','', '全剧 · 第十日的汽笛',
        '<span>听全剧</span><time>03:31</time>')
    intro=f"""<section aria-label="日语试配" class="listen-here"><div class="line">
        {whole}<div class="how"><strong>日语合成试配</strong><span>点画稿听对白，也可在线听声优样音。</span></div>
        <span class="counts">13 章 <i></i> 24 句</span></div></section>"""
    markup=markup.replace('<div class="strip line">',intro+'\n<div class="strip line">',1)
    for j,(a,key,title,day) in enumerate(chapters):
        code='ch%02d'%(j+1)
        assert listing[code]['id']==key
        length=round(listing[code]['n']/48000)
        cta=control(icon,'read-scene',code,day+' · '+title,
            icon('phones')+'<span>听本章</span><time>00:%02d</time>'%length)
        pattern=f'<h2>{title}</h2></div></div>'
        assert markup.count(pattern)==1
        markup=markup.replace(pattern,pattern[:-6]+cta+'</div>',1)
    def line(m):
        key=next(line_order)
        role=key[0]
        ja,zh=combined[key]
        assert m.group(1)==role and m.group(2)==html.escape(zh) and m.group(3)==html.escape(ja),key
        label=speakers[role]
        txt=f'<strong>{label}</strong><span class="r-copy"><span>{html.escape(zh)}</span><span lang="ja">{html.escape(ja)}</span></span>'
        return control(icon,'says role'+role,key,label+' · '+zh,txt)
    line_order=iter(combined)
    markup,n=re.subn(r'<div class="says role([KS])"><b>[^<]+</b><div><p>(.*?)</p><p lang="ja">(.*?)</p></div></div>',line,markup)
    assert n==24 and markup.count('data-sound=')==38
    player=f"""<aside id="reader-player" aria-label="声音播放器" hidden>
    <audio preload="none" id="reader-record" src="{MASTER}"></audio>
    <div class="player-row"><button type="button" id="reader-toggle" aria-label="暂停">{playicon(icon)}</button>
    <div class="reader-meta"><b id="reader-title" role="status"></b><div class="scrub">
    <input type="range" id="reader-scrub" min="0" max="1" step=".01" value="0" aria-label="播放位置">
    <time id="reader-clock">00:00 / 03:31</time></div></div>
    <button type="button" id="reader-repeat" aria-label="从头重听" title="从头重听">
      <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7"><path d="M5 9a8 8 0 1 1 0 6M4 3v6h6"/></svg></button>
    <button type="button" id="reader-close" aria-label="关闭声音播放器">{icon('close')}</button>
    </div></aside>"""
    return markup.replace('<script src="read.js"></script>',player+'\n<script src="read.js"></script>\n<script src="soundbook.js"></script>')

def url(mime,content):
    return 'data:'+mime+';base64,'+base64.b64encode(content).decode('ascii')

def portable(path=STANDALONE,*,overrides=None):
    markup=(R/'index.html').read_text()
    assert markup.count('data-sound=')==38
    for css in ['page.css','soundbook.css']:
        markup=markup.replace('<link rel="stylesheet" href="'+css+'">','<style>'+(R/css).read_text()+'</style>')
    for js in ['read.js','soundbook.js']:
        markup=markup.replace('<script src="'+js+'"></script>','<script>\n'+(R/js).read_text()+'\n</script>')
    markup=markup.replace('href="index.html"','href="#top"')
    markup=re.sub(r'<nav class="editions".*?</nav>', '<div class="single-label">有声画册 <i></i> 十日合订本</div>',markup)
    markup=re.sub(r'<a class="(?:listen|paper)" .*?</a>', '',markup)
    markup=markup.replace('<audio preload="none" id="reader-record" src="'+MASTER+'">','<audio preload="none" id="reader-record">')
    markup=markup.replace('src="seal.svg"','src="'+url('image/svg+xml',(R/'seal.svg').read_bytes())+'"')
    markup=markup.replace('href="seal.svg"','href="'+url('image/svg+xml',(R/'seal.svg').read_bytes())+'"')
    # Every page remains visible and can be enlarged without a network connection.
    files=re.findall(r'<img src="(art/[^"]+\.png)"',markup)
    assert len(files)==len(set(files))==20
    for name in files:
        markup=markup.replace('href="'+name+'"','href="#plate"')
        # Same full-resolution JPEG export as the existing screen PDF, no crop.
        blob=sp.check_output(['ffmpeg','-v','error','-nostdin','-i',R/name,
            '-map','0:v:0','-frames:v','1','-c:v','mjpeg','-q:v','2','-pix_fmt','yuvj444p','-threads','1',
            '-f','image2pipe','pipe:1'])
        markup=markup.replace('src="'+name+'"','src="'+url('image/jpeg',blob)+'"')
    media=re.findall(r'data-sound="([^"]+)"',markup)
    assert len(media)==len(set(media))==38 and media[0]==MASTER
    overrides=overrides or {}
    if overrides:
        assert set(overrides)<=set(media) and MASTER in overrides
        assert all(VOICE+f'ch{j:02}.mp3' in overrides for j in range(1,14))
        count=len(overrides)-14
        assert 1<=count<=24
        markup=markup.replace('画册内的对白均为日语合成试配。','本地试混版已替换%d句对白，其余使用合成试配。'%count)
        markup=markup.replace('日语对白采用本地设计的合成声线。','本地试混版包含自行导入的对白。')
        markup=markup.replace('日语合成试配','本地试混').replace('十日合订本','本地试混 · %d 句'%count)
        markup=markup.replace('第十日的汽笛 · 有声画册 ·','第十日的汽笛 · 本地试混 ·')
    embedded={key:url('audio/mpeg',overrides.get(key,R/key).read_bytes()) for key in media}
    package='<script type="application/json" id="reader-library">'+json.dumps(embedded,separators=(',',':'))+'</script>'
    markup=markup.replace('<aside id="reader-player"',package+'\n<aside id="reader-player"')
    assert 'href="output/' not in markup and 'src="art/' not in markup and 'href="ten-days.html"' not in markup
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.pending.html')
    tmp.write_text(markup,encoding='utf-8')
    audit(tmp,overrides)
    tmp.replace(path)
    print(path.name,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())

def audit(path=STANDALONE,overrides=None):
    """Read back the distributed bytes. Agency pages and citations require deliberate reader action."""
    overrides=overrides or {}
    raw=path.read_text(encoding='utf-8')
    assert '<video' not in raw and '<iframe' not in raw
    assert 'https://tsf-official.com/talent/takehito-koyasu/#voice' in raw
    assert 'https://osawa-inc.co.jp/men/tachikifumihiko/#mp3jWrap_3' in raw
    links=re.findall(r'\s(?:src|href)="([^"]*)"',raw)
    assert all(x.startswith(('data:','#','https://')) for x in links)
    assert all(not x.startswith('https://') for x in re.findall(r'\ssrc="([^"]*)"',raw))
    media=raw.split('<script type="application/json" id="reader-library">',1)[1].split('</script>',1)[0]
    items=json.loads(media)
    names=re.findall(r'data-sound="([^"]+)"',raw)
    assert list(items)==names and set(names)=={MASTER,*(VOICE+k+'.mp3' for k in clips())}
    for name,value in items.items():
        assert value.startswith('data:audio/mpeg;base64,')
        got=base64.b64decode(value.split(',',1)[1],validate=True)
        assert got==overrides.get(name,R/name).read_bytes(),name
    art=[l.split(',',1)[1] for l in links if l.startswith('data:image/jpeg;base64,')]
    assert len(set(art))==len(art)==20
    for jpg in art:
        image=base64.b64decode(jpg,validate=True)
        assert image[:2]==b'\xff\xd8' and image[-2:]==b'\xff\xd9'
    print('Soundbook: verified 20 plates, 38 recordings and offline references',flush=True)

if __name__=='__main__':
    from book import render
    render()
    portable()
