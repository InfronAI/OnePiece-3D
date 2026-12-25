/* Project titles can change without changing the stable project id or media URLs. */
function openNewProjectModal() { projectDialog(true); }

function projectDialog(create) {
  if(!create && !PROJECT)return;
  const dialog=document.getElementById('project-manager');
  const slug=ACTIVE_SLUG, previous=create?'':PROJECT.charter.title;
  dialog.innerHTML=`
    <form>
      <header><h2 id="project-manager-title">${create?'新建项目':'管理项目'}</h2>
        <button type="button" class="icon-btn" data-close aria-label="关闭">✕</button></header>
      <section>
        <label>项目标题<input name="title" maxlength="160" required placeholder="给作品起个名字" value="${esc(previous)}" autofocus></label>
        ${create?'<label>故事梗概（选填）<input name="premise" placeholder="也可以直接从画布开始"></label>':''}
      </section>
      <div class="project-error" role="alert"></div>
      <footer>
        ${create?'':'<button type="button" class="btn project-danger" data-delete>删除项目</button>'}
        <button type="button" class="btn btn-subtle" data-close>取消</button>
        <button type="submit" class="btn btn-primary">${create?'创建并进入画布':'保存标题'}</button>
      </footer>
    </form>`;
  const form=dialog.querySelector('form'), title=form.elements.namedItem('title');
  const error=form.querySelector('[role=alert]');
  let busy=false;
  dialog.oncancel=e=>{if(busy)e.preventDefault();};
  dialog.onclick=e=>{if(!busy && (e.target===dialog || e.target.closest('[data-close]')))dialog.close();};
  async function commit(fn) {
    if(busy)return;
    busy=true;
    error.textContent='';
    const controls=form.querySelectorAll('button,input');
    controls.forEach(c=>c.disabled=true);
    try {await fn();dialog.close();}
    catch(e){error.textContent=e.message;}
    finally {busy=false;controls.forEach(c=>c.disabled=false);}
  }
  form.onsubmit=e=>{
    e.preventDefault();
    const name=title.value.trim();
    if(!name){error.textContent='请填写项目标题';title.focus();return;}
    commit(async()=>{
      if(create) {
        const res=await api('/api/v5/projects','POST',{title:name,premise:form.elements.namedItem('premise').value.trim()});
        ++loadSequence;
        PROJECTS=res.projects; PROJECT=res.project; ACTIVE_SLUG=PROJECT.slug; SELECTED_STEP=null;
        renderAll(true);
        toast('已创建项目');
      } else {
        if(slug!==ACTIVE_SLUG)throw Error('项目已切换，请重新打开管理');
        const res=await api(`/api/v5/projects/${slug}/rename`,'POST',{title:name,previous});
        PROJECTS=res.projects; DELETED_PROJECTS=res.deleted_projects;
        PROJECT.charter.title=res.title;
        renderTopbar();
        toast('项目标题已更新');
      }
    });
  };
  const del=form.querySelector('[data-delete]');
  if(del)del.onclick=()=>{
    if(Shots.scriptDirty()||[...stageEdits.keys()].some(k=>k.startsWith(slug+'/'))) {
      error.textContent='当前项目有未保存的阶段编辑，请先保存再删除。';
      return;
    }
    form.querySelector('h2').textContent='将项目移入回收站？';
    form.querySelector('section').innerHTML=`<p>「${esc(previous)}」的画布、剧本和素材将一起保留。可在回收站的「项目」中恢复。</p>`;
    form.querySelector('footer').innerHTML=`<button type="button" class="btn btn-subtle" data-close>取消</button>
      <button type="submit" class="btn project-danger confirm">移入回收站</button>`;
    error.textContent='';
    form.querySelector('footer [data-close]').focus();
    form.onsubmit=e=>{
      e.preventDefault();
      commit(async()=>{
        if(slug!==ACTIVE_SLUG)throw Error('项目已切换，请重新打开管理');
        await Pipeline.settle();
        const res=await api(`/api/v5/projects/${slug}/delete`,'POST',{title:previous,revision:Pipeline.get().revision});
        ++loadSequence;
        PROJECTS=res.projects; DELETED_PROJECTS=res.deleted_projects;
        Pipeline.forget(slug); Shots.clear(slug);
        PROJECT=null; ACTIVE_SLUG=SELECTED_STEP=null;
        renderAll(true);
        openDrawer('projects');
        if(PROJECTS.length)await loadProject(PROJECTS[0].slug);
        toast('项目已移入回收站');
      });
    };
  };
  dialog.showModal();
  title.select();
}

function canvasGraph() {
  return PROJECT ? (Pipeline.get(ACTIVE_SLUG)||PROJECT.canvas.graph) : null;
}
function syncTrash() {
  const counts={trash:canvasGraph()?.recycle?.nodes.length||0,files:PROJECT?.trash.length||0,projects:DELETED_PROJECTS.length};
  for(const [key,value] of Object.entries(counts))document.getElementById('tab-'+key+'-count').textContent=value||'';
  const badge=document.getElementById('drawer-badge'), count=counts.trash+counts.files+counts.projects;
  badge.textContent=count;
  badge.classList.toggle('hidden',!count);
}
function openDrawer(tab) {
  const drawer=document.getElementById('ops-drawer');
  const opening=drawer.classList.contains('hidden');
  DRAWER_TAB=tab||(!PROJECT?'projects':canvasGraph()?.recycle?.nodes.length?'trash':PROJECT.trash.length?'files':DELETED_PROJECTS.length?'projects':'trash');
  document.getElementById('drawer-backdrop').classList.remove('hidden');
  drawer.classList.remove('hidden');
  if(opening) {
    document.getElementById('studio-shell').inert=true;
    document.querySelector('.topbar').inert=true;
    document.getElementById('btn-close-drawer').focus();
  }
  renderDrawer();
  if(opening || DRAWER_TAB==='projects') {
    const previous=DELETED_PROJECTS;
    api('/api/v5/deleted-projects').then(res=>{
      if(previous!==DELETED_PROJECTS)return;
      if(JSON.stringify(DELETED_PROJECTS)===JSON.stringify(res.deleted_projects))return;
      DELETED_PROJECTS=res.deleted_projects;
      syncTrash();
      if(!drawer.classList.contains('hidden') && DRAWER_TAB==='projects')renderDrawer();
    }).catch(e=>toast(e.message,true));
  }
}
function closeDrawer() {
  document.getElementById('drawer-backdrop').classList.add('hidden');
  document.getElementById('ops-drawer').classList.add('hidden');
  document.getElementById('studio-shell').inert=false;
  document.querySelector('.topbar').inert=false;
  document.getElementById('btn-toggle-drawer').focus();
}
document.getElementById('ops-drawer').addEventListener('keydown',e=>{
  if(e.key==='Escape'){e.stopPropagation();closeDrawer();}
});
function trashTime(when) {
  const date=new Date(when);
  return isNaN(date)?'':date.toLocaleString('zh-CN',{year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'});
}
function renderDrawer() {
  const projects=DRAWER_TAB==='projects';
  syncTrash();
  const drawer=document.getElementById('ops-drawer');
  drawer.querySelectorAll('.dtab').forEach(b=>{
    b.classList.toggle('active',b.dataset.tab===DRAWER_TAB);
    b.disabled=!PROJECT && b.dataset.tab!=='projects';
  });
  document.getElementById('drawer-proj-title').textContent=projects||!PROJECT?'回收站 · 所有项目':
    (DRAWER_TAB==='ledger'?'操作记录':'回收站')+' · '+PROJECT.charter.title;
  const body=document.getElementById('drawer-body');
  body.scrollTop=0;
  if(!PROJECT && !projects){body.textContent='请先选择项目';return;}
  if(DRAWER_TAB==='trash')return renderCanvasBin(body);
  if(DRAWER_TAB==='ledger') {
    const labels={project_rename:'修改项目标题',project_restore:'恢复项目',art_direction_edit:'修改创作总述',art_confirm:'确认美术参考',item_discard:'移除素材',trash_restore:'恢复素材'};
    body.innerHTML=PROJECT.ledger.map(ev=>`<div class="list-card"><div class="row-between"><b>${esc(labels[ev.event]||ev.event)}</b>
      <span class="mono-dim">${esc(trashTime(ev.ts))}</span></div><small>${esc(ev.target)}</small></div>`).join('')||'暂无记录';
    return;
  }
  const list=projects?DELETED_PROJECTS:PROJECT.trash;
  body.innerHTML=`<p class="bin-hint">${projects?'恢复项目会一起还原画布、剧本和所有素材。':'从素材预览中丢弃的文件可恢复到原目录。画布上移除的节点在「画布」中。'}</p>`+
    (list.map((item,i)=>`<div class="bin-item">
      <div class="bin-info"><b>${esc(projects||item.kind==='trial_batch'?item.title:item.rel_proj)}</b>
        <small>${esc(trashTime(projects?item.deleted_at:item.discarded_at))} ${esc(projects?item.slug:item.reason)}</small></div>
      <button class="btn btn-subtle" data-restore="${i}">${projects?'恢复项目':item.kind==='trial_batch'?'恢复样片':'恢复文件'}</button></div>`).join('')||
    `<div class="bin-empty">暂无已删除的${projects?'项目':'文件'}</div>`);
  body.querySelectorAll('[data-restore]').forEach(b=>b.onclick=async()=>{
    const item=list[b.dataset.restore], slug=ACTIVE_SLUG;
    b.disabled=true;
    try {
      if(projects){
        const res=await api(`/api/v5/deleted-projects/${encodeURIComponent(item.id)}/restore`,'POST',{});
        DELETED_PROJECTS=res.deleted_projects; PROJECTS=res.projects;
        closeDrawer();await loadProject(res.slug);toast('已恢复并打开项目');
      } else {
        const res=await api(`/api/v5/projects/${slug}/trash/${encodeURIComponent(item.trash_id)}/restore`,'POST',{});
        if(ACTIVE_SLUG!==slug)return;
        PROJECT=res.project; PROJECTS=res.projects; renderAll(); toast('已恢复至原目录');
      }
    }catch(e){toast(e.message,true);b.disabled=false;}
  });
}

function renderCanvasBin(body) {
  const graph=canvasGraph(), bin=graph.recycle||{nodes:[],edges:[]};
  const known=new Set([...graph.nodes,...bin.nodes].map(n=>n.id));
  const past=PROJECT.canvas.history;
  const history=(past?.nodes||[]).filter(n=>!known.has(n.id));
  const entries=[...bin.nodes,...history];
  const media=new Map(Library.media().map(m=>[m.rel_proj,m]));
  const kinds={text:'文本',script:'剧本',image:'图片',video:'视频',audio:'音频',palette:'历史记录',trial:'试拍'};
  function row(n,i) {
    const file=media.get(n.rel), title=n.title||kinds[n.kind];
    const source=file && n.kind==='image'?esc(References.url(file)):'';
    return `<div class="bin-item" data-row="${i}">
        <input type="checkbox" aria-label="选择${esc(title)}">
        ${source?`<a class="bin-thumb" href="${source}" target="_blank" rel="noopener" title="查看原图"><img loading="lazy" src="${source}" alt="${esc(title)}"></a>`:
          `<span class="bin-thumb">${esc(kinds[n.kind])}</span>`}
        <div class="bin-info"><b title="${esc(title)}">${esc(title)}</b>
          <small>${esc(n.rel&&!file?'需恢复原文件':n.removedAt?trashTime(n.removedAt):n.groupName||kinds[n.kind])}</small></div>
        <button class="btn btn-subtle" aria-label="恢复${esc(title)}">恢复</button></div>`;
  }
  body.innerHTML=`<p class="bin-hint">移除节点会保留原素材。恢复时会回到原位置，并接回两端都在画布上的连线。</p>
    ${entries.length?`<div class="bin-tools">
      <input type="search" placeholder="搜索名称或分组" aria-label="搜索名称或分组">
      <label><input type="checkbox">全选</label>
      <button class="btn btn-primary" disabled>恢复所选</button></div>`:''}
    ${bin.nodes.map(row).join('')||'<div class="bin-empty">暂无新删除的节点</div>'}
    ${history.length?`<details class="bin-history" ${bin.nodes.length?'':'open'}>
      <summary>历史画布 · ${history.length} 个节点</summary>
      <p class="bin-hint">这些节点曾出现在旧快照中，当前画布上已找不到。旧版未记录移除时间和原因。</p>
      ${history.map((n,i)=>row(n,i+bin.nodes.length)).join('')}</details>`:''}
    <div class="bin-empty" data-none hidden>没有匹配的节点</div>`;
  if(!entries.length)return;
  const search=body.querySelector('input[type=search]'), all=body.querySelector('.bin-tools input[type=checkbox]');
  const details=body.querySelector('details'), batch=body.querySelector('.bin-tools button');
  const rows=[...body.querySelectorAll('[data-row]')];
  const visible=()=>rows.filter(r=>!r.hidden && (!r.closest('details')||details.open));
  const checked=()=>visible().filter(r=>r.querySelector('input').checked);
  const update=()=>{
    const count=checked().length,total=visible().length;
    all.checked=!!total && count===total; all.indeterminate=count>0&&count<total;
    all.disabled=!total;
    batch.disabled=!count; batch.textContent=count?'恢复 '+count+' 项':'恢复所选';
  };
  function restore(chosen){
    const items=chosen.map(r=>entries[r.dataset.row]);
    const links=[...bin.edges,...(past?.edges||[])];
    Pipeline.restoreNodes(items,links).catch(e=>toast(e.message,true));
  }
  rows.forEach(r=>{
    r.querySelector('input').onchange=update;
    r.querySelector('button').onclick=()=>restore([r]);
  });
  batch.onclick=()=>restore(checked());
  all.onchange=()=>{visible().forEach(r=>r.querySelector('input').checked=all.checked);update();};
  if(details)details.ontoggle=update;
  search.oninput=()=>{
    const keyword=search.value.trim().toLowerCase();
    rows.forEach((r,i)=>{
      const n=entries[i];
      r.hidden=![n.title,n.groupName,n.rel,kinds[n.kind]].join(' ').toLowerCase().includes(keyword);
    });
    if(details){
      details.hidden=rows.slice(bin.nodes.length).every(r=>r.hidden);
      details.open=!!keyword||!bin.nodes.length;
    }
    const empty=body.querySelector('.bin-empty:not([data-none])');
    if(empty)empty.hidden=!!keyword;
    body.querySelector('[data-none]').hidden=rows.some(r=>!r.hidden);
    update();
  };
  update();
}
