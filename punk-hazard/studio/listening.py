"""Compile the stand-alone, audio-only edition with offline dual-language captions."""
from book import *
from listening_extra import long_reading,SHORT,fill
import array,subprocess as sp,math,sys

sound=R/'sound'
def mark(t):
    sec,ms=divmod(round(t*1000),1000)
    hr,sec=divmod(sec,3600)
    mm,sec=divmod(sec,60)
    return f'{hr:02}:{mm:02}:{sec:02},{ms:03}'
def elapsed(t):
    n=math.floor(t)
    return f'{n//60:02}:{n%60:02}'
def cues():
    c=[]
    prev=0
    for a,b,k,*desc in data('script/captions.json'):
        assert prev<=a<b<=129
        prev=b
        if k:
            ja,zh=lines[k]
        else: zh,ja=desc
        c.append([a,b,k,zh,ja])
    assert [x[2] for x in c if x[2]]==list(lines)
    return c
def write_subtitles(c,program="Whistle"):
    l={'zh':[],'ja':[],'both':[]}
    for i,(a,b,k,zh,ja) in enumerate(c,1):
        prefix=str(i)+'\n'+mark(a)+' --> '+mark(b)+'\n'
        zh='【'+speakers[k[0]]+'】'+zh if k else '〔'+zh+'〕'
        ja='【'+('クザン' if k[0]=='K' else 'サカズキ')+'】'+ja if k else '〔'+ja+'〕'
        for code,words in zip(l,[zh,ja,zh+'\n'+ja]):
            l[code].append(prefix+words+'\n')
    for key,raw in l.items():
        (sound/(program+'.'+key+'.srt')).write_text('\n'.join(raw),encoding='utf-8')
def levels(program):
    a=array.array('h',sp.check_output(['ffmpeg','-v','error','-nostdin','-i',str(sound/(program+'.mp3')),'-vn','-ac','1','-ar','2400','-f','s16le','pipe:1']))
    if sys.byteorder!='little':a.byteswap()
    n=240
    vals=[]
    for i in range(n):
        q=a[i*len(a)//n:(i+1)*len(a)//n]
        vals.append((.59*max(map(abs,q))+.41*math.sqrt(sum(p*p for p in q)/len(q)))**.55)
    scale=sorted(vals)[-3]
    return [min(100,max(2,round(100*v/scale))) for v in vals]
def waveform(program,duration):
    raw=levels(program)
    def bars():return ''.join(f'M{i*4+2} {round(51-y*.5,1)}v{y}' for i,y in enumerate(raw))
    return f"""<div class="wave">
    <svg aria-hidden="true" width="100%" viewBox="0 0 960 102" preserveAspectRatio="none" fill="none" stroke-width="2.25" stroke-linecap="round"><path stroke="currentColor" d="{bars()}"/></svg>
    <div class="lit"><svg aria-hidden="true" width="100%" viewBox="0 0 960 102" preserveAspectRatio="none" fill="none" stroke-width="2.25" stroke-linecap="round"><path stroke="currentColor" d="{bars()}"/></svg></div>
    <b></b><input type="range" min="0" max="{duration}" value="0" step=".01" id="seek" aria-label="播放进度">
    </div>"""
def segment(i,z):
    a,k,caption,tag=z
    return f"""<li><button data-sec="{a}" data-jump="{i}" aria-label="播放第{i+1}段，{tag}，{caption}">
    <em>{i+1:02}</em><b><small>{tag}</small>{caption}</b><time>{elapsed(a)}</time></button></li>"""
def quote(i,q):
    a,b,k,zh,ja=q
    if k:label=speakers[k[0]];cl='role'+k[0]
    else:label='声景';cl='quiet'
    return f"""<li class="{cl}"><button data-sec="{max(0,a-.19):.3f}" data-line="{i}">
    <time>{elapsed(a)}</time><b>{label}</b>
    <span><span lang="zh">{esc(zh)}</span><span lang="ja">{esc(ja)}</span></span>
    </button></li>"""
def comparison():
    from readings import SELECTION,programme
    slots,duration=programme()
    data=json.dumps(slots,separators=(',',':'))
    items=[]
    for n,(key,a,b,note) in enumerate(SELECTION):
        ja,zh=lines[key]
        speaker=speakers[key[0]]
        buttons=''.join(f'<button type="button" data-compare="{2*n+i}" aria-label="{label}，{speaker}，{esc(zh)}">{label}</button>' for i,label in enumerate(['初版','新版']))
        items.append(f"""<li class="role{key[0]}" data-note="{esc(note)}"><b>{speaker}</b>
          <div><p>{esc(zh)}</p><p lang="ja">{esc(ja)}</p></div>{buttons}</li>""")
    return f"""<section id="pairs" class="pairs" aria-label="六句人声对照">
    <div class="guide"><h3>重配的六句</h3>
    <p>每句先放初版，再放新版。两版响度一致，保留回声，去掉了配乐与动作声。点选单句，听完即停。</p>
    <audio id="pair-tape" controls preload="metadata" aria-label="六句合成试配对照，{duration} 秒" src="sound/samples/Six-AB.mp3"></audio>
    <div class="pairlinks"><a href="sound/samples/Six-AB.mp3" download>{icon('down')} 纯人声 MP3</a>
    <a href="sound/samples/Six-AB.srt" download>{icon('down')} 双语 SRT</a></div>
    <p id="focus-line" role="status">先听赤犬开口，再听青雉怎样收住最后一句。</p></div>
    <ol hidden id="cast-options">{''.join(items)}</ol>
    <script type="application/json" id="marks">{data}</script></section>"""
def close_voices():
    details=data('script/reels.json')
    items=[]
    for role,line,features in [
        ('K','第一句还在试探，到了码头的最后一句，笑意已经收住了。',['K1','K10','K6','K9']),
        ('S','先听他抢答那句话，再听他隔着墙叫一声库赞。',['S1','S11','S5','S9'])]:
        reel=details[role]
        info=json.dumps(reel['lines'],separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c')
        who=speakers[role]
        path='sound/samples/'+reel['file']
        chips=''.join(f'<button type="button" data-sample="{key}" aria-label="{who}，{title}，{esc(combined[key][1])}">{title}</button>'
                for key,title in zip(features,['码头','换班','断桥','离港']))
        items.append(f"""<section class="close-mic role{role}" aria-label="{who}的十二句">
        <header><h3>{who}</h3><span>12 句　/　{reel['duration']:.1f} 秒</span></header>
        <p>{line}</p><audio controls aria-label="{who}独立试音" preload="metadata" src="{path}.mp3"></audio>
        <div class="isolates" hidden>{chips}</div>
        <div class="solo-text" aria-live="polite"><strong>{esc(reel['lines'][0][3])}</strong><span lang="ja">{esc(reel['lines'][0][4])}</span></div>
        <div class="pairlinks"><a href="{path}.mp3" download>{icon('down')} 单人试音</a>
        <a href="{path}.both.srt" download>{icon('down')} 双语 SRT</a></div>
        <script type="application/json" id="isolated-{role}">{info}</script></section>""")
    return f"""<section class="unmixed" id="roles"><h3>单听一个人</h3>
      <p>两条合成声线按剧情顺序各说十二句。去掉了配乐、拟音和回声。播放可连听，点场景只听一句。</p>
      <div class="takes">{''.join(items)}</div>
      <a href="#cast-reference">查看原版声优资料与事务所样音 ↓</a></section>"""

def audition(long=False):
    body=''
    for k,title,desc in [
        ('Ninth-AB','第九夜 · 前后对比','先听初版。第 11.7 秒起，青雉拉开停顿，赤犬压低声音，从对岸短促回击。'),
        ('Casting','18 句对白连听','去掉配乐与动作声，听两人如何从试探走向告别。'),
        ('Wharf-A','A　码头对话','青雉的语气收得更紧，赤犬几乎抢着答。'),
        ('Wharf-B','B　码头对话','青雉开口更随意，赤犬尾音更重。')]:
        url='sound/samples/'+k+'.mp3'
        body+=f"""<section><h3>{title}</h3><p>{desc}</p><audio controls preload="metadata" src="{url}" aria-label="{title}"></audio>
        <a href="{url}" download>{icon('down')} 下载试听</a></section>"""
    return '<section class="tries" id="audition"><div class="kicker">试音室</div><h2>同一句话，不同的分寸</h2>'+(close_voices() if long else '')+comparison()+'<div class="takes">'+body+'</div></section>'
def extras():
    def link(href,text):
        return f'<a href="{href}" download>{icon("down")} {text}</a>'
    pieces=[]
    for key,name,note in [('Watch','第七日 · 换班','两人背靠同一堵墙。雪水滴进铁饭碗，到第五滴才有人开口。'),
                          ('Brim','第八日 · 差了半尺','帽子还在冰墙里。两人隔着海峡，为一拳该往哪儿打拌起了嘴。')]:
        words=fill(SHORT[key])
        write_subtitles(words,key)
        url='sound/'+key
        body=''.join(para('@'+r[2]) for r in words if r[2])
        pieces.append(f"""<section><h3>{name}</h3><p>{note}</p>
          <audio controls preload="metadata" src="{url}.mp3" aria-label="{name}"></audio>
          <div class="pairlinks">{link(url+'.mp3','单独收听')}{link(url+'.both.srt','双语字幕')}</div>
          <div class="bonuswords">{body}</div></section>""")
    return f"""<section class="tries" id="interludes"><div class="kicker">十日篇</div><h2>停手的时候</h2>
        <div class="takes">{''.join(pieces)}</div></section>"""

def resources():
    refs=[
        ('https://one-piece.com/character/kuzan/','青雉 · 官方角色资料'),
        ('https://tsf-official.com/talent/takehito-koyasu/','子安武人 · 事务所试听'),
        ('https://one-piece.com/anime/227/index.html','第 227 话 · 青雉登场'),
        ('https://www.youtube.com/watch?v=AkZxc9MPVkM','青雉 · 游戏角色短片'),
        ('https://one-piece.com/character/Sakazuki/','赤犬 · 官方角色资料'),
        ('https://osawa-inc.co.jp/men/tachikifumihiko/','立木文彦 · 事务所试听'),
        ('https://one-piece.com/anime/474/index.html','第 474 话 · 流星火山'),
        ('https://www.youtube.com/watch?v=Xguw5urik0Q','赤犬 · 游戏角色短片')]
    labels=['青雉','赤犬']
    items=[]
    for j in range(2):
        urls=''.join(f'<a target="_blank" rel="noreferrer" href="{url}">{title} ↗</a>' for url,title in refs[4*j:4*j+4])
        items.append(f'<nav aria-label="{labels[j]}公开资料">{urls}</nav>')
    return f"""<section class="files credits" id="cast-reference"><h2>原版演职员与试听</h2>
    <p>原作动画中，青雉由子安武人配音，赤犬在大将时期由立木文彦配音。事务所公开样音可在各自的「ボイスサンプル」栏目收听，分别可选「壮年」和「セリフ1」。样音用于了解表演，内容与本剧台词不同。</p>
    {''.join(items)}
    <p>角色短片由万代南梦宫发布，收录在<a href="https://oppw4-20.bn-ent.net/movie/pv_character/" target="_blank" rel="noreferrer">《海贼无双 4》官网 ↗</a>。游戏中的人物造型与决斗的年代有别。</p>
    <p>本剧使用文字设计的两条日语合成声线。两位声优没有参与本剧。外部参考录音未用于生成声线或混入作品。</p></section>"""

def downloads_long():
    def files(items):return ''.join(f'<a href="{url}" download>{icon("down")}{title}</a>' for url,title in items)
    main=files([('sound/TenDays.mp3','十日篇 MP3'),('sound/TenDays.flac','24 位 FLAC'),
          ('sound/samples/TenDays-FX.mp3','无配乐 MP3'),('sound/samples/TenDays-Cast.mp3','人声 MP3'),
          *[('sound/TenDays.'+key+'.srt',text+' SRT') for key,text in [('zh','中文'),('ja','日文'),('both','双语')]]])
    layers=files([('sound/stems/TenDays-ME.flac','伴奏与拟音'),('sound/stems/TenDays-Cast.flac','双人声'),('script/TenDays.csv','配音表 CSV')])
    score=files([('sound/Crosscurrent.mp3','《侧流》 MP3'),('sound/Crosscurrent.mid','《侧流》 MIDI'),('sound/Undertow.mp3','《回流》 MP3'),('sound/Undertow.mid','《回流》 MIDI')])
    return f"""<section class="files"><h2>十日篇音频与字幕</h2>
        <p>三分三十一秒，十三段，二十四句对白。「人声」保留台词、呼吸与发力声。切换混音会保留进度。</p>
        <nav aria-label="十日篇下载">{main}</nav>
        <details><summary>配乐与录音素材</summary><p>两条分轨都从零秒开始，长 03′31″，48 kHz / 24 位 FLAC。录音表附每句的可用时长和表演提示。</p>
        <nav aria-label="十日篇分轨">{layers}</nav>
        <p>《侧流》为四场交手而写。头一段的拨弦跟着雪地里的脚步走，第二段用越来越短的节拍追着萨卡斯基渡海。</p>
        <audio controls preload="metadata" src="sound/Crosscurrent.mp3" aria-label="侧流 原创短组曲"></audio>
        <p>《回流》从第一声汽笛里取出三个音，到离港时交给钢琴。</p>
        <audio controls preload="metadata" aria-label="回流 原创配乐" src="sound/Undertow.mp3"></audio>
        <nav aria-label="配乐与乐谱">{score}</nav>
        <p>乐器音源来自 <a href="https://versilian-studios.com/vsco-community/" target="_blank" rel="noreferrer">Versilian Studios · VSCO 2 CE ↗</a>。</p>
        </details></section>"""

def render_player():
    edition(False)
    if (sound/'TenDays.mp3').exists():edition(True)

def edition(long):
    if long:
        name='TenDays'
        duration=211
        tag='十日篇'
        c,chapters=long_reading()
        modes=[('TenDays.mp3','全剧'),('samples/TenDays-FX.mp3','无配乐'),('samples/TenDays-Cast.mp3','人声')]
        other='radio.html'
        other_title='七段版'
        main='ten-days.html'
        shortcut='按 V 切换全剧与无配乐。'
    else:
        name='Whistle'
        duration=129
        tag='七段版'
        c,chapters=cues(),data('script/chapters-audio.json')
        modes=[('Whistle.mp3','新版'),('samples/FirstCast.mp3','初版'),('samples/Whistle-FX.mp3','无配乐')]
        other='ten-days.html'
        other_title='十日篇'
        main='radio.html'
        shortcut='按 V 切换新旧配音。'
    write_subtitles(c,name)
    buttons=''.join(f'<button type="button" data-track="{f}" aria-pressed="{str(i==0).lower()}">{label}</button>' for i,(f,label) in enumerate(modes))
    time=elapsed(duration)
    switch=f'<i></i><a href="{other}">{other_title} ↗</a>' if (sound/'TenDays.mp3').exists() else ''
    marks=''.join(segment(i,z) for i,z in enumerate(chapters))
    trans=''.join(quote(i,q) for i,q in enumerate(c))
    js=json.dumps(dict(cues=c,chapters=chapters),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    style='<link rel="stylesheet" href="radio.css">'
    links1=''.join('<a download href="sound/'+k+'">'+icon('down')+z+'</a>' for k,z in [
        ('Whistle.mp3','完整版 MP3'),('Whistle.wav','24 位 WAV'),('samples/Whistle-FX.mp3','无配乐 MP3'),
        ('Whistle.zh.srt','中文 SRT'),('Whistle.ja.srt','日文 SRT'),('Whistle.both.srt','双语 SRT')])
    stems=''.join(f'<a download href="sound/stems/{k}.flac">{icon("down")}{z}</a>' for k,z in [
        ('Kuzan','青雉'),('Sakazuki','赤犬'),('cast','双人声'),('action','动作'),('tide','环境'),('score','配乐')])
    short_files=f"""<section class="files"><h2>音频与字幕</h2>
<p>两版都是合成试配，均未使用原剧录音。新版重选了六句表演。切换版本会保留进度，点「重听本句」可以从同一句开头再听一遍。「无配乐」采用新版配音。</p>
<nav aria-label="音频与字幕下载">{links1}</nav>
<details><summary>听配乐与分轨</summary><p>《回流》为本篇原创配乐。单曲剪去了开场与决胜时的长停顿，尾声由钢琴接过汽笛的三声动机。</p>
<audio controls preload="metadata" aria-label="回流 原创配乐" src="sound/Undertow.mp3"></audio>
<nav aria-label="配乐下载"><a download href="sound/Undertow.mp3">{icon('down')} 配乐 MP3</a>
<a download href="sound/Undertow.mid">{icon('down')} 乐谱 MIDI</a></nav>
<p>下列分轨均从零秒对齐，时长 02′09″，48 kHz / 24 位 FLAC。两条单人声轨合起来即为双人声。</p>
<nav aria-label="无损分轨">{stems}</nav>
<p>另附一条去掉对白和喘息的配乐与拟音混音，方便重新录音。配音表列出了每句的入点、出点、日语原文、中文译文和表演提示。</p>
<nav aria-label="录音素材"><a download href="sound/stems/MusicEffects.flac">{icon('down')} 无人声伴奏 FLAC</a>
<a download href="script/Recording.csv">{icon('down')} 配音表 CSV</a><a download href="sound/samples/FirstCast.mp3">{icon('down')} 初版 MP3</a></nav>
<p>乐器音源来自 <a href="https://versilian-studios.com/vsco-community/" target="_blank" rel="noreferrer">Versilian Studios · VSCO 2 CE ↗</a>。</p>
</details></section>
"""
    emit(main,head('第十日的汽笛 · '+tag+'日语广播剧','phones',style)+f"""
<main id="main">
<section aria-label="日语广播剧播放器" class="booth"><div class="console">
    <div class="meta"><div class="radio-type"><i></i> {tag} <em> / </em> {time.replace(":","′")}″</div>
    <div class="choices" aria-label="混音" role="group">
    {buttons}
    </div></div>
    <h1>第十日的汽笛</h1>
    <p class="intro">青雉与赤犬的十日决斗 <span>·</span> 非官方同人 <span>·</span> 合成试配</p>
    <div class="rails">
    <audio id="program" controls preload="metadata" src="sound/{name}.mp3" aria-label="第十日的汽笛 · {tag}"></audio>
    <div class="deck" hidden>
      {waveform(name,duration)}
      <div class="transport">
      <div class="time"><time id="now">00:00</time> <span>/</span> {time}</div>
      <div class="controls">
        <button id="prev" aria-label="上一段">{icon('back')}</button>
        <button id="start" aria-label="播放">{icon('play')}{icon('pause')}</button>
        <button id="next" aria-label="下一段">{icon('next')}</button>
      </div>
      <button id="sync" aria-label="循环当前段" title="循环当前段" aria-pressed="false">
        <svg class="ic" aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.65" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M18 2l3 3-3 3M21 5H8a5 5 0 00-5 5M6 22l-3-3 3-3m-3 3h13a5 5 0 005-5"/></svg>
        <span>循环本段</span>
      </button></div></div>
    </div>
    <div class="readout" aria-label="当前字幕" aria-live="polite" aria-atomic="true">
       <span id="who">序</span><div><p id="zh" lang="zh">旧港。离岸的军舰鸣响汽笛。</p>
       <p id="ja" lang="ja">旧港。遠ざかる軍艦の汽笛。</p></div>
    </div>
    <div class="again"><button type="button" id="replay">重听本句</button><i></i><a href="#audition">试音室 {icon('phones')}</a>{switch}</div>
    <p id="warning" role="status"></p>
</div></section>
<div class="listenbody">
<div class="columns">
    <div class="reel{' extended' if long else ''}"><h2>{'十三段' if long else '七段'}</h2><ol>{marks}</ol></div>
    <section class="transcript"><div class="transcript-heading"><h2>对照听</h2>
    <button id="voices" aria-pressed="false">只看对白</button></div>
    <p class="tip">点击任意一句，从这里播放。{shortcut}</p><ol>{trans}</ol>
    </section>
</div>
{extras() if long else ""}
{audition(long)}
{downloads_long() if long else short_files}
{resources()}{notes()}</div></main>
{foot()}<script type="application/json" id="libretto">{js}</script><script src="radio.js"></script></body></html>""")
if __name__=='__main__':
    render()
    render_player()
