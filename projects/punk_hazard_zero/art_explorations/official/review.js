const $=id=>document.getElementById(id);
const modal=$('viewer'),online=location.protocol!=='file:';
const project='/api/v5/projects/'+catalog.project;
const workbench=(online?'':'http://127.0.0.1:8787')+'/?project='+catalog.project;
$('project').href=workbench+'&group=official';
const environment=r=>r.asset_category==='场景';
const filters={all:'全部 '+catalog.entries.length,place:'庞克哈萨德环境 '+catalog.entries.filter(environment).length,together:'同框与招式',blue:'青雉',red:'赤犬',action:'交锋构图',tv:'仅动画'};
const indexed=new Map(catalog.entries.map(r=>[r.id,r]));
let base=new Set(),selected=new Set(),revision=0,shown=[],current='',filter='all',ready=false,writing=false;
const esc=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function match(r){
  if(filter==='picks')return selected.has(r.id);
  if(filter==='tv')return !!r.episode;
  if(filter==='place')return environment(r);
  if(filter==='blue')return r.group==='kuzan'||['OP01','OP02','OP10','OP11'].includes(r.id);
  if(filter==='red')return r.group==='sakazuki'||['OP01','OP03','OP12'].includes(r.id);
  return filter==='all'||filter===r.group;
}
const badge=r=>r.episode?'第 '+r.episode+' 话':r.category;
const pick=r=>`<div class="picks"><button data-pick="${r.id}">选作参考</button></div>`;
const source=r=>`<a class="source" href="${esc(r.url)}" target="_blank" rel="noopener">官方出处 ↗</a>`;
function status(msg,error=false){$('status').textContent=msg;$('status').dataset.error=error;}
function dirty(){return base.size!==selected.size||[...selected].some(id=>!base.has(id));}
function update(){
  document.querySelectorAll('[data-pick]').forEach(btn=>{
    const yes=selected.has(btn.dataset.pick);
    btn.classList.toggle('on',yes);
    btn.setAttribute('aria-pressed',yes);
    btn.textContent=yes?'已选参考':'选作参考';
    btn.setAttribute('aria-label',btn.textContent+' '+btn.dataset.pick);
    btn.disabled=writing||!ready;
    btn.closest('article')?.classList.toggle('mark',yes);
  });
  $('shortlist').querySelector('strong').textContent=selected.size;
  $('shortlist').setAttribute('aria-pressed',filter==='picks');
  $('save').disabled=!ready||writing||!online||!dirty();
  $('place').disabled=!ready||writing||!online||!selected.size;
  $('download').disabled=!selected.size;
}
function tile(r){
  return `<article>
  <button class="photo ${r.width<r.height?'portrait':''}" data-zoom="${r.id}" aria-label="放大 ${r.id} ${esc(r.title)}">
  <img src="${r.file}" alt="${esc(r.title)}"><span class="code">${r.id} <span>${badge(r)}</span></span><span class="bigger">放大 ↗</span></button>
  <div class="desc"><div class="name"><h3>${esc(r.title)}</h3><span>${esc(r.context)}</span></div>
  <p>${esc(r.description)}</p><div class="cardfoot">${pick(r)}${source(r)}</div></div></article>`;
}
function render(){
  $('tabs').innerHTML=Object.entries(filters).map(([name,label])=>`<button data-filter="${name}" aria-pressed="${filter===name}">${label}</button>`).join('');
  shown=catalog.entries.filter(match);
  const grouped=['all','together','action','place','tv'].includes(filter);
  $('wall').innerHTML=!shown.length?'<p class="empty">还没有选图。打开「全部」可以跨组选择。</p>':grouped?
    catalog.groups.map((g,i)=>{
      const list=shown.filter(r=>r.group===g.id);if(!list.length)return '';
      return `<section class="group"><div class="heading"><div class="line"><span class="letter">0${i+1}</span><h2>${esc(g.title)}</h2></div><p>${esc(g.description)}</p></div><div class="grid">${list.map(tile).join('')}</div></section>`;
    }).join(''):`<div class="grid compare">${shown.map(tile).join('')}</div>`;
  update();
}
function view(id){
  const r=indexed.get(id);if(!r)return;
  current=id;
  modal.innerHTML=`<div class="modalnav"><strong>${id}　${esc(r.title)}　·　${badge(r)}</strong>
    <div class="tools"><button data-step="-1">← 上张</button><button data-step="1">下张 →</button><button data-close>关闭 ×</button></div></div>
    <img src="${r.file}" alt="${esc(r.title)}">
    <section><div class="caption"><b>${esc(r.context)}</b>${esc(r.description)}
    <small>${esc(r.source)}　·　${r.width} × ${r.height}</small></div>
    <div class="dialogLinks">${source(r)}<a class="source" href="${r.file}" target="_blank" rel="noopener">查看原图 ↗</a>${pick(r)}</div></section>`;
  update();
  if(!modal.open)modal.showModal();
}
function step(by){view(shown[(shown.findIndex(r=>r.id===current)+by+shown.length)%shown.length].id);}
function switchTo(next){
  filter=next;
  history.replaceState(null,'','#'+next);render();window.scrollTo(0,0);
}
document.addEventListener('click',event=>{
  const b=event.target.closest('button');if(!b)return;
  const d=b.dataset;
  if(d.filter)switchTo(d.filter);
  if(b===$('shortlist'))switchTo(filter==='picks'?'all':'picks');
  if(d.zoom)view(d.zoom);
  if(d.pick&&ready&&!writing){
    if(selected.has(d.pick))selected.delete(d.pick);else selected.add(d.pick);
    if(filter==='picks'&&!modal.open)render();else update();
    status(!online?'离线查看 · 可导出清单':dirty()?'有未保存的选择':'选择已同步');
  }
  if(d.step)step(+d.step);
  if('close' in d)modal.close();
});
document.addEventListener('keydown',event=>{
  if(modal.open&&['ArrowLeft','ArrowRight'].includes(event.key))step(event.key==='ArrowLeft'?-1:1);
});
modal.onclose=()=>{if(filter==='picks')render();};
async function submit(action,extra={}){
  const r=await fetch(project+'/provenance',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({action,revision,...extra})});
  const res=await r.json();
  if(!r.ok||!res.ok)throw Error(res.error||'操作失败，请导出清单');
  return res;
}
async function save(place){
  if(!ready||writing||!online||(place?!selected.size:!dirty()))return;
  writing=true;update();status('正在保存…');
  try{
    if(dirty()){
      const {selection}=await submit('save_reference_picks',{ids:[...selected]});
      revision=selection.revision;base=new Set(selection.ids);
    }
    if(place){
      status('正在加入画布…');
      const {added}=await submit('place_reference_picks');
      status(added?'画布已新增 '+added+' 张':'所选原图已在画布上');
    }else status('项目已保存 · '+base.size+' 张');
  }catch(e){status(e.message,true);}
  finally{writing=false;update();}
}
$('save').onclick=()=>save(false);
$('place').onclick=()=>save(true);
$('download').onclick=async()=>{
  const a=document.createElement('a');
  const rows=[...selected].map(id=>indexed.get(id));
  a.href=URL.createObjectURL(new Blob([JSON.stringify({project:catalog.project,entries:rows},null,2)],{type:'application/json'}));
  a.download='庞克哈萨德_官方原图初选.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1200);
};
window.addEventListener('beforeunload',e=>{if(online&&dirty()){e.preventDefault();e.returnValue='';}});
async function init(){
  const route=location.hash.slice(1);
  if(Object.hasOwn(filters,route)||route==='picks')filter=route;
  if(online){
    try{
      const r=await fetch('selection.json',{cache:'no-store'});if(!r.ok)throw Error();
      const data=await r.json();revision=data.revision;
      if(!Number.isInteger(revision)||!data.ids.every(id=>indexed.has(id)))throw Error();
      base=new Set(data.ids);selected=new Set(base);
      status(base.size?'项目已保存 · '+base.size+' 张':'待初选');
      ready=true;
    }catch{status('暂时无法读取项目选择，请刷新。',true);}
  }else{
    ready=true;status('本地文件模式 · 可导出清单');$('save').hidden=$('place').hidden=true;
  }
  render();if(indexed.has(route))view(route);
}
init();

