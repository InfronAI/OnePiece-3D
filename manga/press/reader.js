'use strict';
(()=>{
const $=id=>document.getElementById(id), $$=q=>Array.from(document.querySelectorAll(q));
const {pages:draft,words:script,live,takes,credits,art,photos,audio}=JSON.parse($('data').textContent);
$('data').remove();
let pages=live,words=takes,edition='Cast';
const N=pages.length, pad=i=>String(i).padStart(2,'0'), fmt=t=>pad(Math.floor(t/60))+':'+pad(Math.floor(t%60));
const ico=n=>'<svg class="icon" aria-hidden="true"><use href="#i-'+n+'"/></svg>';
const updateIcon=(el,s)=>{const use=el?.querySelector('use');if(use)use.setAttribute('href','#i-'+s)};
const sound=$('sound'), pop=$('pop'), inside=$('inside'), hear=$('play'), slider=$('seek');
let no=0, japanese=false, lettered=true;
const textLayer=()=>no?pages[no-1][japanese?'vertical':'ink']:'';
const plate=()=>'<img draggable="false" alt="'+(no?pages[no-1].day+' · '+pages[no-1].title:'半步 · 青雉与赤犬')+'" src="'+art[no]+'">'+textLayer();
const modes={Cast:['原句版','节目与动画原句 · 参考片喊招',236],JP:['试配版','合成对白 · 参考片喊招',236],Field:['现场版','仅喊招、音效与配乐',236],Action:['八招选段','仅参考片喊招 · 64 秒',64.52]};
let track='Cast', cut=null, whole=0, endTimer=0, launch=0;
function url(asset){
    if(!asset.startsWith('data:')) return asset;
    const b=atob(asset.slice(asset.indexOf(',')+1)), bytes=new Uint8Array(b.length);
    for(let i=0;i<b.length;++i)bytes[i]=b.charCodeAt(i);
    return URL.createObjectURL(new Blob([bytes],{type:'audio/mpeg'}));
}
function isPlaying(code){return !sound.paused && !sound.ended && (!code || cut?.key===code)}
function total(){return modes[track][2]}
function progress(){
    const p=sound.currentTime||0;
    if(track!=='Action'&&sound.readyState>0)whole=p;
    slider.value=p;slider.style.setProperty('--percent',100*p/total()+'%');
    $('current').textContent=fmt(p);
    slider.setAttribute('aria-valuetext',fmt(p)+' / '+fmt(total()));
}
function transport(){
    const playing=isPlaying();
    updateIcon(hear,playing?'pause':'play');
    hear.setAttribute('aria-label',playing?'暂停声音':'播放广播剧');
    $('track').textContent=cut?.title||(track==='Action'?'八招连听':'半步 · 全剧');
    $('mix').value=track;
    $('mixname').textContent=modes[track][0];$('voiceNote').textContent=modes[track][1];
    slider.max=total();$('duration').textContent=fmt(total());
    for (const el of $$('[data-line],[data-cast]')){
        const on=isPlaying(el.dataset.line||el.dataset.cast);
        el.setAttribute('aria-pressed',String(on));updateIcon(el,on?'pause':'play');
    }
    const here=isPlaying('p'+no);
    const text=here?'暂停本页':'听本页';
    $('quickHear').innerHTML=$('segment').innerHTML=ico(here?'pause':'play')+text;
    $('quickHear').setAttribute('aria-label',text);
    if($('zClip'))$('zClip').innerHTML=ico(here?'pause':'head')+text;
    const which=no>=18?'tenth':'bridge';
    $('battle').textContent=isPlaying(which)?'暂停交锋':(no>=18?'听第十日':'听完整交锋');
    $('single').innerHTML=ico(isPlaying('port')?'pause':'head')+(isPlaying('port')?'暂停开场':'试听开场');
    progress();
}
function alertUser(str){
    $('notice').hidden=!str;$('notice').textContent=str;
}
function select(t,at=0){
    if(t!==track||!sound.src){
        const was=track;
        if(was!=='Action'&&sound.readyState>0)whole=sound.currentTime;
        sound.pause();track=t;
        if((t==='JP'||t==='Cast')&&edition!==t){
            edition=t;pages=t==='JP'?draft:live;words=t==='JP'?script:takes;
            if(no){
                $('synopsis').textContent=pages[no-1].note;
                for(const node of $$('.plate .ink'))node.outerHTML=textLayer();
                fillLines();
            }
        }
        if(audio[t].startsWith('data:'))audio[t]=url(audio[t]);
        sound.src=audio[t];
    }
    sound.currentTime=Math.min(Math.max(at,0),total());
    transport();
}
function clipEnd(){
    clearTimeout(endTimer);
    if(!cut||!isPlaying())return;
    const sec=cut.to-sound.currentTime;
    if(sec<=.018){
        sound.pause();cut=null;transport();
    } else endTimer=setTimeout(clipEnd,Math.max(19,sec*995));
}
async function play(){
    const rev=++launch;
    alertUser('');
    try{await sound.play();if(rev===launch){clipEnd();transport()}}
    catch(e){if(e.name!=='AbortError'&&rev===launch)alertUser('音频暂时无法播放。请用浏览器打开单文件版。')}
}
function pause(){++launch;clearTimeout(endTimer);sound.pause();transport()}
function toggle(){
    if(isPlaying())return pause();
    if(sound.ended||sound.currentTime>=total()-.025){cut=null;sound.currentTime=0}
    play();
}
function swap(t){
    if(t===track&&!cut)return;
    const resume=isPlaying(),pos=track==='Action'?whole:sound.currentTime;
    cut=null;select(t,t==='Action'?0:pos);
    if(resume)play();
}
function part(key,from,to,title,force=false){
    if(cut?.key===key){toggle();return}
    const t=force===true||track==='Action'?edition:track;
    cut={key,from,to,title};select(t,from);play();
}
function pageClip(){
    const p=pages[no-1];
    if(!p)return;
    part('p'+no,p.a,p.b,'第 '+pad(no)+' 页 · '+p.title);
}
function lineClip(k){
    const w=words[k];
    // For a muted spoken line in the alternate mix, explicitly audition the dialogue version.
    const canonical=w.source!=='参考片喊招';
    part(k,Math.max(0,w.start-.025),Math.min(236,w.end+.006),w.who+' · '+w.source,canonical);
}
function switchToAction(){
    if(track==='Action'){toggle();return}
    cut=null;select('Action',0);play();
}
function again(){
    cut=null;select(track==='Field'?'Field':edition,0);play();
}
$('single').onclick=()=>part('port',0,14.8,'旧港 · 开场对白',true);
$('quickHear').onclick=$('segment').onclick=pageClip;
$('battle').onclick=()=>no>=18?part('tenth',151.82,210.38,'第十日 · 全段'):part('bridge',133.7,151.82,'第九夜 · 全段');
hear.onclick=toggle;$('restart').onclick=again;
$('mix').onchange=e=>swap(e.target.value);
slider.oninput=e=>{cut=null;clearTimeout(endTimer);sound.currentTime=Number(e.target.value);transport()};
sound.addEventListener('loadedmetadata',transport);
sound.addEventListener('playing',()=>{transport();clipEnd()});
sound.addEventListener('timeupdate',()=>{progress();if(cut&&sound.currentTime>=cut.to-.01)clipEnd()});
sound.addEventListener('pause',transport);
sound.addEventListener('ended',()=>{cut=null;transport()});
sound.addEventListener('error',()=>alertUser('音频载入失败，请打开单文件版重试。'));
function lineRow(k){
    const w=words[k];
    const tag='<small class="from">'+w.source+'</small>';
    const short=pages[no-1].lines.length>2;
    return '<button class="utter '+k[0]+'" data-line="'+k+'" aria-label="试听'+w.who+'，'+w.zh+'，'+w.source+'"><span class="who">'+w.who+(short?tag:'')+'</span><span class="words">'+w.zh+
      (japanese?'<span class="jp" lang="ja">'+w.ja+'</span>':'')+
      (short?'':tag)+'</span><span class="listen">'+ico('play')+'</span></button>';
}
function fillLines(){
    if(!no)return;
    const p=pages[no-1];
    $('translation').hidden=!p.lines.length&&!p.ink.includes('<rect');
    $('translation').textContent=japanese?'切回中文':'日文竖排';
    if($('zLang')){
        $('zLang').hidden=$('translation').hidden;
        $('zLang').textContent=japanese?'中文':'日文';
        $('zLang').setAttribute('aria-label',$('translation').textContent);
    }
    $('translation').setAttribute('aria-pressed',String(japanese));
    $('story').classList.toggle('many',p.lines.length>2);
    $('lines').innerHTML=p.lines.map(lineRow).join('');
    transport();
}
function language(){
    if(!no||$('translation').hidden)return;
    japanese=!japanese;lettered=true;
    for(const node of $$('.plate .ink'))node.outerHTML=textLayer();
    setLetter();fillLines();
}
$('translation').onclick=language;
function setLetter(){
    document.body.classList.toggle('plain',!lettered);
    const l=lettered?'隐藏对白':'显示对白',b=$('letter');
    b.setAttribute('aria-pressed',String(lettered));b.setAttribute('aria-label',l);b.title=l;
    if($('zLetter'))$('zLetter').textContent=l;
}
function toggleLetter(){lettered=!lettered;setLetter()}
$('letter').onclick=toggleLetter;
function move(i,fromURL=false){
    if(!Number.isInteger(i)||i<0||i>N)return;
    no=i;
    const p=pages[i-1],z=pop.open&&pop.classList.contains('zoom');
    if(pop.open&&!z)pop.close();
    document.body.classList.toggle('reading',!!i);
    if(!fromURL){
        const h=no?'#p'+pad(no):'#cover';
        try{history.replaceState(null,'',h)}catch(e){if(location.hash!==h) location.hash=h}
    }
    document.title=(i?p.day+' · '+p.title+' ｜ ':'')+'半步 · 庞克哈萨德的十日';
    $('openZoom').innerHTML=plate();
    $('letter').hidden=!i;
    $('hero').hidden=!!i;$('story').hidden=!i;$('mobileTurn').hidden=!i;
    if(i){
        $('part').innerHTML='<i></i>'+p.day+'<span>/</span>'+fmt(p.a);
        $('title').textContent=p.title;
        $('num').innerHTML='<b>'+pad(no)+'</b> / '+N;
        $('synopsis').textContent=p.note;
        $('chapters').innerHTML=ico('grid')+'目录';
        $('mList').textContent=pad(no)+' / '+N;
        $('mBack').innerHTML=$('back').innerHTML=ico('prev')+(i===1?'封面':'上一页');
        $('mNext').innerHTML=$('forward').innerHTML=(i===N?'人物后记':'下一页')+ico('next');
        $('battle').hidden=i<14||i>22;
        fillLines();
    }
    setLetter();
    if(z)zoomBody();else window.scrollTo(0,0);
}
function prev(){if(no>0)move(no-1)}
function next(){if(no===N){bio();return}move(no+1)}
const getIndex=()=>/^#p(0?[1-9]|1\d|2[0-4])$/.test(location.hash)?Number(location.hash.slice(2)):0;
window.addEventListener('hashchange',()=>move(getIndex(),true));
$('start').onclick=()=>move(1);$('home').onclick=()=>move(0);
$('forward').onclick=$('mNext').onclick=next;$('back').onclick=$('mBack').onclick=prev;
function show(title,data,mode=''){
    pop.className=mode;
    $('dialogName').textContent=title;inside.innerHTML=data;
    if(!pop.open)pop.showModal();
    pop.scrollTop=0;
}
function shelf(){
    show('目录','<div class="intro"><p class="info">分格从右往左读。方向键翻页，J 切换中日文，D 隐藏对白。</p><button class="pill" data-go="0">封面</button></div><div class="jumpgrid">'+
      pages.map(p=>'<button data-go="'+p.no+'" '+(p.no===no?'aria-current="page"':'')+'><i>'+pad(p.no)+'</i><span>'+p.day+'</span>'+p.title+'</button>').join('')+'</div>');
}
function bio(){
    const who=(k,n,t,l,x)=>'<div class="bio"><img class="full" src="'+photos[k]+'" alt="'+n+'全身设定图"><div class="ident"><img class="face" src="'+photos[k+"Face"]+'" alt="'+n+'头像"><div><h3>'+n+'</h3><small>'+t+'</small></div></div><p class="info">'+x+'</p><a href="https://one-piece.com/character/'+k+'/" target="_blank" rel="noreferrer">官方角色页 ↗</a><br><button class="pill" data-go="'+l+'">看正文第 '+l+' 页 '+ico('next')+'</button></div>';
    show('此刻的两人','<div class="people">'+
      who('kuzan','库赞','青雉　/　クザン',24,'针织帽、圆镜和下巴上的短须。冰藏在左边的长靴里。')+
      who('Sakazuki','萨卡斯基','赤犬　/　サカズキ',23,'白色元帅服，黑手套。旧伤从军帽下露出来。')+'</div><small class="credit">本页全身图与头像来自 ONE PIECE.com。正文画稿、分镜和补写情节为非官方同人创作。<br>© 尾田栄一郎／集英社・フジテレビ・東映アニメーション</small>');
}

function sources(){
    const auditions=['K1','S2','K10','S11','S6','K7','S16','K15'];
    const strikes=Object.keys(takes).filter(k=>takes[k].source==='参考片喊招');
    const group=keys=>'<div class="sourceTable">'+keys.map(k=>{
        const w=takes[k],page=live.find(p=>p.lines.includes(k));
        return '<button data-cast="'+k+'" aria-label="试听原句，'+w.who+'，'+w.zh+'"><span class="listen">'+ico('play')+'</span><span>'+w.zh+'<small>'+w.who+' · '+w.source+' · 第 '+pad(page.no)+' 页</small></span><time>'+fmt(w.start)+'</time></button>'
    }).join('')+'</div>';
    show('对白与录音','<div class="intro"><h3>原句版</h3><button class="pill" id="livePlay">'+ico('head')+'听完整原句版</button></div>'+
    '<p class="info">23 句对白剪自两期角色综艺和四段动画，另有 8 句参考片喊招。本版未使用合成人声。点选单句，听它和现场声音一起响起。<br>动画及综艺里，库赞由子安武人配音，萨卡斯基由立木文彦配音。这里的交锋由不同场合的录音重新编排，两位声优没有为本篇新录台词。</p>'+
    group(auditions)+
    '<div class="intro"><h3>八声喊招</h3><button class="pill" id="sample">'+ico('head')+'八招连听</button></div>'+
    '<p class="info">这八句都取自指定的对战参考片。原片未提供可核实的表演者署名。</p>'+group(strikes)+
    '<div class="intro"><h3>其他版本</h3></div><p class="info">试配版保留补写的 20 句合成对白与 8 句参考片喊招。现场版只留喊招、音效和配乐。底栏切换原句版和试配版时，页内文字跟着你的选择切换。声音不会自动翻页。</p>'+
    '<details><summary>录音来源与制作说明</summary><ul class="creditsList">'+[1,4,0,13,10,12,7].map(n=>'<li><a href="'+credits[n][2]+'" target="_blank" rel="noreferrer">'+credits[n][1]+' ↗</a></li>').join('')+'</ul>'+
    '<small class="credit">《半步》是非官方同人漫画与广播剧。封面和正文为 AI 生成的静态画稿。配乐和拟音为本篇制作。乐器采样来自 <a href="https://versilian-studios.com/vsco-community/" target="_blank" rel="noreferrer">VSCO 2 Community Edition</a>。未克隆声优，片段保留原速和原调。</small></details>');
    $('sample').onclick=()=>{pop.close();switchToAction()};
    $('livePlay').onclick=()=>{pop.close();cut=null;select('Cast',0);play()};
    transport();
}
function zoomBody(){
    const title=no?pad(no)+'　'+pages[no-1].title:'半步';
    show(title,'<div id="zoomScroll"><button class="plate" id="enlarge" aria-label="切换放大倍率">'+plate()+'</button></div><div class="tray"><button id="zPrev" '+(!no?'disabled':'')+'>'+ico('prev')+'上一页</button>'+
    (no?'<button id="zLetter">隐藏对白</button><button id="zLang">日文</button><button id="zClip">'+ico('head')+(isPlaying('p'+no)?'暂停本页':'听本页')+'</button>':'')+
    '<button id="zNext">'+(no===N?'人物后记':'下一页')+ico('next')+'</button></div>','zoom');
    $('zNext').onclick=next;$('zPrev').onclick=prev;
    if(no){$('zLetter').onclick=toggleLetter;$('zClip').onclick=pageClip;$('zLang').onclick=language;setLetter();fillLines()}
    $('enlarge').onclick=e=>{
        const r=$('enlarge').getBoundingClientRect(),s=$('zoomScroll'),xp=e.detail?(e.clientX-r.left)/r.width:.5,yp=e.detail?(e.clientY-r.top)/r.height:.5;
        $('enlarge').classList.toggle('large');
        s.scrollLeft=xp*s.scrollWidth-s.clientWidth/2;s.scrollTop=yp*s.scrollHeight-s.clientHeight/2;
    }
}
$('shelf').onclick=$('mList').onclick=$('chapters').onclick=shelf;
$('people').onclick=bio;$('sources').onclick=sources;
$('openZoom').onclick=$('zoomButton').onclick=zoomBody;
$('close').onclick=()=>pop.close();
pop.addEventListener('click',e=>{if(e.target===pop){const r=pop.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)pop.close()}});
document.addEventListener('click',e=>{
    const b=e.target.closest('[data-go],[data-line],[data-cast]');
    if(!b)return;
    if(b.dataset.go!=null)move(Number(b.dataset.go));
    if(b.dataset.line)lineClip(b.dataset.line);
    if(b.dataset.cast){
        if(track!=='Cast'){cut=null;select('Cast',whole)}
        lineClip(b.dataset.cast)
    }
});
document.addEventListener('keydown',e=>{
    if(e.altKey||e.metaKey||e.ctrlKey||e.target.matches('input,select,textarea'))return;
    if(pop.open&&pop.className!=='zoom')return;
    if(e.key==='ArrowLeft'){e.preventDefault();prev()}
    if(e.key==='ArrowRight'){e.preventDefault();next()}
    if(e.key===' '&&!e.target.closest('button,a')){e.preventDefault();toggle()}
    if((e.key==='d'||e.key==='D')&&no)toggleLetter();
    if((e.key==='j'||e.key==='J')&&no)language();
});
move(getIndex(),true);select('Cast');
})();
