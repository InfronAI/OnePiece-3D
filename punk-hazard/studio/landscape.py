"""Build a local screening room and a fixed-camera, before/after geography view."""
import sys
from book import *
sys.path.insert(0,str(R/'world'))
from shoot import STEPS,TRACKS,MAXTIME
from listening import render_player
def second(t):return f'{int(t)//60:02}:{int(t)%60:02}'+('.5' if t%1 else '')
def chapters():
    copy=[
        '汽笛远了。码头的铁环突然绷直，接着是冰层在水下开裂的声音。',
        '冷却管破裂，火弹砸穿地层。潮水从港湾倒灌，冲到研究所的桥下。',
        '霜从西岸爬上管桥，熔岩从东岸逼近。蒸汽喷出接缝，整座桥从中折断。',
        '烧红的锚链在水下折返。冰层先裂开，天亮以后，半截烟囱才倒下去。']
    out=''
    for j,(a,l,ja) in enumerate(TRACKS):
        name=l.split('　')[0]
        start=[0,4,11,15][j]
        stop=[4,11,15,len(STEPS)][j]
        marks=''.join(f'<button type="button" data-cue="{k}"><time>{second(t)}</time><span>{z.split("　")[-1]}</span></button>' for k,(t,z) in enumerate(STEPS[start:stop],start))
        out+=f"""<section class="sequence"><h3>{name}</h3><p>{copy[j]}</p><div class="cuts">{marks}</div></section>"""
    return out
def movie():
    detail=json.dumps(dict(locations=TRACKS,shots=STEPS,max=MAXTIME),ensure_ascii=False)
    style='<link rel="stylesheet" href="island.css">'
    source='world/Drift.mp4'
    downloads=''.join(f'<a href="world/{path}" download>{icon("down")}{label}</a>' for path,label in [
        ('Drift.mp4','影片 MP4'),('Drift.zh.srt','中文时间字幕'),('Drift.ja.srt','日文时间字幕'),
        ('Coast.flac','无损混音'),('Dawn.mp3','《海峡初生》配乐'),('Dawn.mid','配乐 MIDI')])
    emit('island.html',head('海峡初生 · 三维环境短片','isle',style)+f"""
<main id="main">
<div class="screening">
<div class="showing">
<div class="showhead"><h1>海峡初生</h1><p>三维环境短片 <i>·</i> 01′12″ <i>·</i> 无对白</p></div>
<div class="screen" id="screen">
<video id="drift" src="{source}" poster="world/Horizon.jpg" playsinline controls preload="metadata" aria-label="海峡初生，无对白三维短片"></video>
</div>
<div class="filmstrip">
<div class="counter"><i id="n">01</i><label for="cut" id="label">离港</label><span aria-hidden="true"></span>
<select id="cut" aria-label="跳转镜头">{"".join(f'<option value="{idx}">{idx+1:02}　{label}</option>' for idx,(_,label) in enumerate(STEPS))}</select></div>
<div class="ride">
<button id="left" aria-label="上一个镜头">{icon('back')}</button>
<button id="repeat" aria-pressed="false">循环单镜</button>
<button id="right" aria-label="下一个镜头">{icon('next')}</button>
</div>
<div class="captions"><label for="days">日次</label><select id="days"><option value="0">中文</option><option value="1">日文</option><option value="-1">关</option></select></div>
</div><p class="screen-error" role="status"></p>
</div></div>
<article class="record">
<div class="foreword"><div><span class="smallcaps">十日　/　二十镜</span><h2>岛上留下了什么？</h2></div>
<p>一艘汽船驶出旧港。十天后它回来时，两座起重机只剩一座，原先通往研究所的路上已经可以行船。</p></div>
<div class="movements">{chapters()}</div>
<section class="difference">
<div class="duet"><h2>同一个机位</h2><p>左右拖动，比较旧港与海峡。</p></div>
<div class="chart" id="compare">
<img src="world/After.jpg" width="1920" height="1080" alt="第十日，冰封的西岸与熔岩汇聚的东岸间，海峡通向外海。" loading="lazy">
<div class="then"><img src="world/Before.jpg" width="1920" height="1080" alt="开战前，旧港两座起重机后方，管桥连通岛心的研究设施。" loading="lazy"></div>
<b>第一日</b><b>第十日</b>
<div class="divider" aria-hidden="true"><span><svg width="24" height="18" viewBox="0 0 24 18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="m8 4-5 5 5 5m8-10 5 5-5 5"/></svg></span></div>
<input type="range" id="survey" min="0" max="100" value="50" aria-label="第一日画面所占比例">
</div>
</section>
<section class="material">
<h2>影片与原声</h2><p>《海峡初生》使用独立的配乐和环境音，画面中没有人物。影片内含可选的中、日文日期字幕。</p>
<nav aria-label="影片与音乐下载">{downloads}</nav></section>
<details class="notes">
<summary>这座岛是怎样建成的？</summary>
<p>岛屿的东、西两岸使用同一张动态高度图。码头、圆顶、管架、起重机和红白烟囱均以三维几何体搭建。海面会反射对岸的熔岩，烟雾按场景深度遮挡。汽船离港和返航时，船首的浪与尾流随航向变化。水下镜头沿用码头上同样大小的铁环。水泡沿着发热的铁环升起，冰面从受力点向外开裂。两张对照图沿用同一机位、焦距和光线。</p>
<p>《ONE PIECE》的{ref('manga','漫画第 67 卷梗概')}交代了岛上冰与火共存的景象。这里的建筑分布、海峡成因与十天中的先后经过是创作设想。本片是独立的非官方环境短片。</p>
<p>作曲与拟音采用独立时间线。管弦乐采样来自 <a href="https://versilian-studios.com/vsco-community/" rel="noopener noreferrer" target="_blank">VSCO 2 CE ↗</a>，配器和动作音效的制作方法随项目一同提供。</p></details>
</article>
</main>
{foot()}
<script id="cueData" type="application/json">{detail}</script>
<script src="island.js"></script></body></html>""")
if __name__=='__main__':
    assert (R/'world/Drift.mp4').is_file()
    render()
    render_player()
    movie()
