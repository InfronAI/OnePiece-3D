'use strict';
const $=id=>document.getElementById(id),film=$('film');
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const asset=x=>'../../'+x.split('/').map(encodeURIComponent).join('/');
const media='compare/';
const labels=['湿绳绷直','水兵解扣','右腕被勒','左手撑栏'],bounds=[0,34,72,96,120];
let trial,result,story,chosen='',frameId=0;
const remarks={
 k40:['A　水珠从细丝上落下，撑栏也看得到起手。水兵到第 2.21 秒才入画，解扣和抬头挤在不到一秒里。','B　主要换景在第 1.46、3.04、4.04 秒。前后关系清楚，但切到主观时左手已经扶住栏沿，漏了掌根落下的过程。'],
 k45:['A　能看清右腕受力、指节张开和肩膀前跌。第 4.58 秒才切到水兵视角，给左掌落下的时间太短。','B　第 1.38、2.96、3.92 秒就换到下一景，节奏更接近原稿。仔细看开头，挂水珠的细丝在镜头里变成了整根粗缆。'],
 sd2:['A　缆桩镜头已返回。其余三条由平台以版权风险退回，未拼接，也未计入两套方案的画质比较。','B　整段单独展示。画面能从水兵呼喊跟到右腕收紧，约 2.4 秒时视角切向水道。留意船岸相对位置。'],
 mix:['剪辑选择　可灵 4.0 的 A1 保留细丝弹直，B 保留解扣到右腕受力，A4 从切入主观那一帧开始，留足 1 秒拍栏。','声音　沿用项目旧预演开头 5 秒的日语试配、引擎和拟音。画面全部来自本轮，不使用模型变速后的声音。'],
 archive:['旧 A　项目已存的本地动作预演，前四镜合计 120 帧。','旧 B　上一轮可灵 4.0 的五秒整段。第 3.25 秒，左腕也出现红痕。仅用于说明旧问题，未计入本轮结果。']
};
const names={k40:'可灵 4.0',k45:'可灵 4.5',sd2:'Seedance 2.0',mix:'混剪 · 有声',archive:'旧版对照'};
const costs=g=>g.rows.reduce((a,x)=>a+Number(x.cost||0),0);
const fmt=n=>Number(n).toFixed(4).replace(/0+$/,'').replace(/\.$/,'');
const go=n=>{film.pause();frameId=Math.max(0,Math.min(119,n));film.currentTime=(frameId+.15)/24;sync(frameId)};
function sync(n){
 frameId=n;$('scrub').value=n;$('now').textContent=(n/24).toFixed(2)+' s　'+(n+1)+'/120';
 [...$('steps').children].forEach((b,i)=>b.setAttribute('aria-pressed',String(n>=bounds[i]&&n<bounds[i+1])));
}
function tick(){
 if(film.paused)return;
 sync(Math.min(119,Math.floor(film.currentTime*24+.0001)));requestAnimationFrame(tick)
}
function toggle(){if(film.paused)film.play().catch(()=>{});else film.pause()}
film.onplay=()=>{$('play').textContent='暂停';tick()};
film.onpause=()=>{$('play').textContent='播放'};
film.onended=()=>sync(119);
film.onclick=toggle;$('play').onclick=toggle;
$('back').onclick=()=>go(frameId-1);$('forth').onclick=()=>go(frameId+1);
$('speed').onchange=()=>film.playbackRate=Number($('speed').value);
$('scrub').oninput=e=>go(Number(e.target.value));
$('repeat').onclick=()=>{film.loop=!film.loop;$('repeat').setAttribute('aria-pressed',String(film.loop))};
$('full').onclick=()=>film.requestFullscreen?film.requestFullscreen():film.webkitEnterFullscreen?.();
document.addEventListener('keydown',e=>{
 if(e.target.closest('input,select,button,a,summary')||e.ctrlKey||e.altKey||e.metaKey)return;
 if(['ArrowLeft','ArrowRight',' '].includes(e.key)){
  e.preventDefault();if(e.key===' ')toggle();else go(frameId+(e.key==='ArrowRight'?1:-1))
 }
});
function renderPrompt(j){
 const p=j.payload_local;
 const imageList=j.input_map.map((x,i)=>`<a target="_blank" rel="noopener" href="${asset(x.rel)}"><img src="${asset(x.rel)}" loading="lazy" alt="${esc(x.code)}">${i===0?'首帧':i===j.input_map.length-1?'尾帧':'中间 '+i} · ${esc(x.code)}</a>`).join('');
 const r=result.groups.find(x=>x.key===j.profile).rows.find(x=>x.arm===j.arm);
 return `<div><h3>${j.arm}　${j.arm==='B'?'整段生成':labels[+j.arm[1]-1]}</h3><small>${p.resolution}　·　请求 ${j.request_seconds} 秒　·　${r.state==='completed'?'结算 $'+esc(r.cost):'平台未出片，费用未回传'}</small><div class="refs">${imageList}</div><pre>${esc(p.prompt)}</pre></div>`;
}
function promptCard(k){
 const jobs=trial.jobs.filter(j=>j.profile===k);
 $('config').innerHTML=`<details class="details"><summary>查看实际输入与提示词 <small>可切换四条短镜，与整段稿并排核对</small></summary><div class="row">${labels.map((v,i)=>`<button data-p="A${i+1}">${i+1}　${v}</button>`).join('')}</div><div class="cols" id="prompts"></div></details>`;
 function prompt(a){
  $('prompts').innerHTML=renderPrompt(jobs.find(x=>x.arm===a))+renderPrompt(jobs.find(x=>x.arm==='B'));
  $('config').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.p===a)));
 }
 $('config').querySelectorAll('button').forEach(b=>b.onclick=()=>prompt(b.dataset.p));
 prompt('A3');
}
function choose(k){
 const g=result.groups.find(x=>x.key===k), n=chosen?frameId:0;
 chosen=k;film.pause();film.muted=k!=='mix';film.controls=false;
 const path=media+(k==='sd2'?'sd2-B.mp4':k+'.mp4');
 film.style.aspectRatio=g?.ready||k==='archive'?'1920/620':'16/9';
 film.setAttribute('aria-label',g?.ready||k==='archive'?'左侧短镜拼接，右侧整段生成':k==='mix'?'混剪建议，有声':'Seedance 整段样片');
 film.onloadedmetadata=()=>{film.playbackRate=Number($('speed').value);go(n)};
 film.src=path;
 $('eyebrow').textContent=({sd2:'仅 B 组　·　没有完整 A 组',mix:'剪辑建议　·　有声　·　5 秒',archive:'历史素材　·　不参与本轮比较'})[k]||'新样片　·　左 A 右 B　·　开场 5 秒';
 $('models').innerHTML=Object.keys(names).map(x=>`<button data-model="${x}" aria-pressed="${k===x}">${names[x]}</button>`).join('');
 $('findings').innerHTML=remarks[k].map(t=>`<p>${esc(t)}</p>`).join('');
 const info=g?.ready?'同模型　·　A 四次生成 12 秒，变速至 5 秒　/　B 一次生成 5 秒　·　静音比画面':k==='sd2'?'只展示成功返回的整段，未混入其他模型':k==='mix'?'四个动作共 120 帧　·　复用制作台日语试配与音效':'旧版片段　·　仅供参照';
 const links=g?.ready?`<a href="compare/${k}-A.mp4" download>A 单片</a><a href="compare/${k}-B.mp4" download>B 单片</a>`:k==='sd2'?'<a href="compare/sd2-A1.mp4" target="_blank">A1 原生 4 秒 ↗</a>':'';
 $('meta').innerHTML=`<span>${info}</span><span class="row">${links}<a href="${path}" download>下载此版 ↓</a></span>`;
 if(g)promptCard(k);else $('config').replaceChildren();
 sync(n)
}
$('models').onclick=e=>{if(e.target.dataset.model)choose(e.target.dataset.model)};
function when(n){choose('k40');const f=()=>go(n);if(film.readyState)f();else film.addEventListener('loadedmetadata',f,{once:true});$('player').scrollIntoView({block:'center'})}
function report(){
 const groups=result.groups;
 const row=(k,a,b)=>{
  const g=groups.find(v=>v.key===k);
  const av=g.rows.filter(v=>v.arm!=='B'),bv=g.rows.find(v=>v.arm==='B');
  return `<tr><td>${esc(g.label)}</td><td>${a}</td><td>${b}</td><td>${g.ready?'$'+fmt(costs(g)-Number(bv.cost)):'仅 A1　$'+fmt(av[0].cost)}</td><td>$${fmt(bv.cost)}</td></tr>`
 };
 $('report').innerHTML=`<p><b>本轮先用整段定节奏，再单补手部动作。</b> 两组可灵的整段版都更接近三个目标换景点。短镜能单独保住一处动作，但共用端点有时会让上一景在下一段开头多停一拍。每种条件仅各取一次，结论限本段。</p>
 <div class="row"><button data-at="41">1.71 秒 · 水兵何时入画</button><button data-at="78">3.25 秒 · 绳圈落在哪只手</button><button data-at="104">4.33 秒 · 左掌拍栏</button><small>定位可灵 4.0，切换模型可保留帧位</small></div>
 <div class="table"><table><thead><tr><th>同模型组</th><th class="mint">A　实际换景秒数</th><th class="amber">B　实际换景秒数</th><th>A　结算</th><th>B　结算</th></tr></thead><tbody>${row('k40','2.21 / 连续推近 / 4.33','1.46 / 3.04 / 4.04')}${row('k45','1.75 / 连续推近 / 4.58','1.38 / 2.96 / 3.92')}${row('sd2','缺 3 段，未比较','单片展示')}</tbody></table></div>
 <details class="details"><summary>测试条件与读数</summary><p>以第一幕前 5 秒为准。目标是约 1.4 秒看见水兵、3 秒看清右腕、4 秒切到水兵视角。表中的时刻取自成片，按画面突变与人工查看定位。短镜版从水兵中景推进到右腕，没有明确切点。换景误差只表示节奏，手指、绳圈与演技另看。</p><p>A 预设三处共用端点，成片分别占 34、38、24、24 帧，从第二段开始跳过共用首帧，保留每段末帧。B 只做帧率和总帧数对齐。未用补帧。可灵 4.0 的 B 另附三张中间图，4.5 的 B 只给首尾图。画质档与参考数量不同，不能跨模型作严格排名。静音对照不评音频。</p></details>`;
 $('report').querySelectorAll('button').forEach(e=>e.onclick=()=>when(+e.dataset.at));
 $('billing').textContent=`本轮 15 次提交，12 次完成　·　已结算 $${result.billed}　·　3 次未回传费用，另预留 $${result.reserved}　·　预算上限 $200`
}
function beat(n){
 const c=story.clips[n];
 [...$('strip').children].forEach((b,i)=>b.setAttribute('aria-pressed',String(n===i)));
 $('beat').innerHTML=`<div><a href="${asset(c.pic)}" target="_blank" rel="noopener"><img src="${asset(c.pic)}" alt="${esc(c.title)}"></a><div class="between"><small>${esc(c.id)} · ${c.end-c.first} 帧</small><a href="${asset(c.source_pic)}" target="_blank">原分镜 ${esc(c.src)} ↗</a>${c.pose?`<a href="${asset(c.pose)}" target="_blank">起幅 ↗</a>`:''}</div></div>
 <div><span class="mark">${c.range} 秒　/　取用 ${c.seconds} 秒</span><h3>${esc(c.title)}</h3><p><b>机位　</b>${esc(c.cam)}</p><p><b>动作　</b>${esc(c.act)}</p><p><b>声音　</b>${esc(c.sound)}</p><p><b>接点　</b>${esc(c.land)}</p><p><b>核对　</b>${esc(c.check)}</p><details><summary>分段文字稿</summary><pre>${esc(c.short)}</pre></details></div>`;
}
async function init(){
 [story,trial,result]=await Promise.all(['story.json','pilot/trials.json','pilot/results.json'].map(x=>fetch(x,{cache:'no-store'}).then(r=>r.json())));
 $('steps').innerHTML=labels.map((v,i)=>`<button data-n="${bounds[i]}"><time>${[0,1.4,3,4][i].toFixed(1)}s</time>${v}</button>`).join('');
 $('steps').querySelectorAll('button').forEach(b=>b.onclick=()=>go(+b.dataset.n));
 $('strip').innerHTML=story.clips.map((x,n)=>`<button title="${esc(x.title)}" aria-label="${esc(x.title)}"><img src="${asset(x.pic)}" loading="lazy" alt="">${String(n+1).padStart(2,'0')}　${x.seconds.toFixed(1)}s</button>`).join('');
 [...$('strip').children].forEach((b,n)=>b.onclick=()=>beat(n));
 $('long').textContent=story.long;$('original').textContent=story.source;
 const q=new URLSearchParams(location.search);
 beat(4);report();choose(Object.hasOwn(names,q.get('model'))?q.get('model'):'k40')
}
init().catch(e=>$('meta').textContent='读取失败　'+e.message)
