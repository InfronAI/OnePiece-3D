
const $=id=>document.getElementById(id), viewer=$('viewer');
const round=document.body.dataset.round;
const base=(location.protocol==='file:'?'http://127.0.0.1:8787':'')+'/?project=punk_hazard_zero';
$('board').href=base+'&group=round-'+round;
$('archive').href=base+'&panel=art-archive'+(round==='03'?'-03':'');
const key='onepiece.art.punk_hazard_zero.'+round;
let state={chosen:[],notes:{}},filter='all',shown=[],current;
try{state=JSON.parse(localStorage.getItem(key))||state;}catch{}
const chosen=new Set(state.chosen),notes=state.notes;
const models=round==='03'?Object.fromEntries(cards.map(r=>[r.engine,r.label])):{seedream:'Seedream 4.5',banana:'Nano Banana Pro',gpt:'GPT Image 2'};
const tabs=round==='03'?{all:'全部方向',J:'青雉',K:'赤犬与对照',L:'场景',M:'打斗',P:'道具',Q:'光色'}:{all:'全部方向',F:'冰',G:'熔岩',H:'冲击',I:'人物',...models};
if($('model')){
  $('model').innerHTML='<option value="">按模型看</option>'+Object.entries(models).map(([k,v])=>`<option value="${k}">${v}</option>`).join('');
  $('model').onchange=e=>{filter=e.target.value||'all';render();window.scrollTo(0,0);};
}
const src=r=>'../../'+r.output.split('/').map(encodeURIComponent).join('/');
const details=r=>`<a target="_blank" rel="noopener" href="${base}&inspect=${encodeURIComponent(r.output)}">来源与重新生成 ↗</a>`;
function save(){
  try{localStorage.setItem(key,JSON.stringify({chosen:[...chosen],notes}));}
  catch{$('message').textContent='无法本地保存，请导出清单';$('message').hidden=false;}
}
function mark(code){
  return `<div class="picks"><button data-pick="${code}" aria-label="保留 ${code}">保留</button></div>`;
}
function paint(){
  $('shortlist').querySelector('strong').textContent=chosen.size;
  document.querySelectorAll('[data-pick]').forEach(b=>{
    const yes=chosen.has(b.dataset.pick); b.setAttribute('aria-pressed',yes);b.classList.toggle('on',yes);
    b.closest('article')?.classList.toggle('mark',yes);
    b.textContent=yes?'已保留':'保留';
  });
}
function tile(r){
  return `<article>
    <button class="photo" data-open="${r.code}" aria-label="放大 ${r.code} ${r.title}">
      <img alt="${r.title}" src="${src(r)}" loading="lazy"><span class="code">${r.code}</span><span class="bigger">放大 ↗</span></button>
    <div class="desc">
      <div class="cardname"><h3>${r.title}</h3><span>${models[r.engine]}</span></div>
      <p>${r.note}</p><p class="cost">提示方向　${r.medium}　·　${r.size.join(' × ')}　·　$${r.cost_usd}</p>
      <div class="cardfoot">${mark(r.code)}<button class="note-toggle" data-note="${r.code}">批注</button>${details(r)}</div>
      <textarea placeholder="记录造型、光影或动作修改意见" aria-label="${r.code} 批注" data-text="${r.code}" hidden></textarea>
    </div></article>`;
}
function render(){
  if($('model'))$('model').value=Object.hasOwn(models,filter)?filter:'';
  $('tabs').innerHTML=Object.entries(tabs).map(([k,v])=>`<button data-tab="${k}" aria-pressed="${filter===k}">${v}</button>`).join('');
  $('shortlist').setAttribute('aria-pressed',filter==='picked');
  shown=cards.filter(r=>filter==='all'||filter===r.code[0]||filter===r.engine||filter==='picked'&&(chosen.has(r.code)||notes[r.code]));
  const group=filter==='all'||filter.length===1;
  $('wall').innerHTML=!shown.length?'<p class="empty">还没有保留或批注的候选。</p>':group?
    [...new Set(shown.map(r=>r.code[0]))].map(letter=>{
      const rs=shown.filter(r=>r.code[0]===letter);
      return `<section class="group"><div class="heading"><div class="line"><span class="letter">${letter}</span><h2>${rs[0].group}</h2></div><a href="${base}&group=art${round}-${letter}">定位到画布 ↗</a></div><div class="grid">${rs.map(tile).join('')}</div></section>`;
    }).join(''):`<div class="grid compare">${shown.map(tile).join('')}</div>`;
  document.querySelectorAll('[data-text]').forEach(t=>{t.value=notes[t.dataset.text]||'';t.hidden=!t.value;});
  paint();
}
function zoom(code){
  current=shown.findIndex(r=>r.code===code);if(current<0)return;
  const r=shown[current];
  viewer.innerHTML=`<div class="modalnav"><strong>${code}　${r.title}</strong><div class="tools">
   ${details(r)}<a target="_blank" rel="noopener" href="${src(r)}">原图 ↗</a><button data-step="-1">← 上张</button><button data-step="1">下张 →</button><button data-close>关闭 ×</button></div></div>
   <img src="${src(r)}" alt="${r.title}"><section><div class="modaltext">${r.note}　·　${models[r.engine]}　/　${r.upstream}　·　$${r.cost_usd}</div>${mark(code)}</section>`;
  paint();if(!viewer.open)viewer.showModal();
}
function step(dir){zoom(shown[(current+dir+shown.length)%shown.length].code);}
document.onclick=e=>{
  const b=e.target.closest('button');if(!b)return;
  const d=b.dataset;
  if(d.tab||b===$('shortlist')){filter=d.tab||'picked';render();window.scrollTo(0,0);}
  if(d.pick){if(chosen.has(d.pick))chosen.delete(d.pick);else chosen.add(d.pick);save();if(filter==='picked'&&!viewer.open)render();else paint();}
  if(d.note){const t=b.closest('article').querySelector('textarea');t.hidden=!t.hidden;if(!t.hidden)t.focus();}
  if(d.open)zoom(d.open);
  if('close' in d)viewer.close();
  if(d.step)step(+d.step);
};
document.oninput=e=>{if(e.target.dataset.text){notes[e.target.dataset.text]=e.target.value;save();}};
document.onkeydown=e=>{if(viewer.open&&['ArrowLeft','ArrowRight'].includes(e.key))step(e.key==='ArrowLeft'?-1:1);};
viewer.onclose=()=>{if(filter==='picked')render();};
$('export').onclick=()=>{
  const text=cards.filter(r=>chosen.has(r.code)||notes[r.code]).map(r=>[chosen.has(r.code)?'保留':'批注',r.code,r.title,r.medium,models[r.engine],notes[r.code]||''].join('　')).join('\n');
  if(!text){$('message').textContent='先保留图片或填写批注';$('message').hidden=false;setTimeout(()=>$('message').hidden=true,1800);return;}
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+text],{type:'text/plain;charset=utf-8'}));
  a.download='庞克哈萨德_美术扩抽_'+round+'.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
render();
const start=location.hash.slice(1);
if(cards.some(c=>c.code===start))zoom(start);
else if(Object.hasOwn(tabs,start)||Object.hasOwn(models,start)){filter=start;render();}
if($('totals')){
  const total=cards.reduce((v,r)=>v+Math.round(Number(r.cost_usd)*1e6),0)/1e6;
  $('totals').textContent=cards.length+' 张静态图　·　已出图合计 $'+total.toFixed(6);
}
