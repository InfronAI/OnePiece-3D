const $=sel=>document.querySelector(sel),view=$('#view');
const esc=text=>String(text??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const media=r=>encodeURIComponent(r.output.split('/').pop());
const url='/?project=punk_hazard_zero';
const name=r=>String(r.board_order).padStart(3,'0');
const matches=(s,q)=>cards.filter(r=>r.scene===s.id&&[s.id,s.title,r.code,r.title,r.action_insert?'动作加密':'',r.shot_scale,...r.refs,r.script_excerpt,r.suggested_time].join(' ').toLowerCase().includes(q));
const actionScenes=new Set(cards.filter(r=>r.action_insert).map(r=>r.scene));
let shown=cards,selected,combat=new URL(location.href).searchParams.get('focus')==='combat';
function render(){
 $('#combat').setAttribute('aria-pressed',String(combat));
 const term=$('#find').value.toLowerCase().trim(),groups=scenes.filter(s=>!combat||actionScenes.has(s.id)).map(s=>[s,matches(s,term)]).filter(g=>g[1].length);
 shown=groups.flatMap(g=>g[1]);
 $('#summary').textContent=groups.length+' 场　/　'+shown.length+' 格　·　'+(combat?'交锋段落　·　再点一次看全片':'可按台词、景别、参考编号搜索');
 $('nav').innerHTML=groups.map(([s,list])=>`<a href="#${s.id}"><small>${s.id}</small>${esc(s.title)}<span class="tc">${list.length}</span></a>`).join('');
 $('#grid').innerHTML=groups.map(([s,list])=>`<section id="${s.id}"><h2><span><b>${s.id}</b>${esc(s.title)} <small>${s.timecode}　${esc(s.tempo)}</small></span><a href="/script.html?project=punk_hazard_zero#${s.id}" target="_blank" rel="noopener">剧本原文 ↗</a></h2>
 <div class="grid">${list.map(r=>`<article><button data-code="${r.code}" aria-label="${name(r)} ${esc(r.title)}"><figure><img loading="lazy" decoding="async" src="${media(r)}" alt=""><span class="num">${name(r)}${r.action_insert?"　动作+":""}</span></figure><div class="meta"><span>${r.suggested_time}</span><span>${esc(r.shot_scale)}</span></div><h3>${esc(r.title)}</h3><p class="excerpt">${esc(r.script_excerpt)}</p></button></article>`).join('')}</div></section>`).join('')||'<p>暂无结果，换一个关键词试试。</p>';
 highlight();
}
function highlight(){
 const sections=[...document.querySelectorAll('section')],s=sections.filter(n=>n.getBoundingClientRect().top<=120).at(-1)||sections[0];
 if(!s)return;document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a.hash==='#'+s.id));
}
function show(card){
 if(!card)return;
 selected=card;
 const s=scenes.find(s=>s.id===card.scene),i=shown.indexOf(card);
 view.innerHTML=`<header><strong>${name(card)}　${esc(card.title)}</strong><div class="tools"><button data-step="-1" ${i===0?'disabled':''}>← 前一格</button><button data-step="1" ${i===shown.length-1?'disabled':''}>后一格 →</button><button data-close>关闭 ×</button></div></header>
 <div class="pair"><img src="${media(card)}" alt="${esc(card.title)}"><aside>
 <div class="kicker">${s.id}　${esc(s.title)}　/　${esc(card.shot_scale)}</div>
 <small>${card.suggested_time}　·　${card.size.join(' × ')}</small>
 <blockquote>${esc(card.script_excerpt)}</blockquote>
 <small>${esc(s.heading)}</small>
 <details><summary>展开本场原文</summary><p>${esc(s.body)}</p></details>
 <div class="thumbtitle">初绘 V0${card.drawn_from_revision}　/　生成时参考 · ${card.refs.length} 张</div>
 <div class="inputs">${card.inputs.map((rel,k)=>`<a href="../../${rel.split('/').map(encodeURIComponent).join('/')}" target="_blank" rel="noopener" title="${esc(card.refs[k])}"><img src="../../${rel.split('/').map(encodeURIComponent).join('/')}" alt=""><b>${esc(card.refs[k])}</b></a>`).join('')}</div>
 <div class="tools"><a target="_blank" rel="noopener" href="${url}&step=key_storyboard&scene=${s.id}&frame=${card.code}">打开本格 ↗</a>
 <a target="_blank" rel="noopener" href="${url}&inspect=${encodeURIComponent(card.output)}">输入与提示词 ↗</a><a target="_blank" rel="noopener" href="${media(card)}">原图 ↗</a></div>
 </aside></div>`;
 if(!view.open)view.showModal();
 history.replaceState(null,'','#'+card.code);view.scrollTop=0;
}
$('#reads').onclick=()=>{
 const expanded=$('#grid').classList.toggle('reading');
 $('#reads').setAttribute('aria-pressed',expanded);$('#reads').textContent=expanded?'收起原文':'展开原文';
};
$('#combat').onclick=()=>{
 combat=!combat;
 const u=new URL(location.href);
 if(combat)u.searchParams.set('focus','combat');else u.searchParams.delete('focus');
 u.hash='';history.replaceState(null,'',u);
 render();
};
$('#find').oninput=render;
$('#grid').onclick=e=>{const code=e.target.closest('[data-code]')?.dataset.code;if(code)show(shown.find(x=>x.code===code));};
view.onclick=e=>{const d=e.target.closest('button')?.dataset;if(!d)return;if(d.step)show(shown[shown.indexOf(selected)+Number(d.step)]);if('close'in d)view.close();};
view.onkeydown=e=>{if(['ArrowRight','ArrowLeft'].includes(e.key)){e.preventDefault();show(shown[shown.indexOf(selected)+(e.key==='ArrowRight'?1:-1)]);}};
view.onclose=()=>{history.replaceState(null,'','#'+selected.scene);document.querySelector('[data-code="'+selected.code+'"]')?.scrollIntoView({block:'nearest'});};
addEventListener('scroll',highlight,{passive:true});
render();const hash=location.hash.slice(1);
if(hash){
 const card=shown.find(x=>x.code===hash);
 if(card)show(card);
 else if(/^D\d+$/.test(hash))document.getElementById(hash)?.scrollIntoView();
}
