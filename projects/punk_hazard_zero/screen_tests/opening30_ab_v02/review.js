'use strict';
const $ = id => document.getElementById(id);
const film = $('film'), rail = $('anchors'), track = $('track');
const beats = [
  [0,'解缆与呼救','注意缆绳何时绷紧，右腕是否被套住，以及水兵抬脸呼救的时机。'],
  [3,'右腕受力','右臂被扯直，左手应撑住栏沿。看清两手分工和船岸距离。'],
  [5,'青雉触海','看脸、紫袖、手指能否在同一镜头连起来，冰脊能否让军舰停顿。'],
  [7.5,'赤犬断绳','观察黑手套与手腕的间距。绳头应先往左下抽离，赤犬再转肩护人。'],
  [11,'松结与伸指','注意黑手套如何挑松绳结，以及水兵右手的小指是否最后才伸直。'],
  [16,'扶帽与敬礼','跟住刚脱困的右手，看扶正帽檐与敬礼能否连成一个动作。'],
  [21,'军舰离港','视线转向军舰和拱管。第一句关于元帅的问话应从画外传来。'],
  [24.5,'四指回应','库赞收拇指举起四指，纠正对方说的天数。看说话人与口型是否一致。'],
  [27.5,'隔肩看船','库赞收手，萨卡斯基接话，最后看两人肩膀之间的船影和拱管。']
].map(([start,name,focus],i,arr)=>({start,name,focus,end:arr[i+1]?.[0]??30}));
const modes = {
  direct: ['direct.mp4','可灵 4.5 Preview · 整段直出 · 原声','original'],
  pair: ['side-by-side.mp4','左侧 4.5 整段直出　/　右侧 4.0 短镜拼接 · 左侧原声','compare'],
  short: ['../short21_v02/clean.mp4','可灵 4.0 · 精修 V02 · 日语试配与拟音','baseline']
};
const pad = n => String(n).padStart(2,'0');
const time = (t,full=false) => {
  const cs=Math.round(t*100);
  return pad(Math.floor(cs/6000))+':'+pad(Math.floor(cs/100)%60)+(full||cs%100?'.'+pad(cs%100).slice(0,full?2:1):'');
};
let mode='direct', meta, current=-1, loop=-1, request=0, pending=null;
const segment = t => Math.max(0,beats.findLastIndex(b=>t>=b.start-.0001));
const frameTime = () => 1/(meta?.[modes[mode][2]]?.fps||24);
function status(){
  const info=meta?.[modes[mode][2]];
  $('mode').textContent=modes[mode][1];
  $('mode').className=mode==='short'?'b':'a';
  film.setAttribute('aria-label',modes[mode][1]);
  $('size').textContent=info ? info.video.width+' × '+info.video.height+' · '+Number(info.fps.toFixed(3))+' fps · '+info.length.toFixed(2)+' 秒' : '';
}
function focusInList(btn){
  const a=btn.getBoundingClientRect(),b=rail.getBoundingClientRect();
  if(a.top<b.top||a.bottom>b.bottom)rail.scrollTop+=(a.top+a.bottom-b.top-b.bottom)/2;
  if(a.left<b.left||a.right>b.right)rail.scrollLeft+=(a.left+a.right-b.left-b.right)/2;
}
function draw(){
  const t=pending?.t??film.currentTime;
  const i=segment(t);
  $('now').textContent=time(t,true);
  beats.forEach(({start,end},k)=>{
    const fraction=Math.min(1,Math.max(0,(t-start)/(end-start)));
    track.children[k].firstChild.style.transform='scaleX('+fraction+')';
  });
  if(i===current)return;
  current=i;
  for(const list of [track,rail]) Array.from(list.children).forEach((el,k)=>el.setAttribute('aria-current',String(k===i)));
  $('num').textContent=pad(i+1)+' / '+pad(beats.length);
  $('focus').textContent='剧本预期 · '+beats[i].focus;
  focusInList(rail.children[i]);
}
function seek(t){
  t=Math.min(Math.max(0,t),Math.max(0,(film.duration||30)-.001));
  if(loop>=0)loop=segment(t);
  if(pending)pending.t=t;
  else film.currentTime=t;
  draw();
}
function play(){
  if(pending){pending.run=true;return;}
  film.play().catch(e=>{if(e.name!=='AbortError')$('err').textContent='可点击播放器内的播放键继续。';});
}
function update(){
  if(loop>=0&&!film.paused&&!film.seeking&&!pending&&film.currentTime>=beats[loop].end){
    film.currentTime=beats[loop].start;
  }
  draw();
}
function animate(){
  cancelAnimationFrame(request);
  update();
  if(!film.paused)request=requestAnimationFrame(animate);
}
function loopAt(k){
  loop=k;
  $('loop').setAttribute('aria-pressed',String(k>=0));
  $('loop').textContent=k>=0?'停止循环':'循环本段';
}
function change(key,at){
  if(!(key in modes))return;
  if(mode===key&&at===undefined)return;
  const t=at??pending?.t??film.currentTime;
  const run=pending?.run??(!film.paused&&!film.ended);
  pending={t,run};
  film.pause();
  mode=key;
  $('err').textContent='';
  for(const k of Object.keys(modes))$(k).setAttribute('aria-pressed',String(key===k));
  document.querySelector('main').classList.toggle('ab',key==='pair');
  film.removeAttribute('poster');
  film.src=modes[mode][0];
  film.load();
  status();
  draw();
  focusInList(rail.children[current]);
}
beats.forEach(({start,end,name},k)=>{
  const title=time(start)+' – '+time(end);
  const btn=document.createElement('button');
  const thumbnail=new Image();
  thumbnail.alt='';
  thumbnail.src='stills/'+pad(k+1)+'.jpg';
  const label=document.createElement('span');
  const b=document.createElement('b');
  b.textContent=name;
  const stamp=document.createElement('time');
  stamp.textContent=title;
  label.append(b,stamp);
  btn.append(thumbnail,label);
  rail.append(btn);
  const part=document.createElement('button');
  part.title=title+' '+name;
  part.setAttribute('aria-label','跳至 '+time(start)+' '+name);
  part.style.flex=String(end-start);
  part.append(document.createElement('i'));
  track.append(part);
  btn.onclick=part.onclick=()=>seek(start);
});
film.addEventListener('loadedmetadata',()=>{
  if(!pending)return;
  const {t,run}=pending;
  pending=null;
  film.playbackRate=Number($('speed').value);
  seek(t);
  if(run)play();
});
film.addEventListener('error',()=>{$('err').textContent='无法读取此视频。可以改用下方的原片下载链接。';});
film.addEventListener('playing',animate);
film.addEventListener('pause',()=>{cancelAnimationFrame(request);draw();});
film.addEventListener('seeking',()=>{if(!pending&&loop>=0)loop=segment(film.currentTime);draw();});
film.addEventListener('timeupdate',update);
film.addEventListener('ended',()=>{if(loop>=0){seek(beats[loop].start);play();}});
film.addEventListener('ratechange',()=>{if(!pending&&[.25,.5,.75,1].includes(film.playbackRate))$('speed').value=String(film.playbackRate).replace(/^0\./,'.');});
for(const k of Object.keys(modes))$(k).onclick=()=>change(k);
$('play').onclick=()=>{loopAt(-1);seek(0);play();};
$('loop').onclick=()=>{
  if(loop>=0){loopAt(-1);return;}
  loopAt(current);seek(beats[current].start);play();
};
$('speed').onchange=()=>{film.playbackRate=Number($('speed').value);};
for(const [id,delta] of [['prev',-1],['next',1]])$(id).onclick=()=>{
  film.pause();if(pending)pending.run=false;
  const dt=frameTime(),frame=Math.floor((pending?.t??film.currentTime)/dt+.0001);
  seek((frame+delta+.0001)*dt);
};
$('full').onclick=()=>film.requestFullscreen?film.requestFullscreen():film.webkitEnterFullscreen?.();
document.querySelectorAll('#findings [data-time]').forEach(el=>el.onclick=()=>{
  if(mode!=='direct')change('direct',+el.dataset.time);
  else seek(+el.dataset.time);
  film.scrollIntoView({block:'center'});
});
draw();
function openTimestamp(){
  const hash=new URLSearchParams(location.hash.slice(1));
  const target=hash.has('pair')?'pair':hash.has('short')?'short':'direct';
  const seconds=Math.max(0,Math.min(30,Number(hash.get('t'))||0));
  if(target!==mode)change(target,seconds);
  else if(seconds||film.currentTime||pending)seek(seconds);
}
window.addEventListener('hashchange',openTimestamp);
openTimestamp();
const json=async path=>{const r=await fetch(path);if(!r.ok)throw new Error(path);return r.json();};
Promise.all([json('result.json'),json('trials.json')]).then(([result,trial])=>{
  meta=result;status();
  const j=trial.jobs[0],p=j.payload_local;
  $('cost').textContent=result.submitted+' 次请求　·　'+(result.billed==null?'账单待结算':'本次实付 $'+Number(result.billed).toFixed(2))+'　·　原片保留生成文件，未经剪辑';
  $('inputs').textContent=p.model+'　'+p.resolution+'　'+p.duration+' 秒';
  $('prompt').textContent=p.prompt;
  for(const ref of j.input_map){
    const a=document.createElement('a'),img=new Image();
    a.href=img.src='../../'+ref.rel;
    img.alt=ref.role;
    a.target='_blank';a.rel='noopener';
    a.append(img,ref.role+' · '+ref.code);
    $('images').append(a);
  }
}).catch(()=>{$('err').textContent='暂时无法读取本轮的参数或校验记录。';});
