const $=id=>document.getElementById(id), viewer=$('viewer'), online=location.protocol!=='file:';
const project='punk_hazard_zero', base=(online?'':'http://127.0.0.1:8787')+'/?project='+project;
const collection='06', bank=base+'&panel=assets&collection=art-'+collection+'&fullscreen=1';
const src=rel=>'../../'+rel.split('/').map(encodeURIComponent).join('/');
const selected=new Set(), notes={};
let ready=false,busy=false,revision=0,saved='',pickedOnly=false,current,split=false,family='';
const shown=()=>cards.filter(r=>pickedOnly?selected.has(r.code):!family||r.group===family);
const families=[...new Set(cards.map(x=>x.group))];
const role={R2:'青雉',S2:'赤犬',T2:'跨海研究所',U2:'背向而过',V2:'冰焰咬合',W2:'十日后的白昼'};
let refCode='';
$('families').innerHTML=families.map((g,i)=>`<button data-family="${i}" aria-pressed="false">${g}　4</button>`).join('');
$('families').onclick=e=>{const g=families[e.target.dataset.family];if(!g)return;family=g===family?'':g;pickedOnly=false;render();};
const state=()=>({ids:cards.filter(r=>selected.has(r.code)).map(r=>r.code),notes:{...notes}});
const dirty=()=>ready&&JSON.stringify(state())!==saved;
const details=r=>`<a target="_blank" rel="noopener" href="${bank}&inspect=${encodeURIComponent(r.output)}">生成详情 ↗</a>`;
const pick=r=>`<div class="picks"><button data-pick="${r.code}" aria-label="保留 ${r.code}">保留</button></div>`;
$('trial').href=base+'&step=character_bible&scene=D01';
$('board').href=base;
function status(text,bad=false){$('status').textContent=text;$('status').classList.toggle('bad',bad);}
function paint(){
  document.querySelectorAll('[data-family]').forEach(b=>b.setAttribute('aria-pressed',!pickedOnly&&families[b.dataset.family]===family));
  $('all').setAttribute('aria-pressed',!pickedOnly&&!family);
  $('shortlist').setAttribute('aria-pressed',pickedOnly);
  $('shortlist').querySelector('strong').textContent=selected.size;
  $('save').disabled=!online||busy||!dirty();
  $('place').disabled=!online||busy||!ready||!selected.size;
  $('export').disabled=!selected.size&&!Object.keys(notes).length;
  document.querySelectorAll('[data-pick]').forEach(b=>{
    const yes=selected.has(b.dataset.pick);
    b.textContent=yes?'已保留':'保留';b.setAttribute('aria-pressed',yes);b.classList.toggle('on',yes);
    b.closest('article')?.classList.toggle('mark',yes);b.disabled=busy||!ready;
  });
  document.querySelectorAll('textarea').forEach(t=>t.disabled=busy||!ready);
}
function render(){
  $('wall').innerHTML=shown().map(r=>`<article>
    <button class="photo" data-open="${r.code}" aria-label="放大 ${r.code} ${r.title}">
      <img alt="${r.title}" src="${src(r.output)}"><span class="code">${r.code}</span><span class="bigger">对照参考</span></button>
    <div class="desc">
      <div class="cardname"><h3>${r.title}</h3><span>${r.group}</span></div><p>${r.phase}</p>
      <div class="cardfoot">${pick(r)}<button class="note-toggle" data-note>批注</button>${details(r)}</div>
      <textarea data-code="${r.code}" maxlength="2000" placeholder="想保留或修改的细节" aria-label="${r.code} 批注" hidden></textarea>
    </div></article>`).join('')||'<p class="empty">尚未选择美术图。点「全部 36 张」返回。</p>';
  document.querySelectorAll('textarea').forEach(t=>{t.value=notes[t.dataset.code]||'';t.hidden=!t.value;});
  paint();
}
function show(code){
  const r=cards.find(x=>x.code===code);if(!r)return;
  current=code;
  if(!r.refs.includes(refCode))refCode=r.refs[0];
  const index=r.refs.indexOf(refCode);
  const buttons=r.refs.map(x=>`<button data-ref="${x}" aria-pressed="${x===refCode}">${x}　${role[x]}</button>`).join('');
  viewer.innerHTML=`<div class="modalnav"><strong>${r.code}　${r.title}</strong><div class="tools">
    ${details(r)}<a href="${src(r.output)}" target="_blank" rel="noopener">原图 ↗</a>
    <button data-step="-1">← 上张</button><button data-step="1">下张 →</button><button data-close>关闭 ×</button></div></div>
    <div class="pair ${split?'split':''}">${split?`<figure><img src="${src(r.inputs[index])}" alt="${role[refCode]}"><figcaption><div class="compare-inputs" aria-label="切换输入参考">${buttons}</div></figcaption></figure>`:''}
    <figure><img src="${src(r.output)}" alt="${r.title}"><figcaption>${r.code}　${r.title} · ${r.size.join(' × ')}</figcaption></figure></div>
    <section><button id="compare" data-compare>${split?'只看候选':'对照参考 · '+r.refs.length+' 张'}</button><div class="modaltext">${r.note}</div>${pick(r)}</section>`;
  if(!viewer.open)viewer.showModal();paint();
}
function step(dir){
  const list=shown();if(!list.length)return viewer.close();
  const i=list.findIndex(r=>r.code===current);
  show(list[(i+dir+list.length)%list.length].code);
}
function edited(){status(!online?'离线 · 可导出':dirty()?'初选未保存':revision?'已保存':'待初选');paint();}
$('all').onclick=()=>{family='';pickedOnly=false;render();};
$('shortlist').onclick=()=>{pickedOnly=!pickedOnly;render();};
$('size').onclick=()=>{$('size').textContent=$('wall').classList.toggle('compact')?'放大卡片':'缩小卡片';};
document.addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return;
  const d=b.dataset;
  if(d.open)show(d.open);
  if(d.ref){refCode=d.ref;show(current);}
  if('compare' in d){split=!split;show(current);}
  if(d.step)step(+d.step);
  if('close' in d)viewer.close();
  if('note' in d){const t=b.closest('article').querySelector('textarea');t.hidden=!t.hidden;if(!t.hidden)t.focus();}
  if(d.pick&&ready&&!busy){
    if(selected.has(d.pick))selected.delete(d.pick);else selected.add(d.pick);
    if(pickedOnly&&!viewer.open)render();edited();
  }
});
document.addEventListener('input',e=>{
  const key=e.target.dataset.code;if(!key||!ready||busy)return;
  if(e.target.value.trim())notes[key]=e.target.value.trim();else delete notes[key];edited();
});
viewer.onclose=()=>{if(pickedOnly)render();};
viewer.onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();step(e.key==='ArrowRight'?1:-1);}};
async function submit(action,extra={}){
  const response=await fetch('/api/v5/projects/'+project+'/provenance',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action,collection,revision,...extra})});
  const result=await response.json();
  if(!response.ok||!result.ok)throw Error(result.error||'保存失败，请导出初选');
  return result;
}
async function persist(place){
  if(!online||!ready||busy)return;
  busy=true;paint();status('正在保存…');
  try{
    if(dirty()){
      const {selection}=await submit('save_reference_picks',state());
      revision=selection.revision;saved=JSON.stringify(state());
    }
    if(place){
      const {added,group}=await submit('place_reference_picks');
      $('board').href=base+'&group='+encodeURIComponent(group);$('board').textContent='查看已选分组 ↗';
      status(added?'已上画布 '+added+' 张':'已在画布上');
    }else status('初选已保存');
  }catch(e){status(e.message,true);}
  finally{busy=false;paint();}
}
$('save').onclick=()=>persist(false);
$('place').onclick=()=>persist(true);
$('export').onclick=()=>{
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(state(),null,2)],{type:'application/json'}));
  a.download='庞克哈萨德_人物与海岸初选.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
window.addEventListener('beforeunload',e=>{if(online&&dirty()){e.preventDefault();e.returnValue='';}});
async function init(){
  render();
  try{
    if(online){
      const res=await fetch('selection.json',{cache:'no-store'});if(!res.ok)throw Error();
      const data=await res.json();
      if(!Number.isInteger(data.revision)||!data.ids.every(code=>cards.some(r=>r.code===code)))throw Error();
      revision=data.revision;data.ids.forEach(id=>selected.add(id));Object.assign(notes,data.notes||{});
    }else $('save').hidden=$('place').hidden=true;
    saved=JSON.stringify(state());ready=true;edited();
  }catch{status('读取失败，请刷新后重试',true);}
  const hash=location.hash.slice(1);
  pickedOnly=hash==='picked';render();if(hash)show(hash);
}
init();
