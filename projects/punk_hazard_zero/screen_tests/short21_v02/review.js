'use strict';
const by=id=>document.getElementById(id);
const film=by('film'),rail=by('track'),list=by('list');
const pad=t=>String(t).padStart(2,'0');
const tc=x=>'00:'+pad(Math.floor(x/24))+':'+pad(x%24);
let book,manifest,shots=[],playing=-1,cycle=false,cycleID=-1,captioned=true,cued=false;
const current=()=>Math.max(0,Math.min(719,Math.floor(film.currentTime*24+0.0001)));
const press=(el,b)=>el.setAttribute('aria-pressed',String(b));
const node=(tag,txt)=>{const e=document.createElement(tag);e.textContent=txt;return e};
const message=msg=>by('error').textContent=msg;
function provenance(i){
 const c=shots[i],box=by('sources');
 box.replaceChildren(node('h3',c.id+'　'+c.title),node('p',c.story),node('p',c.camera+'　·　'+c.sound));
 const edits=manifest.edit;
 for(const a of edits.filter(a=>a.start<c.end&&a.end>c.start)){
  const j=book[a.take];
  if(!j)continue;
  const ends=a.used_frames.slice(Math.max(c.start-a.start,0),Math.min(c.end,a.end)-a.start);
  const cfg=j.payload_local,info=node('p',(j.name.includes('polish30')?'本次补拍':'项目留用')+'　·　可灵 4.0　·　原片 '+cfg.duration+' 秒　·　'+cfg.resolution+' SDR　·　选取源帧 '+ends[0]+'–'+ends[ends.length-1]+'（首帧为 0）');
  const refs=node('div','');refs.className='ref';
  j.input_map.forEach((r,n)=>{
    const a=node('a',(n===0?'首帧':n===j.input_map.length-1?'尾帧':'中间帧')+'　'+r.code);
    a.href='../../'+r.rel;a.target='_blank';a.rel='noopener';
    const img=new Image();img.src=a.href;img.alt=r.code;a.append(img);refs.append(a)
  });
  box.append(info,refs,node('pre',cfg.prompt));
 }
}
function update(f=current(),follow=true){
 if(!shots.length)return;
 let i=shots.findIndex(c=>f>=c.start&&f<c.end);
 if(i<0)return;
 by('clock').textContent=tc(f)+' / 00:30:00';
 if(playing!==i){
  playing=i;
  const c=shots[i];
  by('number').textContent=pad(i+1)+' / 21';by('clip').textContent=c.id;
  by('name').textContent=c.title;by('action').textContent='剧本动作　'+c.action;
  by('duration').textContent=tc(c.start)+' – '+tc(c.end);
  press(by('one'),i<12);press(by('two'),i>=12);
  [...list.children].forEach((b,n)=>{
   b.setAttribute('aria-current',String(n===i));rail.children[n].setAttribute('aria-current',String(n===i));
   rail.children[n].firstChild.style.transform='scaleX('+(n<i?1:0)+')';
  });
  if(follow){
   const e=list.children[i],r=e.getBoundingClientRect(),v=list.getBoundingClientRect();
   if(r.top<v.top||r.bottom>v.bottom)list.scrollTop+=r.top-v.top-(v.height-r.height)*.47;
   if(r.left<v.left||r.right>v.right)list.scrollLeft+=r.left-v.left-(v.width-r.width)*.47;
  }
  if(by('record').open)provenance(i);
 }
 const c=shots[i];
 rail.children[i].firstChild.style.transform='scaleX('+((f+1-c.start)/(c.end-c.start))+')';
}
let mode='v2',segment=null;
const groups={first:[0,72],rope:[156,348],words:[504,720]};
function range(id=null){
 segment=id;
 document.querySelectorAll('[data-section]').forEach(button=>press(button,button.dataset.section===id));
}
document.querySelectorAll('[data-section]').forEach(btn=>btn.onclick=()=>{
 if(!shots.length||cued)return;
 const key=btn.dataset.section;
 if(segment===key){range();film.pause();return}
 loop(false);range(key);jump(groups[key][0],false);play()
});
function jump(f,pause=true){
 if(!shots.length)return;
 if(pause){film.pause();range()}
 f=Math.max(0,Math.min(719,f));film.currentTime=(f+.06)/24;
 update(f);
 if(cycle)cycleID=playing;
}
function loop(on){
 cycle=on;cycleID=on?playing:-1;
 press(by('loop'),on);by('loop').textContent=on?'退出循环':'循环本镜';
}
function play(){film.play().catch(e=>{if(e.name!=='AbortError')message('请点击影片上的播放按钮。')})}
function pick(i){
 if(!shots.length)return;
 range();
 const cont=!film.paused||cycle;
 jump(shots[i].start,!cont);
 if(cont&&film.paused)play();
}
function tick(){
 if(!cued&&shots.length&&!film.seeking){
  const f=current(),c=shots[cycleID];
  if(segment&&!film.paused&&f>=groups[segment][1])jump(groups[segment][0],false);
  else if(cycle&&c&&!film.paused&&f>=c.end)jump(c.start,false);
  else update(f);
 }
 if(!film.paused)handle=requestAnimationFrame(tick);
}
let handle=0;
film.addEventListener('play',()=>{message('');cancelAnimationFrame(handle);tick()});
film.addEventListener('pause',()=>{cancelAnimationFrame(handle);if(!film.seeking)update()});
film.addEventListener('seeked',()=>{update();if(cycle)cycleID=playing});
film.addEventListener('ended',()=>{if(segment){jump(groups[segment][0],false);play()}else if(cycle){pick(cycleID);play()}else{update(719);by('clock').textContent='00:30:00 / 00:30:00'}});
film.addEventListener('error',()=>message('视频加载失败。请检查本机项目文件。'));
by('start').onclick=()=>{range();loop(false);film.currentTime=0;play()};
by('prev').onclick=()=>jump(current()-1);by('next').onclick=()=>jump(current()+1);
by('one').onclick=()=>pick(0);by('two').onclick=()=>pick(12);
by('speed').onchange=e=>film.playbackRate=Number(e.target.value);
by('loop').onclick=()=>{if(!shots.length)return;range();loop(!cycle);if(cycle){jump(shots[playing].start,false);play()}};
function loadMode(k,switchSubs=false){
 if(cued||(!switchSubs&&k===mode))return;
 if(switchSubs)captioned=!captioned;
 const resume=!film.paused,frame=current();cued=true;film.pause();mode=k;
 film.classList.toggle('wide',k==='pair');
 by('subs').disabled=k==='pair';press(by('subs'),k!=='pair'&&captioned);
 by('subs').textContent=k==='pair'?'精修版声音':'中文字幕';
 for(const v of ['v1','pair','v2'])press(by(v),k===v);
 film.addEventListener('loadedmetadata',()=>{
   film.playbackRate=Number(by('speed').value);jump(frame,false);cued=false;if(resume)play();
 },{once:true});
 film.src=k==='pair'?'pair.mp4':(k==='v1'?'../short21_v01/':'')+(captioned?'preview.mp4':'clean.mp4');
}
for(const k of ['v1','pair','v2'])by(k).onclick=()=>loadMode(k);
by('subs').onclick=()=>loadMode(mode,true);
by('benchLink').onclick=()=>{by('bench').open=true};
by('record').ontoggle=()=>{if(by('record').open&&playing>=0)provenance(playing)};
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches('input,select,video,summary,a'))return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();jump(current()+(e.key==='ArrowLeft'?-1:1))}
 if(e.code==='Space'&&!e.target.matches('button')){e.preventDefault();film.paused?play():film.pause()}
});
async function init(){
 const get=async path=>{const r=await fetch(path);if(!r.ok)throw Error(path);return r.json()};
 const [man,recipes,bench]=await Promise.all(['manifest.json','sources.json','benchmark.json'].map(get));
 manifest=man;book=recipes;
 for(const candidate of bench.rows){
  const entry=node('span','');
  entry.append(node('b',candidate.slot),document.createTextNode(candidate.title));
  by('matrix').append(entry);
 }
 shots=manifest.clips;
 shots.forEach((c,i)=>{
   const b=node('button',''),span=node('span',''),im=new Image();
   im.src='stills/'+pad(i+1)+'.jpg';im.alt='';
   span.append(node('b',c.title),node('small',c.id+'  ·  '+tc(c.start).slice(0,5)+'.'+pad(Math.round(c.start%24/24*100))));
   b.append(im,span);b.onclick=()=>pick(i);list.append(b);
   const mark=node('button','');mark.title=c.id+'　'+c.title;mark.setAttribute('aria-label',mark.title);
   mark.style.flex=String(c.end-c.start);mark.append(node('i',''));mark.onclick=b.onclick;rail.append(mark)
 });
 by('bill').textContent='可灵 4.0　·　补拍 '+manifest.completed+' / '+manifest.submitted+' 条　·　已结算 $'+manifest.billed+(Number(manifest.reserved)>0?'，另有预留 $'+manifest.reserved:'');
 update();
 const route=()=>{
 if(location.hash==='#bench')by('bench').open=true;
 if(location.hash==='#pair')loadMode('pair');
 const match=location.hash.match(/^#(D0[12]-[0-9]{2})$/);
 if(match){const idx=shots.findIndex(c=>c.id===match[1]);if(idx>=0)pick(idx)}
 };
 window.addEventListener('hashchange',route);route();
}
init().catch(()=>message('可直接播放上方影片。要查看逐镜记录，请从项目的短镜拆解页面进入。'));
