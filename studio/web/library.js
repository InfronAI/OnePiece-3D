/* The catalog references project files. Metadata never renames or moves a production file. */
const Library=(()=>{
  const el=id=>document.getElementById(id);
  const panel=el('asset-library'), dialog=el('asset-dialog'), file=el('board-files');
  const categories=['人物','画面','色彩','背景','动作','场景','声音','其他'];
  const labels={image:'图片',audio:'音频',video:'视频'};
  const keyOf=m=>m.rel_proj;
  let framePicker=false,filter='全部',search='',focusKind='',placeAt,uploadTarget={},checked=new Set(),shortlist=new Set(),onChoose;
  function media() {
    const takes=PROJECT.screen_tests.takes.filter(t=>t.status==='ready').map(t=>({
      step_id:'character_bible',rel_proj:t.rel_proj,rel_root:PROJECT.rel_dir+'/'+t.rel_proj,kind:'video',
      stem:t.title+' · V'+t.version,state:{status:t.selected?'approved':'pending_review'},mtime:t.id,take:t.id}));
    return [...allStages().flatMap(s=>s.media),...PROJECT.canvas.media,...takes];
  }
  function category(m) {
    if (m.kind==='audio') return '声音';
    if (/人物造型/.test(m.stem))return '人物';
    if (/场景氛围/.test(m.stem))return '场景';
    if (/色彩氛围/.test(m.stem))return '色彩';
    if (/打斗节奏|能力特效/.test(m.stem))return '动作';
    if (/lut|lookdev|palette/i.test(m.stem))return '色彩';
    if (/env|warships|background|landscape|interior/i.test(m.stem))return '背景';
    if (m.step_id==='character_bible'&&m.kind==='image')return '人物';
    if (/island|canyon|council|scene|wide|establish/i.test(m.stem))return '场景';
    if (m.step_id==='motion_and_sandbox'||/fist|impact|saber|knockback|action|combat/i.test(m.stem))return '动作';
    return '画面';
  }
  function list() {
    const meta=Pipeline.get().assets;
    const entries=media().filter(m=>!['discarded','rejected'].includes(m.state.status)).map(m=>{
      const id=keyOf(m);
      const origin=PROJECT.provenance?.sources?.[id];
      return {id,m,kind:m.kind,title:origin?.title||prettyAssetName(m),category:categories.includes(origin?.asset_category)?origin.asset_category:category(m),note:m.state.note||origin?.description||'',...meta[id]};
    });
    const refs=References.current().references.map(r=>r.rel_proj);
    const rank=e=>e.favorite?-2:refs.includes(e.id)?-1:e.m?.step_id==='canvas'?0:
      e.id.includes('forensic_')?8:e.kind==='image'?1:e.kind==='video'?2:3;
    return entries.sort((a,b)=>rank(a)-rank(b));
  }
  const find=id=>list().find(m=>m.id===id);
  function preview(entry,large=false) {
    const m=entry.m;
    const url=esc(References.url(m));
    if (m.kind==='image') return `<img src="${url}" loading="${large?'eager':'lazy'}" draggable="false" alt="${esc(entry.title)}">`;
    if (m.kind==='audio') return large?`<audio controls src="${url}"></audio>`:'<span class="audio-icon">♫</span>';
    return `<video playsinline ${large?'controls':'muted'} preload="metadata" src="${url}#t=0.1"></video>`;
  }
  function node(entry) {
    const frame=Storyboards.link(entry.id);
    return {kind:entry.kind, title:entry.title, text:entry.note||'', rel:entry.m?.rel_proj||'',
            take:entry.m?.take||'', asset:entry.id,scene:frame?.scene||'',tags:frame?['key_storyboard']:[]};
  }
  function choose(entries) {
    if (!entries.length) return;
    const next=onChoose;
    close();
    if (next) next(entries[0]);
    else Pipeline.add(entries.map(node),placeAt);
  }
  // A collection groups files by their origin. Category and favorites are independent filters.
  let currentGroup='all',onlyStars=false,shown=[],previewIndex=-1;
  const viewer=el('asset-viewer');
  const part=sel=>panel.querySelector(sel);
  function groups(bank){
    const sets=new Map();
    function add(group,id){
      if(!sets.has(group.id))sets.set(group.id,{...group,files:new Set()});
      if(id)sets.get(group.id).files.add(id);
    }
    const available=new Set(bank.map(x=>x.id));
    if(PROJECT.provenance?.official_gallery&&!framePicker&&(!focusKind||focusKind==='image')){
      add(Sources.collection('art_explorations/official/index.html'));
    }
    for(const e of bank){
      if(e.m?.take)add({id:'trials',name:'试拍样片',order:1},e.id);
      const source=PROJECT.provenance?.sources?.[e.id];
      const info=Sources.collection(source?.collection,source?.collection_title);
      if(info)add(info,e.id);
      if(shortlist.has(e.id))add({id:'shortlist',name:'本次初选',order:-1},e.id);
      if(References.isStyle(e.id))add({id:'style',name:'已确认美术',order:0},e.id);
    }
    // Show user-made canvas groups too, without duplicating the same set of files.
    const manual=new Map();
    for(const n of Pipeline.get().nodes){
      const id=n.rel||n.asset;
      if(!n.group||!available.has(id))continue;
      if(!manual.has(n.group))manual.set(n.group,{id:'canvas-'+n.group,name:n.groupName||'画布分组',files:new Set(),order:4});
      manual.get(n.group).files.add(id);
    }
    for(const g of manual.values()){
      const duplicate=[...sets.values()].some(t=>g.files.size===t.files.size&&[...g.files].every(id=>t.files.has(id)));
      if(!duplicate)sets.set(g.id,g);
    }
    const items=[...sets.values()].sort((a,b)=>a.order-b.order||b.id.localeCompare(a.id,undefined,{numeric:true}));
    const versions=new Set(items.map(item=>item.version).filter(Boolean));
    if(versions.size>1)for(const item of items)if(item.version)item.name+=' · V'+item.version;
    return [{id:'all',name:'全部素材',files:available},...items];
  }
  function renderGroups(items,active){
    const tabs=part('.lib-tabs');
    const html=items.map(g=>`<button data-collection="${esc(g.id)}" aria-pressed="${active.id===g.id}" title="${esc(g.name)}"><span>${esc(g.name)}</span><small>${g.files.size}</small></button>`).join('');
    if(tabs.innerHTML!==html)tabs.innerHTML=html;
    tabs.hidden=items.length===1;
    const link=part('.lib-collection-link');
    link.hidden=!active.link;
    if(active.link){
      link.href=active.link;
      link.textContent=active.version?'分镜看图页 ↗':active.id==='official'?'官方原图初选 ↗':'原选图页 ↗';
    }else{link.removeAttribute('href');link.textContent='';}
  }
  function tile(entry) {
    const id=esc(entry.id),title=esc(entry.title),marked=checked.has(entry.id);
    return `<article class="asset ${marked?'marked':''}" data-asset="${id}" draggable="true">
      <button class="asset-thumbnail" data-check title="${title}" aria-label="选择 ${title}" ${onChoose?'':'aria-pressed="'+marked+'"'}>
        ${preview(entry)}<span>${esc(entry.category)} · ${labels[entry.kind]}</span>
      </button>
      <button data-preview title="放大浏览" aria-label="放大 ${title}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4H4v5m11-5h5v5m0 6v5h-5M4 15v5h5"/></svg></button>
      <button class="favorite" data-star aria-label="${entry.favorite?'取消收藏':'收藏'} ${title}" aria-pressed="${!!entry.favorite}">${entry.favorite?'★':'☆'}</button>
      <div><button data-edit title="${title} · 编辑名称、分类与说明">${title}</button>
      <button data-info title="查看来源与生成记录" aria-label="${title} 详情">详情</button>
      <button data-add title="${onChoose?'选用':'放到画布'}" aria-label="${onChoose?'选用':'放到画布'} ${title}">${onChoose?'选用':'＋'}</button></div>
    </article>`;
  }
  function refresh() {
    const entries=list();
    el('open-library').querySelector('span').textContent=entries.length;
    if(panel.hidden)return;
    const bank=entries.filter(x=>(!focusKind||x.kind===focusKind)&&(!framePicker||!References.isStyle(x.id)));
    const items=groups(bank),active=items.find(g=>g.id===currentGroup)||items[0];
    currentGroup=active.id;
    checked=new Set([...checked].filter(id=>items[0].files.has(id)));
    renderGroups(items,active);
    const needle=search.trim().toLowerCase();
    shown=bank.filter(x=>active.files.has(x.id)&&(filter==='全部'||x.category===filter)&&(!onlyStars||x.favorite)
      && [x.title,x.note,x.id,x.category].join(' ').toLowerCase().includes(needle));
    if(active.link){
      const source=x=>PROJECT.provenance?.sources?.[x.id];
      const order=x=>source(x)?.board_order??Infinity;
      const code=x=>source(x)?.code||x.id;
      shown.sort((a,b)=>order(a)-order(b)||code(a).localeCompare(code(b),undefined,{numeric:true}));
    }
    part('select').value=filter;
    part('[data-stars]').setAttribute('aria-pressed',onlyStars);
    const grid=part('.lib-grid');
    grid.innerHTML=shown.map(tile).join('')||'<p class="lib-empty">当前分组没有匹配的资产。<button data-clear>清除筛选</button></p>';
    part('.lib-count').textContent=shown.length+' 项';
    markCount();
  }
  function markCount() {
    const place=part('[data-batch]');
    place.textContent=checked.size?'放到画布 · '+checked.size:'放到画布';
    place.disabled=!checked.size;
    part('[data-reset]').hidden=!!onChoose||!checked.size;
  }
  function resetFilters(){
    search='';onlyStars=false;filter='全部';part('input').value='';
  }
  function resize(full){
    const grid=part('.lib-grid'),top=grid.scrollTop;
    if(panel.open)panel.close();
    const toggle=part('[data-expand]');
    toggle.setAttribute('aria-pressed',full);
    toggle.textContent=full?'还原窗口':'全屏';
    part('.lib-hint').textContent=onChoose?'点击选用'+(labels[focusKind]||'素材'):
      full?'点击多选 · 左上角放大':'点击多选或拖到画布';
    full?panel.showModal():panel.show();
    grid.scrollTop=top;
  }
  function open(kind='',point=null,callback=null,picks=[],framesOnly=false,options={}) {
    if(panel.open)close();
    framePicker=framesOnly;
    if(!options.keepStage)Pipeline.close();
    Pipeline.hideMenu();
    if (matchMedia('(max-width:960px)').matches) el('studio-shell').classList.remove('rail-collapsed');
    focusKind=kind;placeAt=point;onChoose=callback;checked.clear();
    shortlist=new Set(list().filter(x=>x.kind==='image'&&picks.includes(x.id)).map(x=>x.id));
    currentGroup=shortlist.size?'shortlist':options.collection||'all';
    if(shortlist.size)checked=new Set(shortlist);
    panel.hidden=false;el('open-library').setAttribute('aria-expanded','true');
    panel.innerHTML=`<header><strong>项目资产库</strong><small class="lib-count" role="status"></small>
        <button data-upload>↑ 导入素材</button>
        <button data-expand></button><button data-close aria-label="关闭资产库" title="关闭资产库 (Esc)">×</button></header>
      <nav class="lib-tabs" aria-label="素材分组"></nav>
      <div class="lib-filters">
        <input type="search" placeholder="搜索名称、分类或备注" aria-label="搜索资产">
        <select aria-label="素材分类"><option value="全部">全部分类</option>${categories.map(c=>'<option>'+c+'</option>').join('')}</select>
        <button data-stars aria-pressed="false">☆ 收藏</button>
        <a class="lib-collection-link" target="_blank" rel="noopener" hidden></a>
      </div>
      <div class="lib-grid"></div>
      <footer><span class="lib-hint"></span><button data-reset hidden>清空选择</button>
        <button class="btn btn-primary" data-batch ${callback?'hidden':''}></button></footer>`;
    part('input').oninput=e=>{search=e.target.value;refilter();};
    part('select').onchange=e=>{filter=e.target.value;refilter();};
    resetFilters();refresh();resize(!!options.full);
  }
  function refilter(){
    part('.lib-grid').scrollTop=0;
    refresh();
  }
  function close() {
    if(viewer.open)viewer.close();
    if(panel.open)panel.close();
    panel.hidden=true;panel.replaceChildren();onChoose=null;shown=[];
    el('open-library').setAttribute('aria-expanded','false');
  }
  panel.oncancel=e=>{e.preventDefault();close();};
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'&&panel.open&&!panel.matches(':modal')&&!document.querySelector('dialog:modal,#ops-drawer:not(.hidden),.modal-backdrop:not(.hidden)')){
      e.preventDefault();close();
    }
  });
  function togglePick(entry){
    if(onChoose)return choose([entry]);
    if(checked.has(entry.id))checked.delete(entry.id);else checked.add(entry.id);
    const card=part('[data-asset="'+CSS.escape(entry.id)+'"]');
    if(card){
      card.classList.toggle('marked',checked.has(entry.id));
      card.querySelector('[data-check]').setAttribute('aria-pressed',checked.has(entry.id));
    }
    markCount();
  }
  function inspect(index){
    if(!shown.length)return;
    previewIndex=(index+shown.length)%shown.length;
    const entry=shown[previewIndex];
    viewer.innerHTML=`<header><strong>${esc(entry.title)}</strong><span>${previewIndex+1} / ${shown.length}</span>
       <button data-dismiss aria-label="关闭大图">×</button></header>
       <div class="lib-big">${preview(entry,true)}</div>
       <footer><button data-prev ${shown.length===1?'disabled':''}>← 上一项</button>
        <button data-use class="btn btn-primary">${onChoose?'选用':checked.has(entry.id)?'取消选择':'选择'}</button>
        <button data-next ${shown.length===1?'disabled':''}>下一项 →</button></footer>`;
    if(!viewer.open)viewer.showModal();
  }
  viewer.onclick=e=>{
    const btn=e.target.closest('button');if(!btn)return;
    if(btn.hasAttribute('data-dismiss'))viewer.close();
    if(btn.hasAttribute('data-prev'))inspect(previewIndex-1);
    if(btn.hasAttribute('data-next'))inspect(previewIndex+1);
    if(btn.hasAttribute('data-use')){
      const entry=shown[previewIndex];
      togglePick(entry);
      if(viewer.open)btn.textContent=checked.has(entry.id)?'取消选择':'选择';
    }
  };
  viewer.onkeydown=e=>{
    if(e.target.closest('video,audio')||!['ArrowRight','ArrowLeft'].includes(e.key))return;
    e.preventDefault();inspect(previewIndex+(e.key==='ArrowRight'?1:-1));
  };
  viewer.onclose=()=>{if(!viewer.open)viewer.replaceChildren();};
  function edit(entry) {
    if (!entry) return;
    const id=entry.id;
    dialog.innerHTML=`<div class="modal-head"><h3>资产详情</h3><button class="icon-btn" aria-label="关闭">×</button></div>
      <form class="asset-form">
      <div class="asset-preview">${preview(entry,true)}</div><small>${esc(entry.id)}</small>
      <label>名称<input name="title" maxlength="250" value="${esc(entry.title)}" required></label>
      <label>分类<select name="category">${categories.map(c=>`<option ${c===entry.category?'selected':''}>${c}</option>`).join('')}</select></label>
      <label>使用说明<textarea rows="3" name="note" maxlength="2000" placeholder="人物特征、背景层次、动作起止或配色要求">${esc(entry.note)}</textarea></label>
      <div class="row-between"><small>${Pipeline.get().nodes.filter(n=>n.asset===id||n.rel===id).length} 处画布引用</small><button class="btn btn-primary">保存资产</button></div>
      </form>`;
    dialog.querySelector('.modal-head button').onclick=()=>dialog.close();
    dialog.querySelector('form').onsubmit=e=>{
      e.preventDefault();
      const vals=Object.fromEntries(new FormData(e.target));
      if (!vals.title.trim())return toast('请填写名称',true);
      Pipeline.change(g=>{
        g.assets[id]={...g.assets[id],...vals,favorite:!!entry.favorite};
        g.nodes.filter(n=>n.asset===id||n.rel===id).forEach(n=>{
          if(n.title===entry.title)n.title=vals.title;
          if(n.text===entry.note)n.text=vals.note;
        });
      });
      dialog.close();
      if(!panel.hidden){
        if(filter!=='全部')filter=vals.category;
        refresh();
      }
    };
    dialog.showModal();
  }
  dialog.onclose=()=>dialog.replaceChildren();
  panel.ondragstart=e=>{
    const item=e.target.closest('[data-asset]');
    if(item)e.dataTransfer.setData('application/x-asset',item.dataset.asset);
  };
  panel.onclick=e=>{
    const b=e.target.closest('button');
    if (!b)return;
    if(b.hasAttribute('data-close'))return close();
    if(b.hasAttribute('data-expand'))return resize(!panel.matches(':modal'));
    if(b.dataset.collection){
      currentGroup=b.dataset.collection;
      refilter();
      part('.lib-tabs [aria-pressed=true]')?.focus({preventScroll:true});
      return;
    }
    if(b.hasAttribute('data-stars')){onlyStars=!onlyStars;return refilter();}
    if(b.hasAttribute('data-clear')){resetFilters();return refilter();}
    if(b.hasAttribute('data-reset')){checked.clear();return refresh();}
    if(b.hasAttribute('data-upload'))return browse(null,true);
    if(b.hasAttribute('data-batch'))return choose([...checked].map(find).filter(Boolean));
    const item=b.closest('[data-asset]'); if(!item)return;
    const id=item.dataset.asset,entry=find(id);
    if(b.hasAttribute('data-preview'))return inspect(shown.findIndex(x=>x.id===id));
    if(b.hasAttribute('data-info'))return Sources.asset(id);
    if(b.hasAttribute('data-star')) {
      const {title,note,category,favorite}=entry;
      Pipeline.change(g=>g.assets[id]={...g.assets[id],title,note,category,favorite:!favorite});
    } else if (b.hasAttribute('data-edit')) edit(entry);
    else if (b.hasAttribute('data-add') || onChoose) choose([entry]);
    else togglePick(entry);
  };
  function browse(point=null,libraryOnly=false) {uploadTarget={point,libraryOnly};file.value='';file.click();}
  file.onchange=()=>upload([...file.files],uploadTarget.point,uploadTarget.libraryOnly);
  async function upload(files,point,libraryOnly=false) {
    const slug=ACTIVE_SLUG, results=[],chosenCategory=libraryOnly && categories.includes(filter)?filter:null;
    for(const f of files) {
      try {
        if (f.size>128*1024*1024)throw Error('素材不能超过 128 MB');
        const resp=await fetch('/api/v5/projects/'+slug+'/canvas/media?name='+encodeURIComponent(f.name),
          {method:'POST',body:f,headers:{'Content-Type':'application/octet-stream'}});
        const data=await resp.json();
        if(!resp.ok)throw Error(data.error);
        if(slug!==ACTIVE_SLUG)return;
        if (!media().some(m=>m.rel_proj===data.media.rel_proj)) PROJECT.canvas.media.push(data.media);
        results.push(find(data.media.rel_proj));
      }catch(err){toast(f.name+' · '+err.message,true);}
    }
    if (!results.length)return;
    if (chosenCategory) Pipeline.change(g=>results.forEach(x=>{
      if(!g.assets[x.id])g.assets[x.id]={title:x.title,category:chosenCategory,note:''};
    }));
    if(!libraryOnly) Pipeline.add(results.map(node),point);
    else {
      if(onChoose && results[0].kind===focusKind)choose([results[0]]);
      else {
        if(!panel.hidden){resetFilters();currentGroup='all';filter=chosenCategory||'全部';refilter();}
        toast('已导入 '+results.length+' 项');
      }
    }
    refresh();Shots.drawTrials();
  }
  el('open-library').onclick=()=>panel.hidden?open():close();
  return {media,list,find,open,close,refresh,node,browse,upload,edit,preview};
})();
