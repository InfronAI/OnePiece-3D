const $=id=>document.getElementById(id),viewer=$('viewer'),online=location.protocol!=='file:';
const project='punk_hazard_zero',base=(online?'':'http://127.0.0.1:8787')+'/?project='+project;
const stages={all:'全部 24',R:'青雉',S:'赤犬',T:'空间',U:'交锋',V:'材质',W:'余波'};
const tips={
  R:'前三张取大将时期的造型，第四张试离队后的毛领和圆镜。',
  S:'比较帽檐、领口和肩线。白色西装单列为元帅时期的对照。',
  T:'从原图里的海墙、冰刃和熔岩推演地貌，岛上的建筑与地形为新设计。',
  U:'借其他交手画面的机位和距离，重新设想青雉与赤犬的对决。',
  V:'从制服、眼罩、冰刀和熔岩中，选出能单独讲故事的近景。',
  W:'试四种收尾的光线，从离岛的背影到镜面里最后的火光。'
};
const origin=rel=>'../../'+rel.split('/').map(encodeURIComponent).join('/');
const find=code=>cards.find(c=>c.code===code);
const models=Object.fromEntries(cards.map(c=>[c.engine,c.label]));
const details=r=>`<a href="${base}&inspect=${encodeURIComponent(r.output)}" target="_blank" rel="noopener">来源与重新生成 ↗</a>`;
const mark=code=>`<div class="picks"><button data-pick="${code}" aria-label="保留 ${code}">保留</button></div>`;
const selected=new Set(),notes={};
let filter='all',model='',shown=[],current='',compare=-1,ready=false,busy=false,revision=0,baseline;
$('board').href=base+'&group=official';
$('model').innerHTML='<option value="">全部模型</option>'+Object.entries(models).map(([k,v])=>`<option value="${k}">${v}</option>`).join('');
function state(){return {ids:cards.filter(r=>selected.has(r.code)).map(r=>r.code),notes:{...notes}};}
function dirty(){return ready&&JSON.stringify(state())!==baseline;}
function status(txt,bad=false){$('status').textContent=txt;$('status').classList.toggle('bad',bad);}
function paint(){
  $('shortlist').querySelector('strong').textContent=selected.size;
  $('shortlist').setAttribute('aria-pressed',filter==='picked');
  $('save').disabled=!online||busy||!dirty();
  $('place').disabled=!online||busy||!ready||!selected.size;
  $('export').disabled=!selected.size&&!Object.keys(notes).length;
  document.querySelectorAll('[data-pick]').forEach(b=>{
    const yes=selected.has(b.dataset.pick);b.classList.toggle('on',yes);b.setAttribute('aria-pressed',yes);
    b.textContent=yes?'已保留':'保留';b.disabled=busy||!ready;
    b.closest('article')?.classList.toggle('mark',yes);
  });
  document.querySelectorAll('[data-text]').forEach(t=>t.disabled=busy||!ready);
}
function tile(r){
  const urls=r.refs.map((code,i)=>`<a href="${origin(r.inputs[i])}" target="_blank" rel="noopener" title="打开输入图 ${code}">${code}</a>`).join('');
  return `<article><button class="photo" data-open="${r.code}" aria-label="放大 ${r.code} ${r.title}"><img loading="lazy" alt="${r.title}" src="${origin(r.output)}"><span class="code">${r.code}</span><span class="bigger">对照原图 ↗</span></button>
  <div class="desc"><div class="cardname"><h3>${r.title}</h3><span>${r.phase}</span></div>
  <small class="by">${r.medium}　·　${r.label}</small><p>${r.note}</p><div class="refs"><small>原图</small>${urls}</div>
  <div class="cardfoot">${mark(r.code)}<button class="note-toggle" data-note="${r.code}">批注</button>${details(r)}</div>
  <textarea data-text="${r.code}" aria-label="${r.code} 批注" maxlength="2000" placeholder="想保留的细节、下一轮的变化…" hidden></textarea></div></article>`;
}
function render(){
  $('tabs').innerHTML=Object.entries(stages).map(([k,v])=>`<button data-tab="${k}" aria-pressed="${k===filter}">${v}</button>`).join('');
  shown=cards.filter(r=>(!model||r.engine===model)&&(filter==='all'||filter===r.code[0]||filter==='picked'&&(selected.has(r.code)||notes[r.code])));
  $('wall').innerHTML=!shown.length?'<p class="empty">没有匹配的图片。点击「全部」可重新选择。</p>':
    (model||filter==='picked'?`<div class="grid compare">${shown.map(tile).join('')}</div>`:
    [...new Set(shown.map(r=>r.code[0]))].map(k=>{
      const row=shown.filter(r=>r.code.startsWith(k));
      return `<section class="group"><div class="heading"><div class="line"><span class="letter">${k}</span><h2>${row[0].group}</h2></div><p>${tips[k]}</p></div><div class="grid">${row.map(tile).join('')}</div></section>`;
    }).join(''));
  document.querySelectorAll('[data-text]').forEach(t=>{t.value=notes[t.dataset.text]||'';t.hidden=!t.value;});
  paint();
}
function show(code,i=-1){
  const r=find(code);if(!r)return;current=code;compare=i;
  const frame=(rel,label)=>`<figure><img src="${origin(rel)}" alt="${label}"><figcaption>${label}</figcaption></figure>`;
  viewer.innerHTML=`<div class="modalnav"><strong>${code}　${r.title}</strong><div class="tools">${details(r)}<a href="${origin(r.output)}" target="_blank" rel="noopener">大图 ↗</a><button data-step="-1">← 上张</button><button data-step="1">下张 →</button><button data-close>关闭 ×</button></div></div>
  <div class="pair ${i>=0?'compare':''}">${i>=0?frame(r.inputs[i],r.refs[i]+' · 输入原图'):''}${frame(r.output,r.code+' · '+r.label)}</div>
  <section><div class="switches"><button data-ref="-1" aria-pressed="${i===-1}">只看候选</button>
  ${r.refs.map((id,n)=>`<button data-ref="${n}" aria-pressed="${n===i}">对照 ${id}</button>`).join('')}
  ${i>=0?`<a href="${r.input_urls[i]}" target="_blank" rel="noopener">官方出处 ↗</a>`:''}</div>${mark(code)}</section>
  <section><div class="modaltext">${r.note}　·　${r.size.join(' × ')}　·　${r.engine==='imagegen'?'内置 imagegen':'Infron / '+r.model+' · $'+r.cost_usd}</div></section>`;
  paint();if(!viewer.open)viewer.showModal();
}
function step(dir){
  const next=shown[(shown.findIndex(r=>r.code===current)+dir+shown.length)%shown.length];
  if(next)show(next.code,compare<0?-1:0);
}
function edited(){status(!online?'离线 · 可导出':dirty()?'初选未保存':'已保存');paint();}
function switchTab(tab){
  filter=tab;model=$('model').value='';history.replaceState(null,'','#'+tab);render();window.scrollTo(0,0);
}
$('model').onchange=e=>{model=e.target.value;if(filter==='picked'||model)filter='all';render();window.scrollTo(0,0);};
$('shortlist').onclick=()=>switchTab(filter==='picked'?'all':'picked');
document.addEventListener('click',event=>{
  const b=event.target.closest('button');if(!b)return;
  const d=b.dataset;
  if(d.tab)switchTab(d.tab);
  if(d.open)show(d.open);
  if(d.step)step(+d.step);
  if('close' in d)viewer.close();
  if('ref' in d)show(current,+d.ref);
  if(d.note){const t=b.closest('article').querySelector('textarea');t.hidden=!t.hidden;if(!t.hidden)t.focus();}
  if(d.pick&&ready&&!busy){
    selected.has(d.pick)?selected.delete(d.pick):selected.add(d.pick);
    if(filter==='picked'&&!viewer.open)render();edited();
  }
});
document.addEventListener('input',e=>{
  const k=e.target.dataset.text;if(!k||!ready||busy)return;
  const value=e.target.value.trim();if(value)notes[k]=value;else delete notes[k];edited();
});
viewer.onclose=()=>{if(filter==='picked')render();};
document.addEventListener('keydown',e=>{
  if(viewer.open&&['ArrowLeft','ArrowRight'].includes(e.key))step(e.key==='ArrowLeft'?-1:1);
});
async function submit(action,extra={}){
  const response=await fetch('/api/v5/projects/'+project+'/provenance',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action,collection:'04',revision,...extra})});
  const res=await response.json();
  if(!response.ok||!res.ok)throw Error(res.error||'保存失败，请导出清单');
  return res;
}
async function persist(place){
  if(!ready||!online||busy)return;
  busy=true;paint();status('正在保存…');
  try{
    if(dirty()){
      const {selection}=await submit('save_reference_picks',state());
      revision=selection.revision;baseline=JSON.stringify(state());
    }
    if(place){
      const {added,group}=await submit('place_reference_picks');
      $('board').href=base+'&group='+group;
      $('board').textContent='查看已选分组 ↗';
      status(added?'已上画布 '+added+' 张':'已在画布上');
    }else status('已保存');
  }catch(e){status(e.message,true);}
  finally{busy=false;paint();}
}
$('save').onclick=()=>persist(false);
$('place').onclick=()=>persist(true);
$('export').onclick=()=>{
  const data=cards.filter(r=>selected.has(r.code)||notes[r.code]).map(r=>({...r,picked:selected.has(r.code),comment:notes[r.code]||''}));
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
  a.download='庞克哈萨德_第四轮初选.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
window.addEventListener('beforeunload',e=>{if(online&&dirty()){e.preventDefault();e.returnValue='';}});
async function init(){
  const start=location.hash.slice(1);if(Object.hasOwn(stages,start)||start==='picked')filter=start;
  if(online)try{
    const r=await fetch('selection.json',{cache:'no-store'});if(!r.ok)throw Error();
    const data=await r.json();if(!Number.isInteger(data.revision)||!data.ids.every(find))throw Error();
    revision=data.revision;data.ids.forEach(k=>selected.add(k));Object.assign(notes,data.notes||{});
    baseline=JSON.stringify(state());ready=true;status(revision?'已保存':'待初选');
    if(selected.size)$('board').href=base+'&group=art04-selected';
  }catch{status('初选读取失败，请刷新',true);}
  else{ready=true;$('place').hidden=$('save').hidden=true;status('离线 · 可导出');}
  render();if(find(start))show(start);
}
init();
