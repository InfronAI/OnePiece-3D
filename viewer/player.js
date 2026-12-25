"use strict";

const el = id => document.getElementById(id);
const film = el('film'), other = el('other'), list = el('list'), screenBox=el('screen');
const pad = n => String(n).padStart(2,'0');
const clamp = (v,lo,hi) => Math.max(lo,Math.min(hi,v));
const versions={anime:'动画成片',render:'3D 预演'};
const opposite=()=>version==='anime'?'render':'anime';
const label=()=>id+'-'+(admiralVisible()&&data?.opBoard?'op-':actionVisible()?'action-':version==='anime'?'anime-':'');
const voiced=()=>!!data.jp&&el('language').value!=='score';
const admiralCut=()=>!!data?.jpOP&&!/^(old|v2|v3)-/.test(el('language').value);
const actionCut=()=>!!data?.jpV3&&!/^(old|v2)-/.test(el('language').value);
const jpSource=compact=>{
  const suffix=compact?'Print':'';
  if(admiralCut())return voiced()?(data['jpOP'+suffix]||data.jpOP):(data['meV3'+suffix]||data.jpOP);
  if(actionCut())return data[(voiced()?'jpV3':'meV3')+suffix];
  if(!voiced())return compact?data.print:data.anime;
  return (!el('language').value.startsWith('old-')&&data['jpV2'+suffix])||data['jp'+suffix];
};
const sourceOf=kind=>'out/'+(kind==='anime'?jpSource(false)+(admiralVisible()?'?v=9':''):data.file);
const compactSource=()=>jpSource(true);
const admiralVisible=()=>version==='anime'&&admiralCut();
const actionVisible=()=>version==='anime'&&actionCut();
const editionName=()=>admiralVisible()?'青雉对赤犬 · 原声版':actionVisible()?'动作修订版':versions[version];
const graphKey=()=>actionVisible()?'action':version;
const compareMode=()=>el('compare').value;
let id, data, version='anime', active=-1, frame=0, loopShot=null, animation=0;
let fileURL='', fileName='', lastManualScroll=-Infinity, userScroll=false;
let sideBySide=false, difference=false, leftAudio=false, muted=false, switching=false, loading=false;
let seekOnLoad=0, resumeOnLoad=false, poster=true, zoom=false, interval=[0,1];
const control=(name,yes)=>(typeof name==='string'?el(name):name).setAttribute('aria-pressed',String(yes));
const icon=(id,name)=>el(id).querySelector('use').setAttribute('href','#i-'+name);

function tc(f,sub=true){
  const whole=Math.floor(f/data.fps);
  return pad(Math.floor(whole/60))+":"+pad(whole%60)+(sub?":"+pad(f%data.fps):"");
}
function fail(message=""){
  el('problem').hidden=!message;
  el('problem').textContent=message;
}
function moveToActive(){
  const node=list.querySelector('[aria-current=true]');
  if(!node)return;
  const y=node.getBoundingClientRect().top-list.getBoundingClientRect().top;
  if(y<0 || y+node.offsetHeight>list.clientHeight-4)list.scrollTop+=y-list.clientHeight*.35;
}

function buildList(){
  list.replaceChildren();
  el('ticks').replaceChildren();
  let last="";
  const size=Math.ceil(data.shots.length/5);
  for(const [index,shot] of data.shots.entries()){
    const chapter=shot.chapter!==last;
    if(chapter){
      last=shot.chapter;
      const group=document.createElement('div');
      group.className='group';
      group.textContent=last;
      list.append(group);
    }
    const button=document.createElement("button");
    button.className="item";
    button.setAttribute('aria-label',pad(index+1)+' '+shot.title+' '+tc(shot.first));
    const thumb=document.createElement('span');
    thumb.className='thumb';
    thumb.style.backgroundImage='url("out/'+label()+'board.jpg")';
    thumb.style.backgroundSize='500% '+100*size+'%';
    thumb.style.backgroundPosition=(index%5)*25+'% '+100*Math.floor(index/5)/Math.max(1,size-1)+'%';
    const info=document.createElement('span');
    const title=document.createElement('b');
    title.textContent=shot.title;
    const clock=document.createElement('span');
    clock.className="clock";clock.textContent=tc(shot.first);
    info.append(title,clock);
    const num=document.createElement('small');num.className='num';num.textContent=pad(index+1);
    button.append(thumb,info,num);
    button.onclick=()=>{
      lastManualScroll=-Infinity;
      go(shot.first);
      if(window.matchMedia('(max-width:790px)').matches&&!document.fullscreenElement)
        el('player').scrollIntoView({block:'start'});
    };
    list.append(button);
    const tick=document.createElement('i');
    tick.style.left=(100*shot.first/data.frames)+'%';
    if(chapter)tick.className='chapter';
    el('ticks').append(tick);
  }
}

// Match the display to the same half-open ranges as the editor's frame table.
function describeSource(){
  const elem=el('source');
  elem.title='素材编号和 24 帧/秒源片中的帧号';
  if(version==='render'){
    elem.title='三维场景编号';
    elem.textContent='3D / '+data.shots[active].scene;
    return;
  }
  const run=data.runs.find(r=>r[0]<=frame && frame<r[0]+r[2].length);
  if(!run || run[1]==='-'){elem.textContent='黑场';return;}
  const local=run[2][frame-run[0]], pos=data.positions?.[frame];
  const tag=run[1]==='geometry'?'3D':run[1];
  const number=pos===undefined?String(local).padStart(3,'0'):pos.toFixed(2);
  const stage=data.staging?.find(([start,end])=>start<=frame&&frame<end);
  const [,,role,module,info='']=stage||[];
  const back=data.backgrounds?.[frame];
  const sample=pos===undefined?tag+' 第 '+local+' 帧':
    tag+' 第 '+Math.floor(pos)+' 至 '+Math.ceil(pos)+' 帧之间的 '+Math.round((pos%1)*100)+'% 处';
  if(role==='ink'){
    elem.title=info+'曝光由 film/impacts.csv 控制，图形由 engine/'+module+'.metal 绘制。';
    elem.textContent='冲击光 · 第 '+frame+' 帧';
    return;
  }
  if(admiralVisible()){
    elem.title='纯 2D 赛璐璐作画（60Hz 光流插帧 + Metal 冲击闪帧）· '+sample;
    elem.textContent='2D 作画 · '+tag+' · '+number;
    return;
  }
  if(role==='backdrop'||role==='tint'){
    elem.title=info+' '+sample+'。合成模块为 '+module+'。';
    elem.textContent='3D / '+(role==='tint'?'取色':'底景')+' '+tag+' · '+number;
    return;
  }
  if(back){
    elem.title=info+'前景取自 '+sample+'，底图取自 '+back[0]+' 第 '+back[1]+' 帧。';
    const plate=(back[0]===tag?'':back[0]+' · ')+String(back[1]).padStart(3,'0');
    elem.textContent=tag+' · '+number+' + '+plate;
  }else{
    elem.title=info+(run[1]==='geometry'?'短片三维场景第 '+local+' 帧':sample+'（24 帧/秒）');
    elem.textContent=tag+' · '+number;
  }
  if(module)elem.title+=' 合成模块为 '+module+'。';
}

function subtitle(){
  const lang=el('language').value.replace(/^(old|v2|v3)-/,'');
  const pool=admiralVisible()&&data.dialogueOP?data.dialogueOP:data.dialogue;
  const cue=version==='anime'&&!poster&&['zh','ja'].includes(lang)
    &&pool?.find(c=>frame>=c.first&&frame<c.end);
  const sub=el('subtitle');
  sub.hidden=!cue;
  sub.lang=lang==='ja'?'ja':'zh-CN';
  sub.textContent=cue?cue[lang]:'';
}

function showFrame(next){
  frame=clamp(Math.floor(next),0,data.frames-1);
  el("seek").value=frame;
  el("seek").setAttribute('aria-valuetext',tc(frame));
  el("fill").style.width=100*frame/(data.frames-1)+'%';
  el("tc").textContent=tc(frame);
  if(document.activeElement!==el('frame'))el('frame').value=frame;
  const i=data.shots.findIndex(x=>frame<x.end);
  if(i!==active){
    active=i;
    const shot=data.shots[i];
    el("shot").textContent=pad(i+1)+"  /  "+shot.chapter;
    el("title").textContent=shot.title;
    el("action").textContent=version==='anime'?data.notes[shot.scene]:shot.action+'。';
    list.querySelector('[aria-current=true]')?.removeAttribute('aria-current');
    list.querySelectorAll('button')[i].setAttribute('aria-current','true');
    if(!userScroll && performance.now()-lastManualScroll>2800)moveToActive();
    if(zoom)drawGraph();
  }
  describeSource();
  subtitle();
  updateGraphCursor();
}

function routeAudio(){
  film.muted=muted||leftAudio;
  other.muted=muted||!leftAudio;
  icon('volume',muted?'mute':'sound');
  control('volume',muted);
  control('audioSource',leftAudio);
}

function exactTime(tick){return (tick+.35)/data.fps;}
function align(force=false,t=null){
  if(other.hidden || other.readyState<1 || !Number.isFinite(other.duration))return;
  const time=t??(film.paused?exactTime(frame):film.currentTime);
  const at=clamp(time,0,Math.max(0,other.duration-.004));
  const drift=at-other.currentTime;
  const end=time>=other.duration;
  if(force || (!other.seeking&&Math.abs(drift)>(film.paused ? .23 : 4.4)/data.fps)){
    other.currentTime=at;
  }
  if(film.paused||end||film.ended){
    other.pause();
    other.playbackRate=film.playbackRate;
  }else{
    const fine=(Math.abs(drift)>.45/data.fps && !force && !other.seeking)?clamp(1+drift*.78,.95,1.05):1;
    const rate=clamp(film.playbackRate*fine,.25,2.08);
    if(Math.abs(other.playbackRate-rate)>.003)other.playbackRate=rate;
    if(other.paused)other.play().catch(()=>{});
  }
}
function hidePoster(){
  poster=false;
  el('start').hidden=true;
  film.removeAttribute('poster');
}
function go(f,followLoop=true){
  if(!Number.isFinite(f))return;
  const dest=clamp(Math.round(f),0,data.frames-1);
  hidePoster();
  showFrame(dest);
  if(loopShot && followLoop)loopShot=data.shots[active];
  if(loading||film.readyState<1){seekOnLoad=dest;return;}
  film.currentTime=exactTime(dest);
  align(true,exactTime(dest));
}
function play(){
  if(loading){resumeOnLoad=true;return;}
  if(film.ended || frame===data.frames-1)go(loopShot?loopShot.first:0);
  hidePoster();
  film.play().catch(e=>{
    if(e.name!=="AbortError")fail("无法播放，请检查浏览器的本地视频支持，或直接打开 out 目录中的 MP4 文件。");
  });
}
function pause(){
  resumeOnLoad=false;
  film.pause();other.pause();
}
function toggle(){(loading?resumeOnLoad:!film.paused)?pause():play();}
function update(){
  if(film.paused || loading)return;
  if(!film.seeking){
    const n=Math.floor(film.currentTime*data.fps+1e-5);
    if(loopShot && n>=loopShot.end)go(loopShot.first,false);
    else if(n!==frame)showFrame(n);
    align();
  }
  animation=requestAnimationFrame(update);
}

function layout(){
  const has=!other.hidden;
  const diff=has&&difference;
  const paired=has&&sideBySide&&!diff;
  screenBox.classList.toggle('pair',paired);
  screenBox.classList.toggle('difference',diff);
  control('diff',diff);
  const vertical=paired&&window.matchMedia('(max-width:660px)').matches&&!document.fullscreenElement;
  screenBox.classList.toggle('vertical',vertical);
  const factor=paired?(vertical ? .5 : 2):1;
  screenBox.style.aspectRatio=String(factor*data.width)+'/'+data.height;
  el('layout').hidden=!has;
  el('layout').textContent=paired?'划线':'并排';
  control('layout',paired);
  el('divider').hidden=el('wipe').hidden=!has||paired||diff;
  el('comparisonControls').hidden=el('leftLabel').hidden=el('rightLabel').hidden=!has;
  el('audioSource').hidden=compareMode()==='motion';
  const positions=vertical?['上方','下方']:['左侧','右侧'];
  el('refname').textContent=has?
    positions[0]+' · '+el('leftLabel').textContent+'　/　'+positions[1]+' · '+editionName():'';
  if(diff)el('refname').textContent='相同区域呈黑色，建议暂停单步检查。';
  el('audioSource').textContent='听'+positions[Number(leftAudio)]+'声音';
}
function compare(){
  const mode=compareMode();
  other.pause();
  leftAudio=false;
  other.hidden=!mode;
  fail();
  if(mode){
    const choices={
      prev:admiralVisible()?['原创角色第三版','out/'+data.jpV3]:actionVisible()?['第二版','out/'+data.jpV2]:['动作修订版','out/'+data.jpV3],
      motion:['动作参考','out/'+data.motion],
      print:['HEVC 放映版',compactSource()?'out/'+compactSource():''],
      alternate:[versions[opposite()],sourceOf(opposite())],
      reference:['原片',data.reference],
      local:[fileName,fileURL]
    };
    const [title,url]=choices[mode];
    if(!url){el('compare').value='';compare();return;}
    el('leftLabel').textContent=title;
    el('rightLabel').textContent=editionName();
    if(poster)go(frame);
    other.src=url;
  }else{
    difference=false;
    other.removeAttribute('src');
  }
  routeAudio();
  layout();
  other.load();
}
function change(which,next=version){
  const replace=which===id;
  const at=replace?frame:0;
  const playing=replace&&(!film.paused||resumeOnLoad);
  const scrollTop=replace?list.scrollTop:0;
  const keepPoster=!replace||poster;
  switching=loading=true;
  pause();
  resumeOnLoad=playing;
  seekOnLoad=at;
  if(!replace){
    loopShot=null;zoom=false;
    control('loop',false);control('region',false);
    el('region').textContent='放大单镜';
    el('compare').value='';
    el('scope').hidden=true;
    el('review').setAttribute('aria-expanded','false');
    lastManualScroll=-Infinity;
  }
  id=which;data=window.FILMS[id];version=next;active=-1;
  poster=keepPoster;
  if(poster)film.poster='out/'+label()+'poster.jpg';
  else film.removeAttribute('poster');
  el('start').hidden=!poster;
  const downloadable=sourceOf(version);
  film.src=downloadable;
  el('grab').href=downloadable;
  el('grab').lastChild.nodeValue=version==='anime'?'高清成片':'高清预演';
  el('guide').href='out/'+data.motion;
  el('compact').hidden=!data.print||version!=='anime';
  el('edition').hidden=!data.jp||version!=='anime';
  if(data.print)el('compact').href='out/'+compactSource();
  el('alternate').textContent='对照'+(version==='anime'?' 3D 预演':'动画成片');
  el('original').disabled=el('original').hidden=!data.reference;
  el('hevc').disabled=el('hevc').hidden=!data.print;
  el('review').hidden=which!=='strait'||window.LIGHT_CURVES?.[graphKey()]?.length!==data.frames;
  el('versionLabel').textContent=editionName();
  const prev=el('prev');
  prev.disabled=prev.hidden=!((data.jpOP||data.jpV2)&&data.jpV3&&version==='anime');
  prev.textContent=admiralVisible()?'对照原创角色第三版':actionVisible()?'对照第二版':'对照动作修订版';
  if(prev.disabled&&compareMode()==='prev')el('compare').value='';
  if(el('review').hidden)el('scope').hidden=true;
  el('seek').max=el('frame').max=data.frames-1;
  el('count').textContent=(which==='strait'?'57 镜 + 黑场':'5 镜');
  el('spec').textContent=data.width+' × '+data.height+'  ·  '+data.fps+' FPS  ·  '+data.frames.toLocaleString('en-US')+' 帧';
  el('dur').textContent=' / '+tc(data.frames);
  document.querySelectorAll("nav button").forEach(b=>control(b,b.dataset.id===id));
  for(const [k] of Object.entries(versions))control(k,k===version);
  buildList();list.scrollTop=scrollTop;showFrame(at);drawGraph();
  film.load();
  compare();
  switching=false;
}

const changeView=()=>el('metric').value==='change' && !!window.LIGHT_CURVES?.changes?.[graphKey()];
function changeError(i){
  const ch=window.LIGHT_CURVES.changes;
  return Math.abs(ch.reference[i]-ch[graphKey()][i]);
}
function updateGraphCursor(){
  if(el('scope').hidden||!window.LIGHT_CURVES)return;
  const [a,b]=interval;
  const tick=clamp(frame,a,b);
  el('cursor').style.left=(100*(tick-a)/Math.max(1,b-a))+'%';
  el('scan').value=tick;
  el('scan').setAttribute('aria-valuetext',tc(tick));
  const motion=changeView();
  const values=motion?window.LIGHT_CURVES.changes:window.LIGHT_CURVES;
  const reading=v=>motion?(v/1000).toFixed(2):v;
  el('yRef').textContent=reading(values.reference[frame]);
  el('yFilm').textContent=reading(values[graphKey()][frame]);
  const measurement=window.LIGHT_CURVES.review?.[graphKey()];
  el('audit').hidden=!measurement;
  if(measurement){
    el('similarity').textContent=(measurement.ssim[frame]/1000000).toFixed(4);
    const error=motion?changeError(frame):measurement.luma[frame];
    el('deltaY').textContent=(error/1000).toFixed(2);
  }
}

function locateDifference(measure,sign){
  const shot=data.shots[active],motion=measure==='change';
  const values=window.LIGHT_CURVES?.review?.[graphKey()]?.[measure];
  if(!motion&&!values)return;
  const value=motion?changeError:i=>values[i];
  let peak=Math.min(shot.first+Number(motion),shot.end-1);
  for(let i=peak+1;i<shot.end;i++)if(sign*(value(i)-value(peak))>0)peak=i;
  pause();go(peak);
  if(el('player').getBoundingClientRect().top<0)el('player').scrollIntoView({block:'start'});
}
el('jumpY').onclick=()=>locateDifference(changeView()?'change':'luma',1);
el('jumpSSIM').onclick=()=>locateDifference('ssim',-1);
el('metric').onchange=()=>{drawGraph();el('metric').blur();};
function drawGraph(){
  if(el('scope').hidden||!window.LIGHT_CURVES||active<0)return;
  const s=data.shots[active];
  const a=zoom?s.first:0,b=(zoom?s.end:data.frames)-1;
  el('metric').hidden=!window.LIGHT_CURVES.changes?.[graphKey()];
  const motion=changeView();
  const series=motion?window.LIGHT_CURVES.changes:window.LIGHT_CURVES;
  let top=255;
  if(motion){
    let peak=0;
    for(let i=a+Number(zoom);i<=b;i++)peak=Math.max(peak,series.reference[i],series[graphKey()][i]);
    top=Math.max(5000,Math.ceil(peak/5000)*5000);
  }
  el('scaleCaption').textContent=motion?'相邻帧差 · 0 到 '+(top/1000):'帧均亮度 · 0 到 255';
  el('scan').setAttribute('aria-label',motion?'在帧差图中定位':'在亮度图中定位');
  el('difference').textContent=motion?'帧差误差':'亮度差';
  el('jumpY').textContent=motion?'本镜最大帧差误差':'本镜最大亮度差';
  el('jumpY').title=motion?'定位镜头内相邻两帧变化量差异最大的画面':'定位本镜头平均亮度差值最大的画面';
  el('meterNote').textContent=(motion?'帧差含运动和光效。单镜曲线与峰值排除切入帧。':'')+
    '数据对比原片与主画面，导入视频不改变读数。';
  interval=[a,b];
  el('scan').min=a;
  el('scan').max=b;
  el('from').textContent=tc(a);
  el('to').textContent=tc(b);
  const canvas=el('curves');
  const w=canvas.clientWidth,h=canvas.clientHeight;
  const scale=window.devicePixelRatio||1;
  canvas.width=Math.ceil(w*scale);canvas.height=Math.ceil(h*scale);
  const ctx=canvas.getContext('2d');
  ctx.scale(scale,scale);
  ctx.strokeStyle='#28333e';ctx.lineWidth=1;
  for(const y of [.25,.5,.75]){
    ctx.beginPath();ctx.moveTo(0,h*y);ctx.lineTo(w,h*y);ctx.stroke();
  }
  for(const [key,color,width] of [['reference','#ff9559',1.4],[graphKey(),'#7de5ff',1.15]]){
    const levels=series[key];
    ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=width;ctx.lineJoin='round';
    for(let f=a;f<=b;f++){
      if(motion&&zoom&&f===a)continue;
      const x=(f-a)*w/(b-a),y=h-2-(h-4)*levels[f]/top;
      if(f===a)ctx.moveTo(x,y);else ctx.lineTo(x,y);
    }
    ctx.stroke();
  }
  updateGraphCursor();
}

document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{
  if(b.dataset.id!==id)change(b.dataset.id);
});
for(const b of document.querySelectorAll('[data-version]')){
  b.onclick=()=>{if(b.dataset.version!==version)change(id,b.dataset.version);};
}
// Draw captions from the frame index. Disable native copies on platforms
// that import mov_text in HTML video to prevent duplicate overlays.
function embeddedText(event){for(const track of event.currentTarget.textTracks)track.mode='disabled';}
film.onloadedmetadata=e=>{
  embeddedText(e);
  film.playbackRate=Number(el("speed").value);
  loading=false;
  if(!poster)go(seekOnLoad);
  if(resumeOnLoad){resumeOnLoad=false;play();}
};
film.onplay=()=>{
  icon('toggle','pause');hidePoster();align(true);
  cancelAnimationFrame(animation);update();
};
film.onpause=()=>{
  icon("toggle","play");cancelAnimationFrame(animation);other.pause();
  if(loading || switching)return;
  if(!film.seeking)showFrame(Math.floor(film.currentTime*data.fps+1e-5));
  align(true);
};
film.onended=()=>{
  if(loopShot){go(loopShot.first,false);play();}
  else {showFrame(data.frames-1);el('start').hidden=false;}
};
film.onseeked=()=>{if(!loading)align(true);};
film.onerror=()=>fail("找不到成片，或当前浏览器不支持解码。请在 out 目录中直接打开 MP4 文件。");
other.onloadedmetadata=e=>{embeddedText(e);align(true);};
other.onerror=()=>{
  if(!other.hidden){
    el("compare").value="";compare();
    fail("对照视频无法读取。可用 Safari 打开本页，或导入浏览器支持的本地视频。");
  }
};
el("load").onclick=()=>{el('file').value='';el('file').click();};
el('file').onchange=e=>{
  const file=e.target.files[0];if(!file)return;
  if(fileURL)URL.revokeObjectURL(fileURL);
  fileURL=URL.createObjectURL(file);fileName=file.name;
  el('custom').disabled=false;el("compare").value="local";compare();
};
el('compare').onchange=()=>{compare();el('compare').blur();};
el('language').onchange=()=>{
  el('language').blur();
  if(film.getAttribute('src')!==sourceOf(version))change(id);
  else subtitle();
};
el('layout').onclick=()=>{sideBySide=difference||!sideBySide;difference=false;layout();};
el('diff').onclick=()=>{
  if(other.hidden)return;
  difference=!difference;
  layout();align(true);
};
el('wipe').oninput=e=>screenBox.style.setProperty('--wipe',e.target.value+'%');
el('volume').onclick=()=>{muted=!muted;routeAudio();};
el('audioSource').onclick=()=>{
  leftAudio=!leftAudio;
  muted=false;
  routeAudio();layout();align(true);
};
el('speed').onchange=e=>{film.playbackRate=Number(e.target.value);align();};
el('toggle').onclick=el('start').onclick=film.onclick=other.onclick=toggle;
el('loop').onclick=()=>{
  loopShot=loopShot?null:data.shots[active];
  control('loop',!!loopShot);
};
el('full').onclick=()=>{
  if(document.fullscreenElement)document.exitFullscreen();
  else if(el("player").requestFullscreen)el("player").requestFullscreen().catch(()=>fail('浏览器未允许全屏播放。'));
  else film.webkitEnterFullscreen?.();
};
function step(delta){pause();go(frame+delta);}
el("prev").onclick=()=>step(-1);
el("next").onclick=()=>step(1);
el("seek").oninput=e=>go(+e.target.value);
el("scan").oninput=e=>{pause();go(+e.target.value);};
el("frame").onfocus=e=>{pause();e.target.select();};
el('frame').onchange=e=>{
  if(e.target.value!=='')go(+e.target.value);
  e.target.value=frame;
};
el('frame').onkeydown=e=>{
  if(e.key==='Enter'){e.target.blur();e.preventDefault();}
  if(e.key==='Escape'){e.target.value=frame;e.target.blur();}
};
el('frame').onblur=e=>{e.target.value=frame;};
el("locate").onclick=()=>{lastManualScroll=-Infinity;moveToActive();};
// Keep picture, meters and shot list visible together on wide screens.
const wideScope=window.matchMedia('(min-width: 1001px) and (min-height: 595px)');
function placeScope(){
  const graph=el('scope');
  if(wideScope.matches)list.parentElement.prepend(graph);
  else screenBox.closest('.stage').append(graph);
  if(data&&active>=0){drawGraph();moveToActive();}
}
wideScope.addEventListener('change',placeScope);
placeScope();
el('review').onclick=()=>{
  const graph=el('scope');
  graph.hidden=!graph.hidden;
  el('review').setAttribute('aria-expanded',String(!graph.hidden));
  drawGraph();
  if(wideScope.matches){
    moveToActive();
    el('player').scrollIntoView({block:'nearest'});
  }else if(!graph.hidden){
    graph.scrollIntoView({block:'nearest'});
    if(el('player').getBoundingClientRect().top<0)el('player').scrollIntoView({block:'start'});
  }else if(el('player').getBoundingClientRect().top<0)el('player').scrollIntoView({block:'start'});
};
el('region').onclick=()=>{
  zoom=!zoom;
  control('region',zoom);
  el('region').textContent=zoom?'查看全片':'放大单镜';
  drawGraph();
};
for(const name of ['wheel','touchmove']){
  list.addEventListener(name,()=>lastManualScroll=performance.now(),{passive:true});
}
list.addEventListener('pointerdown',()=>userScroll=true);
for(const name of ['pointerup','pointercancel'])window.addEventListener(name,()=>userScroll=false);
window.addEventListener('resize',()=>{if(data){layout();drawGraph();}});
document.addEventListener('fullscreenchange',layout);
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&data)align(true);});
window.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||!data)return;
  if(e.target.tagName==='SELECT'||e.target===el('frame'))return;
  if(e.target===el('wipe')&&['ArrowLeft','ArrowRight'].includes(e.key))return;
  if(e.code==='Home'||e.code==='End'){
    e.preventDefault();pause();go(e.code==='Home'?0:data.frames-1);return;
  }
  if(e.code==='BracketLeft'||e.code==='BracketRight'){
    e.preventDefault();go(data.shots[clamp(active+(e.code==='BracketLeft'?-1:1),0,data.shots.length-1)].first);return;
  }
  const key=({Space:'toggle',KeyF:'full',KeyM:'volume',KeyL:'loop',KeyV:opposite(),KeyD:'diff',
              ArrowRight:'next',ArrowLeft:'prev'})[e.code];
  if(key){e.preventDefault();el(key).click();}
});
if(window.FILMS){
  const params=new URLSearchParams(location.search);
  const language=params.get('audio')==='score'?'score':params.get('sub');
  const longFilm=window.FILMS.strait;
  const revised=!!(longFilm?.jpV2&&longFilm?.jpV2Print);
  const action=!!(longFilm?.jpV3&&longFilm?.jpV3Print&&longFilm?.meV3);
  const admiral=!!longFilm?.jpOP;
  const selector=el('language');
  if(action&&longFilm.motionReadings&&window.LIGHT_CURVES){
    window.LIGHT_CURVES.action=longFilm.motionReadings.light;
    if(window.LIGHT_CURVES.changes)window.LIGHT_CURVES.changes.action=longFilm.motionReadings.change;
  }
  if(admiral||revised||action){
    const score=selector.querySelector('option[value="score"]');
    const choices=[['voice','日语'],['zh','中文字幕'],['ja','日文字幕']];
    const lead=admiral?'青雉赤犬原声 · ':action?'动作版 · ':'第二版 · ';
    for(const [key,title] of choices)
      selector.querySelector('option[value="'+key+'"]').textContent=lead+title;
    if(admiral&&action)for(const [key,title] of choices)
      selector.insertBefore(new Option('原创角色第三版 · '+title,'v3-'+key),score);
    if(action&&revised)for(const [key,title] of choices)
      selector.insertBefore(new Option('第二版 · '+title,'v2-'+key),score);
    for(const [key,title] of choices)
      selector.insertBefore(new Option('初版 · '+title,'old-'+key),score);
    if(admiral||action)score.textContent=(admiral?'无对白 · ':'动作版 · ')+'音乐与音效';
  }
  const wanted=params.get('audio');
  const prefix=language==='score'?'':wanted==='v1'&&(revised||action||admiral)?'old-':
      wanted==='v2'&&(action||admiral)&&revised?'v2-':
      wanted==='v3'&&admiral&&action?'v3-':'';
  selector.value=prefix+(['zh','ja','score'].includes(language)?language:'voice');
  change(params.get('film')==='clash'?'clash':'strait',params.get('version')==='render'?'render':'anime');
  const destination=params.get('frame');
  if(destination!==null && /^\d{1,6}$/.test(destination)){
    go(Number(destination));
  }
  const selected=[...el('compare').options].find(o=>o.value===params.get('compare')&&o.value&&!o.disabled);
  if(selected){
    el('compare').value=selected.value;
    sideBySide=params.get('view')==='pair';
    difference=params.get('view')==='difference';
    compare();
  }
  if(!el('review').hidden&&params.get('scope')==='change'&&window.LIGHT_CURVES?.changes?.[graphKey()]){
    el('metric').value='change';
    el('region').click();
    el('review').click();
  }
}else fail("缺少 out/timeline.js，请重新生成分镜索引。");
