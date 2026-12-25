/* One continuous manuscript. Scene timing follows the current text order. */
'use strict';
const $=id=>document.getElementById(id);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pad=n=>String(n).padStart(2,'0');
const tc=n=>pad(Math.floor(n/60))+':'+pad(n%60);
const slug=new URLSearchParams(location.search).get('project')||'';
const root='/?project='+encodeURIComponent(slug);
const endpoint='/api/v5/projects/'+encodeURIComponent(slug);
const storageKey='studio.screenplay.'+slug;
const media=rel=>'/media/projects/'+encodeURIComponent(slug)+'/'+rel.split('/').map(encodeURIComponent).join('/');
let project,record,doc,active=0,editing=null,dirty=false,busy=false,timer;
let motionPass=null;
const openMotion=new URLSearchParams(location.search).get('motion')==='1';
const forceChecks='固定参照物在哪？谁先移动？力从哪个接触点传到谁身上？人物靠什么支撑、制动或转向？切镜后支点、惯性和受力方向接得上吗？';

const LINT_RULES=[
  {re:/水尺[^。！？\n]*零以下|水尺向下狂退/,msg:'「水尺/零以下」易生成海面巨型温度计，建议改为退潮露礁石与铁锚'},
  {re:/山壁里，?一只蓝眼/,msg:'「山壁里一只蓝眼」易生成岩石长出怪物眼球，建议写明人物半身嵌在冰崖'},
  {re:/红线，?尽头全指着他的背/,msg:'「红线指着背」易生成二维放射激光贴图'},
  {re:/锐到几乎看不见的红指[^。！？\n]*冒出一寸/,msg:'「细红指冒出一寸」会将冥狗弱化为塑料尖锥，建议写明粘稠岩浆巨爪'},
  {re:/海床翘出一排巨齿|打翻的帽子/,msg:'「巨齿/帽子」易生成长牙岩石怪兽'},
  {re:/停[一二三四两\d]+格|黑场[一二三四两\d]+格|[一二三四两\d]+格暗影/,msg:'「停X格/黑场X格」视频模型无法识别，冲击帧请交后期引擎'},
  {re:/不画出肉掌|不切反打|没有爆光/,msg:'否定句会反向激活词元，建议改为肯定句描述画面可见物'},
  {re:/铅笔在纸上添了第二横/,msg:'纸面写字特写易生成 AI 乱码文字'}
];
const MOVE_SHOUT_RE=/「[^」]*(?:流星|双棘矛|冰河|大[—\-…]*喷火|大喷火|犬啮|冰球|冰军刀|暴雉嘴|冰冻时刻|冥狗|时光胶囊|冰[—\-…]*拳|冰拳)[^」]*」/g;

function renderStepPills(){
  const host=$('step-pills');
  if(!host)return;
  const items=[
    ['project_charter','01 美术'],
    ['script_beats','02 剧本'],
    ['segments','03 分段'],
    ['segment_trials','04 试拍'],
    ['edit','05 剪辑'],
    ['final_delivery_qa','06 成片']
  ];
  host.innerHTML=items.map(([id,label])=>id==='script_beats'
    ? `<a href="#top" class="current" onclick="return false;">${label}</a>`
    : `<a href="${esc(root+'&step='+id)}">${label}</a>`
  ).join('');
}

function scriptStats(){
  let lines=0,shouts=0;
  for(const s of scenes()){
    for(const ln of (s.body||'').split('\n')){
      if(linePattern.test(ln.trim()))lines++;
    }
    const m=(s.body||'').match(MOVE_SHOUT_RE);
    if(m)shouts+=m.length;
  }
  return {lines,shouts};
}

function sceneWarnings(s){
  const body=s?.body||'';
  const out=[];
  for(const r of LINT_RULES){
    if(r.re.test(body))out.push(r.msg);
  }
  if(body.includes('电话虫')&&!body.includes('蜗牛')){
    out.push('出现「电话虫」但未写明「生物蜗牛」，模型易误画为塑料电话机');
  }
  return out;
}

function motionNote(scene){
  const note=motionPass?.scenes.find(n=>n.id===scene.id);
  const title=note?.metadata && note.after===scene.body ? note.metadata.title : note?.title;
  return note && note.seconds===scene.seconds && title===scene.title &&
    (note.before===scene.body||note.after===scene.body) ? note:null;
}
// A timed action may start in one scene and finish in the next.
function linkedRevisions(scene){
  const group=motionNote(scene)?.group;
  if(!group)return [scene];
  const notes=motionPass.scenes.filter(n=>n.group===group);
  const first=scenes().findIndex(s=>s.id===notes[0].id);
  if(first<0||!notes.every((n,j)=>scenes()[first+j]?.id===n.id))return [];
  return scenes().slice(first,first+notes.length);
}
function motionReview(scene,i){
  const n=motionNote(scene);
  if(!n)return '';
  const revised=n.after===scene.body;
  return `<details class="motion-pass" ${openMotion?'open':''}>
    <summary>${motionPass.proposal?'剧情修订':'受力复核'}　·　${esc(n.subject)}　<small>${revised?'已纳入正文':'修订建议'}</small></summary>
    <p>${esc(n.check)}</p>
    ${revised?'':`<div class="prose">${prose(n.after,i)}</div>
    ${locked()?'':`<button data-motion="${i}">采用${esc(n.group_label||'本场')}修改</button>`}`}
  </details>`;
}
const scenes=()=>doc.scenes;
const locked=()=>project.stages[1].state.locked;
const total=()=>scenes().reduce((n,s)=>n+s.seconds,0);
const start=i=>scenes().slice(0,i).reduce((n,s)=>n+s.seconds,0);
const range=i=>tc(start(i))+'–'+tc(start(i)+scenes()[i].seconds);
const linePattern=/^([^「」]{1,24})「(.+)」$/;
const date=s=>s?new Date(s).toLocaleString('zh-CN',{hour12:false}):'';
function notify(msg,ms=3200){
  clearTimeout(timer);$('notice').textContent=msg;$('notice').hidden=false;
  if(ms)timer=setTimeout(()=>$('notice').hidden=true,ms);
}
async function request(url,payload){
  const res=await fetch(url,payload?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}:{cache:'no-store'});
  if(!res.headers.get('content-type')?.includes('application/json'))throw Error('该版本暂时无法读取');
  const data=await res.json();
  if(!res.ok||data.ok===false)throw Error(data.error||'保存失败');
  return data;
}
function fromTimeline(){
  const tl=project.script_timeline, charter=project.charter;
  const nodes=tl?.nodes?.length?tl.nodes:(project.script_beats?.acts||[]).map(a=>({act:a.title,short_title:a.title,beat_summary:a.summary,seconds:a.target_s}));
  return {title:tl?.title||charter.title,subtitle:'',premise:charter.premise||'',scenes:(nodes.length?nodes:[{}]).map((n,i)=>{
    const t=[...(n.timecode||'').matchAll(/(\d+):(\d+)/g)].map(x=>Number(x[1])*60+Number(x[2]));
    return {id:n.id||'N'+pad(i+1),act:n.act||'第一幕',title:n.short_title||'未命名场次',heading:n.title||'',
      seconds:Math.max(1,n.seconds||t[1]-t[0]||10),tempo:n.tempo||'',
      body:[n.beat_summary,n.dialogue_zh].filter(Boolean).join('\n')};
  })};
}
function status(){
  const final=record.status==='confirmed'&&!dirty;
  $('version').textContent='V'+pad(record.revision);
  $('state').textContent=busy?'正在保存…':locked()?'只读':dirty?'尚未保存':final?'已确认':record.revision?'草稿 · 待确认':'待保存';
  $('state').classList.toggle('dirty',dirty);
  $('save').disabled=busy||locked()||(!dirty&&!!record.revision);
  $('accept').disabled=busy||locked()||final;
  $('accept').hidden=final;
  $('segments').hidden=!final;
  $('segments').onclick=()=>location.assign(root+'&step=segments');
  $('accept').textContent=final?'已确认':'确认剧本';
  $('new').disabled=locked()||busy;
  document.title=(dirty?'* ':'')+(doc.title||'未命名')+' · 剧本创作';
}
function change(){
  dirty=true;status();inspector();
  try{localStorage.setItem(storageKey,JSON.stringify({revision:record.revision,doc}));}catch{}
}
function displayCover(){
  const editingTitle=editing==='title';
  const proposal=motionPass?.proposal;
  const canLoad=!locked()&&scenes().some(s=>motionNote(s)?.before===s.body&&motionNote(s).after!==s.body)&&scenes().every(motionNote);
  const preview=/^03_segments\/[\w-]+\/index\.html$/.test(proposal?.page||'')?media(proposal.page):'';
  const stats=scriptStats();
  $('cover').innerHTML=editingTitle?
    `<div class="write"><label>剧本名<input maxlength="180" data-key="title" value="${esc(doc.title)}"></label>
    <label>项目副标题<input maxlength="240" data-key="subtitle" value="${esc(doc.subtitle)}"></label>
    <label>故事梗概<textarea data-key="premise" maxlength="2000">${esc(doc.premise)}</textarea></label>
    <button class="finish" data-done>完成编辑</button></div>`:
    `<div class="stamp"><span>${esc(doc.subtitle||'剧本草稿')}</span>${locked()?'':'<button data-title>编辑标题与梗概</button>'}</div>
    <h1>${esc(doc.title||'未命名')}</h1><p>${esc(doc.premise)}</p>
    <div class="meta"><b>${tc(total())}</b><span>${new Set(scenes().map(s=>s.act)).size} 幕　${scenes().length} 场　·　${stats.lines} 句对白　·　${stats.shouts} 次核心大招</span>
    ${preview?`<a href="${esc(preview)}" target="_blank" rel="noopener">试读${esc(proposal.label)} ↗</a>`:''}
    ${canLoad?`<button id="motion-all">载入${esc(proposal?.label||'受力修订稿')}</button>`:''}
    </div>`;
}
function outline(){
  let act='',count=0,cursor=0;
  const top=$('toc').scrollTop,left=$('toc').scrollLeft;
  $('toc').innerHTML=scenes().map((s,i)=>{
    const header=(!i||act!==s.act)?`<h4>第 ${++count} 幕　${esc(s.act)}</h4>`:'';
    act=s.act;const at=tc(cursor);cursor+=s.seconds;
    return header+`<button data-jump="${i}" aria-current="${active===i}"><time>${at}</time><span>${esc(s.title||'未命名')}</span><small>${s.seconds}s</small></button>`;
  }).join('');
  $('toc').scrollTop=top;$('toc').scrollLeft=left;
}
// Keep cue offsets local so changing scene order also moves their displayed times.
const cuePattern=/^【\+(\d+(?:\.\d+)?)秒】\s*(.*)$/;
function timedCue(str,offset,duration){
  const m=str.trim().match(cuePattern);
  if(!m)return null;
  const delta=Number(m[1]);
  if(!Number.isFinite(delta)||delta>=duration)return {time:'+'+m[1]+'秒',body:m[2],late:true};
  const frame=offset+Math.floor(delta);
  return {time:tc(frame)+(m[1].includes('.')?'.'+m[1].split('.')[1]:''),body:m[2]};
}
function prose(body,i){
  const offset=start(i),duration=scenes()[i].seconds;
  return body.split('\n').map(str=>{
    const cue=timedCue(str,offset,duration);
    if(cue)return `<p class="beat"><time class="${cue.late?'late':''}" title="${cue.late?'超出本场时长，请调整秒数':'全片时间'}">${esc(cue.time)}</time><span>${esc(cue.body)}</span></p>`;
    const m=str.trim().match(linePattern);
    if(m)return `<p class="line"><b>${esc(m[1])}</b><span>${esc(m[2])}</span></p>`;
    return str?`<p class="${/^字幕/.test(str)?'direction':''}">${esc(str)}</p>`:'';
  }).join('')||'<p class="direction">点击编辑，写下这一场的画面、动作和对白。</p>';
}
function article(s,i){
  const edit=editing===s.id;
  const heading=`<div class="scene-title"><time>${range(i)}</time><span>${esc(s.heading)}</span>${locked()?'':`<button data-edit="${i}" class="${edit?'finish':''}">${edit?'完成编辑':'编辑'}</button>`}</div>`;
  const name=`<h2><em>${pad(i+1)}</em>${esc(s.title||'未命名')}</h2>`;
  const fields=`<div class="write"><div class="row">
    <label>所在幕<input data-key="act" value="${esc(s.act)}" maxlength="80"></label>
    <label>场次名<input data-key="title" value="${esc(s.title)}" maxlength="180"></label></div>
    <label>场景与时间<input data-key="heading" maxlength="250" value="${esc(s.heading)}"></label>
    <label>正文　对白单独一行，写作 人物「台词」。行首可用【+3秒】标记本场第 3 秒。
    <textarea data-key="body" maxlength="4000" rows="8">${esc(s.body)}</textarea></label>
    <details class="motion-pass"><summary>动作与受力自检</summary><p>${forceChecks}</p></details></div>`;
  return `<article class="${active===i?'active':''}" data-scene="${i}">
    ${heading}
    ${edit?fields:name+motionReview(s,i)+`<div class="prose">${prose(s.body,i)}</div>`}</article>`;
}
function inspector(){
  const s=scenes()[active], dis=locked()?'disabled':'';
  const stats=scriptStats();
  const warns=sceneWarnings(s);
  $('inspector').innerHTML=`<section><div class="stamp"><small>全片节奏</small><span class="clock">${tc(total())}</span></div>
    <div class="timeline">${scenes().map((x,i)=>`<button title="${esc(tc(start(i))+' '+x.title+' · '+x.tempo)}" aria-label="跳转到第 ${i+1} 场" data-jump="${i}" data-tone="${/击|突发|爆发|攻|变拍|裂|斩/.test(x.tempo)?'warm':'cool'}" class="${i===active?'on':''}" style="height:${/留白|缓行|尾声|同拍/.test(x.tempo)?32:/击|爆发|攻|裂|霸气/.test(x.tempo)?98:62}%;flex-grow:${x.seconds}"></button>`).join('')}</div>
    <div class="stamp"><small>第 ${pad(active+1)} 场 · ${esc(s.id)}</small><span class="clock">${range(active)}</span></div>
    <h3>${esc(s.title)}</h3>
    <div class="props"><label>时长（秒）<input type="number" id="seconds" min="1" max="3600" value="${s.seconds}" ${dis}></label>
      <label>节奏<input id="tempo" maxlength="30" value="${esc(s.tempo)}" list="tempo-types" ${dis}></label>
      <datalist id="tempo-types">${['蓄势','对峙','突发','抢攻','反击','追击','连击','爆发','重击','变拍','留白','缓行','尾声'].map(t=>`<option>${t}</option>`).join('')}</datalist></div>
    ${locked()?'':`<div class="move"><button data-move="-1" ${active?'':'disabled'}>↑ 上移</button><button data-move="1" ${active<scenes().length-1?'':'disabled'}>↓ 下移</button>
    <button class="danger" id="remove" ${scenes().length===1?'disabled':''}>删除本场</button></div>`}
    <div class="canon-card">
      <h4><span>原著与视觉编译预检</span><small>${stats.shouts<=16?'喊招克制':'喊招偏密'}</small></h4>
      <div class="canon-metrics">
        <div><b>${scenes().length}</b><small>总场次</small></div>
        <div><b>${stats.lines}</b><small>总台词</small></div>
        <div><b>${stats.shouts}</b><small>命名大招</small></div>
      </div>
      ${warns.length
        ? warns.map(w=>`<div class="lint-warn">⚠ ${esc(w)}</div>`).join('')
        : `<div class="lint-ok">✓ 本场无高危致幻比喻或帧数黑话，可直接编译为高质量视频 Prompt。</div>`}
    </div>
  </section>`;
}
function mark(i,scroll=false){
  active=i;
  document.querySelectorAll('#scenes>article').forEach((el,j)=>el.classList.toggle('active',j===i));
  document.querySelectorAll('#toc [data-jump]').forEach((el,j)=>el.setAttribute('aria-current',String(j===i)));
  const row=$('toc').querySelector('[aria-current=true]');
  if(row){
    const a=row.getBoundingClientRect(),b=$('toc').getBoundingClientRect();
    if(a.bottom>b.bottom||a.top<b.top)$('toc').scrollTop+=a.top-b.top-40;
    if(a.left<b.left||a.right>b.right)$('toc').scrollLeft+=a.left-b.left-10;
  }
  if(scroll){
    const el=$('scenes').children[i];
    $('paper').scrollTop+=el.getBoundingClientRect().top-$('paper').getBoundingClientRect().top-18;
  }
  inspector();
}
function followSceneLink(){
  if(!doc)return;
  const i=scenes().findIndex(s=>encodeURIComponent(s.id)===location.hash.slice(1));
  if(i<0)return;
  active=i;editing=null;render(true);
}
window.addEventListener('hashchange',followSceneLink);
function render(jump=false){
  status();displayCover();outline();
  $('scenes').innerHTML=scenes().map(article).join('');
  const area=$('scenes').querySelector('textarea');if(area)size(area);
  $('end').innerHTML='全剧终　／　'+tc(total())+(slug==='punk_hazard_zero'?
    '<small>剧情依据 <a href="https://one-piece.com/comics/o67/index.html" target="_blank" rel="noopener">原作第 67 卷</a> · <a href="https://one-piece.com/anime/570/index.html" target="_blank" rel="noopener">动画第 570 集</a> · <a href="https://one-piece.com/character/kuzan/index.html" target="_blank" rel="noopener">库赞</a> · <a href="https://one-piece.com/character/Sakazuki/index.html" target="_blank" rel="noopener">萨卡斯基</a><br>具体攻防、封锁港救人、两副担架与寒冰义肢独行演出为本番外创作。</small>':'');
  mark(active,jump);
}
function size(el){el.style.height='1px';el.style.height=(el.scrollHeight+4)+'px';}
function begin(i){
  if(locked())return;
  active=i;editing=scenes()[i].id;render(true);
  $('scenes').querySelector('textarea').focus({preventScroll:true});
}
function popup(label,html,button,fn){
  $('pop').innerHTML=`<div class="dialog-head"><h3>${esc(label)}</h3><button data-close aria-label="关闭">✕</button></div>`+html+
    (button?`<div class="dialog-foot"><button data-close>取消</button><button class="primary" id="proceed">${esc(button)}</button></div>`:'');
  if(button)$('proceed').onclick=()=>{$('modal').close();fn();};
  if(!$('modal').open)$('modal').showModal();
}
async function save(confirm){
  if(busy||locked())return;
  if(!doc.title.trim()&&confirm)return notify('请先填写剧本名');
  const bad=confirm?scenes().findIndex(s=>!s.title.trim()||!s.body.trim()):-1;
  if(bad>=0){mark(bad,true);return notify('请检查第 '+(bad+1)+' 场的标题和正文');}
  busy=true;status();$('workspace').inert=true;
  try{
    record=(await request(endpoint+'/screenplay',{action:confirm?'confirm':'draft',revision:record.revision,production_key:record.production_key,document:doc})).screenplay;
    doc=structuredClone(record.document);dirty=false;editing=null;
    try{localStorage.removeItem(storageKey);}catch{}
    render();notify(confirm?'剧本已确认，已更新制作版':'已保存到项目 · V'+pad(record.revision));
  }catch(e){notify(e.message,7500);}
  finally{busy=false;$('workspace').inert=false;status();}
}
function download(){
  const content=['# '+doc.title,doc.subtitle,doc.premise,...scenes().flatMap((s,i)=>['## '+pad(i+1)+'　'+s.title+'　'+range(i),s.act+' · '+s.heading+' · '+s.tempo,s.body.split('\n').map(str=>{const cue=timedCue(str,start(i),s.seconds);return cue?'**'+cue.time+'**　'+cue.body:str;}).join('\n\n')])];
  const url=URL.createObjectURL(new Blob([content.join('\n\n')],{type:'text/markdown;charset=utf-8'}));
  const a=document.createElement('a');a.download=doc.title+'-V'+pad(record.revision)+(dirty?'-本地修改':'')+'.md';a.href=url;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000);
}
function versions(){
  popup('版本记录',`<p>当前 V${pad(record.revision)}　${date(record.saved_at)}<br>选择旧版可以打开副本，保存后成为新版本。</p>`+
    (record.history.length?record.history.map(n=>`<button class="hist" data-ver="${n}">查看 V${pad(n)} ↗</button>`).join(''):'<p>尚无历史版本。</p>'));
}
function manuscript(source){
  const copy=structuredClone(source);
  for(const scene of copy.scenes)delete scene.reference;
  return copy;
}
function restore(old){
  doc=manuscript(old.document);active=0;editing=null;change();render();$('paper').scrollTop=0;
}
$('paper').addEventListener('input',e=>{
  const key=e.target.dataset.key;if(!key)return;
  const el=e.target.closest('article');
  const s=el?scenes()[Number(el.dataset.scene)]:doc;
  s[key]=e.target.value;
  if(key==='body')size(e.target);
  if(el&&(key==='title'||key==='act')){outline();if(key==='title'&&Number(el.dataset.scene)===active)$('inspector').querySelector('h3').textContent=s.title;}
  change();
});
$('paper').addEventListener('dblclick',e=>{
  const el=e.target.closest('article');
  if(el&&e.target.closest('.prose')&&!e.target.closest('.motion-pass'))begin(Number(el.dataset.scene));
});
$('inspector').addEventListener('change',e=>{
  const input=e.target;if(!['seconds','tempo'].includes(input.id))return;
  const s=scenes()[active];
  if(!input.checkValidity()||(input.id==='seconds'&&!input.value)){
    notify('请填写 1 至 3600 的整数秒数');input.value=s.seconds;return;
  }
  s[input.id]=input.id==='seconds'?Number(input.value):input.value;
  change();render();
});
let frame=0;
$('paper').addEventListener('scroll',()=>{
  cancelAnimationFrame(frame);
  frame=requestAnimationFrame(()=>{
    if(!doc||busy||$('modal').open||$('inspector').querySelector('input:focus'))return;
    const p=$('paper'),top=p.getBoundingClientRect().top;
    let index=0;
    for(const [i,el] of [...$('scenes').children].entries())if(el.getBoundingClientRect().top<=top+105)index=i;
    if(p.scrollHeight-p.clientHeight-p.scrollTop<3)index=scenes().length-1;
    if(index!==active)mark(index);
  });
});
document.addEventListener('click',async e=>{
  if(busy||!doc)return;
  const b=e.target.closest('button');
  if(!b){
    const el=e.target.closest('[data-scene]');
    if(el&&!e.target.closest('input,textarea,label')&&!window.getSelection().toString()){
      const i=Number(el.dataset.scene);
      if(i!==active)mark(i);
    }
    return;
  }
  const d=b.dataset;
  if('close' in d)return $('modal').close();
  if(!locked()&&('motion' in d||b.id==='motion-all')){
    const all=b.id==='motion-all', index=all?active:Number(d.motion);
    const items=all?scenes():linkedRevisions(scenes()[index]);
    if(!items.length||!items.every(motionNote))return notify('场次或正文有变化，请重新核对修订稿。');
    const linked=!all&&items.length>1;
    const scope=linked?`<p>${items.map(s=>esc(s.title)).join('、')} 共同衔接同一段动作，将一起载入。</p>`:'';
    const proposal=motionPass.proposal;
    popup(all?'载入'+(proposal?.label||'全片受力修订稿')+'？':linked?'采用这组场次的修改？':'采用本场的修改？',
      scope+'<p>只修改编辑区。保存和确认仍由你操作，原有的试拍文件会保留。</p>','载入编辑区',()=>{
        for(const s of items){
          const note=motionNote(s);
          const original=record.document?.scenes.find(n=>n.id===s.id);
          s.body=note.after;
          for(const k of ['title','act','heading','tempo']){
            if(typeof note.metadata?.[k]==='string'&&s[k]===original?.[k])s[k]=note.metadata[k];
          }
        }
        if(all&&typeof proposal?.premise==='string'&&doc.premise===record.document?.premise)doc.premise=proposal.premise;
        active=index;editing=null;change();render(true);
      });
    return;
  }
  if('jump' in d){
    active=Number(d.jump);editing=null;
    history.replaceState(null,'','#'+encodeURIComponent(scenes()[active].id));render(true);return;
  }
  if('edit' in d){const i=Number(d.edit);if(editing!==scenes()[i].id)return begin(i);editing=null;active=i;render(true);return;}
  if('title' in d){editing='title';render();$('cover').querySelector('input').focus();return;}
  if('done' in d){editing=null;render();return;}
  if('move' in d){
    const i=active+Number(d.move);scenes().splice(i,0,...scenes().splice(active,1));active=i;
    change();render(true);return;
  }
  if('ver' in d){
    try{
      const old=await request(media('02_script/versions/'+d.ver+'.json'));
      popup('V'+pad(old.revision)+' · '+old.document.title,`<p>${date(old.saved_at)} · ${old.document.scenes.length} 场</p><p>${esc(old.document.premise)}</p><p>${esc(old.document.scenes[0].body.slice(0,155))}</p>`+
        (dirty?'<p>载入会替换本页未保存的修改。</p>':''),locked()?'':'载入为草稿',()=>restore(old));
    }catch(e){$('modal').close();notify(e.message);}
    return;
  }
  switch(b.id){
    case 'new':
      scenes().splice(active+1,0,{id:'S'+crypto.randomUUID().replaceAll('-',''),act:scenes()[active].act,title:'新场次',seconds:10,heading:'',tempo:'',body:''});
      change();begin(active+1);break;
    case 'remove':
      popup('删除本场？','<p>将移除「'+esc(scenes()[active].title)+'」，并重新计算后续时码。</p>','删除本场',()=>{
        scenes().splice(active,1);active=Math.min(active,scenes().length-1);editing=null;change();render(true);
      });break;
    case 'export':download();break;
    case 'history':versions();break;
    case 'save':save(false);break;
    case 'accept':
      popup('确认《'+doc.title+'》？',`<p>${scenes().length} 场 · ${tc(total())}。确认后将保存全文并更新制作版。当前版本会保存在版本记录中。</p><p>动作与受力自检</p><p>${forceChecks}</p>`,'确认剧本',()=>save(true));break;
  }
});
document.addEventListener('keydown',e=>{
  if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='s'){
    e.preventDefault();if(doc&&!$('modal').open&&!$('save').disabled)save(false);
  }
  if(e.isComposing||!doc||$('modal').open)return;
  if(e.key==='Escape'&&editing){editing=null;render();}
});
window.addEventListener('beforeunload',e=>{if(dirty||busy){e.preventDefault();e.returnValue='';}});
window.addEventListener('pageshow',e=>{if(e.persisted&&!dirty)location.reload();});
async function boot(){
  if(!/^[a-z0-9_-]+$/.test(slug))throw Error('请从画布选择项目后打开剧本');
  $('back').href=root;
  $('production').href=root+'&step=script_beats&view=shots';
  renderStepPills();
  project=(await request(endpoint)).project;
  record=project.screenplay;
  if(record.has_motion_pass ?? (openMotion || record.status==='confirmed')){
    try{
      const pass=await request(media('02_script/motion_pass.json'));
      if(pass.revision===record.revision&&pass.published_key===record.published_key&&Array.isArray(pass.scenes)&&
         pass.scenes.every(n=>n&&typeof n.before==='string'&&typeof n.after==='string'&&n.after.trim()))
        motionPass=pass;
    }catch{/* No proposed revision for this manuscript. */}
  }
  $('production').hidden=!locked();
  doc=manuscript(record.document||fromTimeline());
  $('notice').hidden=true;$('workspace').hidden=false;
  render();
  if(location.hash)followSceneLink();
  if(locked())notify('剧本目前只读，可在左下角解锁编辑。',6500);
  try{
    const cached=JSON.parse(localStorage.getItem(storageKey));
    if(cached?.doc&&!locked())popup('发现本机未保存的修改',`<p>这份修改来自 V${pad(cached.revision)}，项目当前为 V${pad(record.revision)}。是否恢复到编辑区？项目中的版本会保留。</p>`,'恢复修改',()=>restore({document:cached.doc}));
  }catch{}
}
boot().catch(e=>notify('剧本打开失败 · '+e.message,0));
