'use strict';
const $ = id=>document.getElementById(id);
const v=$('film');
const original='../opening30_ab_v02/';
const marks=[['呼救',2.53],['松结',13.16],['伸指',15.44],['扶帽',17.55],['敬礼',18.48]];
const json=async path=>{const r=await fetch(path);if(!r.ok)throw new Error(path);return r.json();};
const clock=seconds=>'00:'+seconds.toFixed(2).padStart(5,'0');
function node(tag,text,attrs={}){
 const n=document.createElement(tag);
 if(text)n.textContent=text;
 return Object.assign(n,attrs);
}
function jump(time){
 v.pause();
 v.currentTime=Math.max(0,Math.min(v.duration||30,(time||0)));
 update();
}
function update(){
 const now=v.currentTime;
 $('clock').textContent=clock(now);
 Array.from($('marks').children).forEach((b,i)=>b.setAttribute('aria-current',String(Math.abs(now-marks[i][1])<0.45)));
}
function addRecord(title,request,job,dir,prior=false){
 const detail=node('details'),heading=node('summary');
 heading.append(node('span',title),node('span',request.inputs.join(' · '),{className:'small'}),node('span',prior?'已有原片，未传 M01':request.reason,{className:prior?'accent':'warn'}));
 const box=node('div','',{className:'box'}),images=node('div','',{className:'images'});
 job.input_map.forEach((a,index)=>{
  const link=node('a','',{href:'../../'+a.rel,target:'_blank',rel:'noopener'});
  link.append(node('img','',{src:link.href,alt:a.role,loading:'lazy'}),(index+1)+' · '+a.code);
  images.append(link);
 });
 const p=job.payload_local,params=node('div','',{className:'params'});
 const links=node('div','',{className:'row'});
 for(const [file,label] of [['director.txt','提示词 ↓'],['trials.json','请求参数 ↓']])links.append(node('a',label,{href:dir+file,download:''}));
 params.append(node('h3',p.model),node('p',[p.duration+' 秒',p.resolution,'原生声音',p.seed?'种子 '+p.seed:'默认种子'].join('　')),node('p',prior?'旧版只传入港口缆桩与两位军官的构图。':request.billed===null?'任务失败，平台未返回成片，未提供结算金额。':'平台结算 $'+request.billed),links);
 box.append(images,params);detail.append(heading,box,node('pre',p.prompt));
 $('records').append(detail);
}
async function init(){
 const result=await json('result.json');
 const vp='../opening30_ab_v04/';
 const [newest,request]=await Promise.all([json(vp+'result.json'),json(vp+'trials.json')]);
 const books=await Promise.all(result.requests.map(r=>json(r.book)));
 const kling=await json(original+'trials.json');
 const source=books[1].assets.find(a=>a.code==='M01');
 $('ref').href='../../'+source.rel;
 $('refImg').src=$('ref').href;
 $('sourceNote').textContent='已确认的第九版美术参考。点击查看原图。';
 $('title').textContent='M01 与可灵 4.5 旧片对照';
 $('lead').textContent='Seedance 2.5 最新请求返回 503。下方播放可灵旧片。';
 $('lead').className='warn';
 $('modes').append(node('a','查看 Seedance 请求记录 ↓',{href:'#log',className:'accent'}));
 $('save').href=original+'direct.mp4';$('save').download='可灵4.5-开场30秒原片.mp4';$('save').textContent='下载可灵原片 ↓';
 $('format').textContent='可灵 4.5 Preview　·　24 fps　·　30.04 秒　·　点缩略图跳到对应的原片画面';
 $('bills').textContent='4 次生成请求，0 个视频。最近一次未取得任务号。';
 $('notes').append(node('p','可灵旧版缺少 M01。首帧里只有缆桩，尾帧里只有两位军官，水兵的脸和手只靠文字描述。'),node('p','在 17.55 秒看帽子。原图是一圈深蓝带，旧提示词写成了“两道蓝边”，成片还出现了浅蓝色夹条。新版请求已经改为一圈深蓝带，并直接传了 M01。'));
 for(const [name,t] of marks){
  const b=node('button'),line=node('span');
  b.append(node('img','',{src:'stills/'+name+'.jpg',alt:''}));
  line.append(name,node('time',clock(t)));b.append(line);
  b.onclick=()=>jump(t);$('marks').append(b);
 }
 addRecord('30 秒 · 虚拟肖像参考',newest,request.jobs[0],vp);
 const entry=$('records').firstElementChild;
 entry.id='portrait';
 const info=entry.querySelector('.params');
 info.querySelector('p:last-of-type').textContent='生成请求返回 HTTP 503，未取得任务号或账单。本地暂留 $'+Number(newest.reserved).toFixed(2)+'。';
 info.insertBefore(node('p','素材注册 0 / 5。M01 状态查询返回 AccessDenied，缺少 ark:CreateAssetGroup 权限。'),info.lastChild);
 const links=info.querySelector('.row');
 links.append(node('a','错误记录 ↓',{href:vp+'result.json',download:''}),node('a','给支持团队的说明 ↗',{href:vp+'support.txt',target:'_blank',rel:'noopener'}));
 for(const n of [1,0,2]){
  const r=result.requests[n];
  addRecord(['06 秒 · 单人表演','30 秒 · 加入水兵原图','30 秒 · 仅首尾帧'][n],r,books[n].jobs[0],r.book.replace('trials.json',''));
 }
 addRecord('30 秒 · 可灵 4.5 旧版',result.baseline,kling.jobs[0],original,true);
 $('play').onclick=()=>{jump(0);v.play();};
 $('prev').onclick=()=>jump((Math.floor(v.currentTime*24+.0001)-1+.0001)/24);
 $('next').onclick=()=>jump((Math.floor(v.currentTime*24+.0001)+1+.0001)/24);
 $('full').onclick=()=>v.requestFullscreen?v.requestFullscreen():v.webkitEnterFullscreen?.();
 $('rate').onchange=()=>v.playbackRate=Number($('rate').value);
 function link(){
  const params=new URLSearchParams(location.hash.slice(1));
  if(location.hash==='#portrait'){entry.open=true;$('log').scrollIntoView();}
  else if(params.has('t'))jump(Number(params.get('t')));
  else if(location.hash==='#log')$('log').scrollIntoView();
  else jump(17.55);
 }
 window.addEventListener('hashchange',link);
 v.addEventListener('loadedmetadata',link,{once:true});
 v.addEventListener('timeupdate',update);
 v.addEventListener('seeked',update);
 v.addEventListener('error',()=>{$('err').textContent='暂时无法播放可灵旧片。';});
 if(location.hash==='#portrait')entry.open=true;
 v.src=original+'direct.mp4';v.setAttribute('aria-label','上一轮可灵 4.5 原片');
}
init().catch(()=>{$('err').textContent='读取试拍记录失败。';});
