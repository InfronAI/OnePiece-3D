/* The scene ID links the published script, each candidate and its trial. No image is
   inserted into the manuscript. A frame can be used without changing the canvas. */
const Storyboards=(()=>{
  const sessions=new Map(), step='key_storyboard';
  const published=()=>PROJECT?.storyboard||{scenes:[],frames:{}};
  const source=rel=>PROJECT.provenance?.sources?.[rel]||{};
  // A storyboard made while a manuscript is in review can be read alongside it.
  // Keep edits to the production bindings and trials on the published version.
  let cached;
  function editions(){
    const prod=published(), draft=PROJECT?.screenplay;
    if(draft?.status!=='draft'||!draft.document?.scenes)return null;
    if(cached?.project===PROJECT&&cached.frames===prod.frames&&cached.count===Object.keys(prod.frames).length&&cached.revision===draft.revision)return cached.value;
    const preview={}, released={};
    let offset=0;
    const tc=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0');
    const manuscript=draft.document.scenes.map(s=>{
      const timecode=tc(offset)+'–'+tc(offset+s.seconds);
      offset+=s.seconds;
      return {...s,timecode};
    });
    const byId=new Map(manuscript.map(s=>[s.id,s]));
    for(const [rel,frame] of Object.entries(prod.frames)){
      const row=source(rel),s=byId.get(frame.scene);
      if(row.source_draft&&row.script_revision>(prod.revision||0)&&row.script_revision<=draft.revision&&!frame.manual&&s){
        preview[rel]={...frame,draft:true,stale:row.scene_range!==s.timecode||!s.body.includes(frame.excerpt)};
      }else released[rel]=frame;
    }
    const value=Object.keys(preview).length?{
      draft:{revision:draft.revision,scenes:manuscript,frames:preview,draft:true},
      production:{...prod,frames:released}
    }:null;
    cached={project:PROJECT,frames:prod.frames,count:Object.keys(prod.frames).length,revision:draft.revision,value};
    return value;
  }
  function data(){
    const versions=editions();
    return versions?versions[current().edition||'draft']:published();
  }
  const link=rel=>(rel&&source(rel).source_draft&&editions()?.draft.frames[rel])||published().frames[rel];
  function editionFor(rel){
    return rel&&published().frames[rel]&&!link(rel)?.draft?'production':'draft';
  }
  const count=()=>Object.keys(data().frames).length;
  const editor=()=>document.querySelector('[data-area="key_storyboard"] .sb-stage');
  const version=n=>n?'V'+String(n).padStart(2,'0'):'制作版';
  const still=rel=>References.media(rel);
  const url=rel=>esc(References.url(still(rel)));
  const name=rel=>Pipeline.get()?.assets[rel]?.title||source(rel).title||still(rel)?.stem||'分镜候选';
  function current(){
    if(!sessions.has(ACTIVE_SLUG))sessions.set(ACTIVE_SLUG,{id:'',rel:'',filter:'all'});
    return sessions.get(ACTIVE_SLUG);
  }
  function address(u){
    const {id,rel}=current();
    if(id)u.searchParams.set('scene',id);
    if(rel&&source(rel).code)u.searchParams.set('frame',source(rel).code);
  }
  function restore(u){
    const id=u.searchParams.get('scene'),code=u.searchParams.get('frame');
    const rel=code&&Object.keys(published().frames).find(r=>source(r).code===code&&(!id||link(r).scene===id));
    Object.assign(current(),{id:id||link(rel)?.scene||'',rel:rel||'',filter:'all',edition:editionFor(rel)});
  }
  function scenes(){
    const rows=data().scenes.map(s=>({...s,frames:[]}));
    const byId=new Map(rows.map(r=>[r.id,r]));
    for(const [rel,f] of Object.entries(data().frames)){
      if(!still(rel)||References.isStyle(rel))continue;
      if(!byId.has(f.scene)){
        const extra={id:f.scene,title:f.title||'原场次已移除',body:'',orphan:true,frames:[]};
        byId.set(f.scene,extra);rows.push(extra);
      }
      byId.get(f.scene).frames.push(rel);
    }
    for(const s of rows)s.frames.sort((a,b)=>{
      const x=source(a),y=source(b);
      return (y.sequence||'').localeCompare(x.sequence||'')||
        (x.sequence?x.board_order-y.board_order:0);
    });
    return rows;
  }
  function sequenceLink(scene,rel){
    const rec=source(rel);
    const row=rec.sequence?rec:scene.frames.map(source).find(x=>x.sequence);
    const wall=Sources.collection(row?.collection);
    if(!wall)return '';
    const total=Object.keys(data().frames).filter(r=>source(r).sequence===row.sequence).length;
    return `<a class="btn btn-subtle" target="_blank" rel="noopener" href="${esc(wall.link)}#${encodeURIComponent(scene.id)}">全片分镜 · ${total} 张 ↗</a>`;
  }
  function thumbnail(r,rel,i){
    const rec=source(r);
    const tag=rec.sequence?String(rec.board_order).padStart(3,'0'):rec.code||'候选 '+(i+1);
    const title=[name(r),rec.suggested_time].filter(Boolean).join(' · ');
    return `<button data-variant="${i}" aria-pressed="${rel===r}" title="${esc(title)}"><img alt="${esc(title)}" src="${url(r)}"><small>${esc(tag)}</small></button>`;
  }
  // Step through one pass in script order. Alternative versions are still in the strip.
  function run(rows,rel){
    const series=source(rel).sequence;
    return rows.flatMap(s=>s.frames).filter(r=>(source(r).sequence||'')===(series||''));
  }
  function framePager(rel,rows){
    if(!source(rel).sequence)return '';
    const list=run(rows,rel),i=list.indexOf(rel);
    if(i<0||list.length<2)return '';
    return `<div class="sb-frame-pager"><button data-delta="-1" ${i===0?'disabled':''}>← 上一格</button>
      <small>${i+1} / ${list.length}</small><button data-delta="1" ${i===list.length-1?'disabled':''}>下一格 →</button></div>`;
  }
  const jumpText=id=>'/script.html?project='+encodeURIComponent(ACTIVE_SLUG)+'#'+encodeURIComponent(id);
  const scriptLink=(id,label)=>`<a target="_blank" rel="noopener" href="${esc(jumpText(id))}">${esc(label)} ↗</a>`;
  const action=(k,label,primary=false)=>`<button type="button" class="btn ${primary?'btn-primary':'btn-subtle'}" data-sb="${k}">${label}</button>`;
  function outline(rows,selected){
    const live=rows.filter(s=>!s.orphan), covered=live.filter(s=>s.frames.length).length;
    const options=[['all','全部',rows.length],['filled','有图',rows.filter(s=>s.frames.length).length],['empty','未配图',live.length-covered]];
    const versions=editions();
    const tabs=versions?`<div class="sb-filters sb-editions">${[['draft','草稿'],['production','制作版']].map(([key,title])=>`<button data-edition="${key}" aria-pressed="${data()===versions[key]}">${title} ${version(versions[key].revision)}</button>`).join('')}</div>`:'';
    return `<aside class="sb-list"><div class="sb-list-head"><strong>${data().draft?'草稿':'剧本'} ${version(data().revision)}</strong><small>已配 ${covered} / ${live.length} 场</small></div>${tabs}
      <div class="sb-filters">${options.map(([k,t,n])=>`<button data-filter="${k}" aria-pressed="${selected.filter===k}" ${!n?'disabled':''}>${t} ${n}</button>`).join('')}</div>
      <nav aria-label="分镜场次">${rows.map(s=>{
        const r=s.frames[0],i=live.indexOf(s);
        return `<button data-sb-scene="${esc(s.id)}" aria-current="${s.id===selected.id}" ${visible(s,selected)?'':'hidden'}>
         ${r?`<img loading="lazy" alt="" src="${url(r)}">`:'<span class="sb-missing">未配图</span>'}
         <span><small>${label(s,i)}　${esc(s.timecode?.split('–')[0])}</small>
         <strong>${esc(s.title)}</strong></span>${s.frames.length>1?`<em>${s.frames.length}</em>`:''}</button>`;
      }).join('')}</nav></aside>`;
  }
  function label(s,i){
    return s.id.length<10?esc(s.id):i<0?'原场次':`第 ${i+1} 场`;
  }
  function visible(s,state){
    return state.filter==='all'||(state.filter==='filled')===!!s.frames.length;
  }
  function detail(s,rel,rows){
    const record=source(rel), f=link(rel), original=f&&!f.manual;
    const excerpt=f?.excerpt||s.body;
    const linked=rel&&Pipeline.get().nodes.some(n=>n.kind==='image'&&n.rel===rel);
    const refs=(original?record.inputs||[]:References.current().references.map(r=>r.rel_proj)).filter(r=>still(r));
    const hasTake=PROJECT.screen_tests.takes.some(t=>t.shot_id===s.id&&t.status==='ready');
    const take=data().draft?'':(hasTake?action('view','查看本场样片',true):'')+(rel&&!f.stale?action('trial','带入段落试拍 →'):'');
    const image=rel?`<button class="sb-image" data-sb="zoom" aria-label="放大 ${esc(name(rel))}"><img src="${url(rel)}" alt="${esc(name(rel))}"><span>⛶　放大</span></button>
      <div class="sb-caption"><strong>${esc(name(rel))}</strong>
      <small>${original?esc([record.suggested_time,record.shot_scale].filter(Boolean).join(' · ')):''}</small>
      ${framePager(rel,rows)}${pillHtml(still(rel).state.status||'pending_review')}</div>
      ${original&&record.description&&!record.sequence?`<p>${esc(record.description)}</p>`:''}
      ${s.frames.length>1?`<div class="sb-variants">${s.frames.map((r,i)=>thumbnail(r,rel,i)).join('')}</div>`:''}
      <div class="sb-tools">${action('locate',linked?'定位画布':'放到画布')}${action('source','来源与提示词')}${take}</div>`:
      `<div class="sb-empty"><strong>本场还没有分镜</strong><p>选一个能讲清剧情的瞬间，或让这一场留白。</p></div>`;
    return `<div class="sb-pair"><div class="sb-picture">${image}</div>
      <aside class="sb-text">
        <div class="sb-caption"><strong>${rel?'对应剧情':'本场剧情'}</strong>${s.orphan?'':scriptLink(s.id,'剧本原文')}</div>
        ${s.heading?`<small>${esc(s.heading)}</small>`:''}
        ${f?.stale?`<p class="sb-warning">${s.orphan?'原场次已移除':'当前剧本的内容或时码已有变化'}。下方保留原关联版本，请重新核对。</p>`:''}
        ${original&&record.lead_in?`<div class="sb-context">${scriptLink(record.lead_in.scene,'上一场铺垫 · '+record.lead_in.scene)}<p>${esc(record.lead_in.excerpt)}</p></div>`:''}
        <blockquote>${esc(excerpt||'剧本中尚未填写动作或台词。')}</blockquote>
        ${s.body&&s.body!==excerpt?`<details><summary>展开本场全文</summary><p>${esc(s.body)}</p></details>`:''}
        ${refs.length?`<div class="sb-refs"><small>${original?'生成时的输入图':'已确认的美术参考'} · ${refs.length} 张</small>
          <div>${refs.map(r=>`<button title="${esc(name(r))}" data-art-input="${esc(r)}"><img src="${url(r)}" alt="${esc(name(r))}"></button>`).join('')}</div></div>`:''}
        ${rel?`<div class="sb-binding"><span>${f.manual?'手动关联':'出图依据'} · ${version(f.revision)}</span>${f.draft?'<small>草稿预览 · 尚未发布</small>':'<button data-sb="unbind">解除关联</button>'}</div>`:''}
      </aside></div>`;
  }
  function html(){
    const rows=scenes(), sel=current();
    if(!rows.length)return `<section class="sb-stage"><div class="sb-empty"><strong>从剧本里选一个关键瞬间</strong>
      <p>确认剧本后，制作版场次会出现在这里。</p>${action('script','打开剧本创作 →',true)}</div></section>`;
    if(!rows.some(s=>visible(s,sel)))sel.filter='all';
    const list=rows.filter(s=>visible(s,sel)), s=list.find(s=>s.id===sel.id)||list[0], i=list.indexOf(s);
    sel.id=s.id;
    if(!s.frames.includes(sel.rel))sel.rel=s.frames[0]||'';
    return `<section class="sb-stage">${outline(rows,sel)}
      <div class="sb-work">
        <div class="sb-head"><div><small>${label(s,rows.indexOf(s))}　${esc(s.timecode)}　${esc(s.tempo)}</small>
          <h2>${esc(s.title)}</h2></div>
          <div class="sb-pager">${i?action('prev','← 上一场'):'<span></span>'}<small>${i+1} / ${list.length}</small>${i<list.length-1?action('next','下一场 →'):'<span></span>'}</div>
          <div class="sb-tools">${sequenceLink(s,sel.rel)}${s.orphan||data().draft?'':action('pick','关联已有图')+action('create','＋ 制作分镜',true)}</div>
        </div>
        ${detail(s,sel.rel,list)}
      </div></section>`;
  }
  function reveal(){
    const tab=editor()?.querySelector('nav [aria-current=true]');
    if(tab)tab.scrollIntoView({block:'nearest',inline:'nearest'});
    const strip=editor()?.querySelector('.sb-variants'),active=strip?.querySelector('[aria-pressed=true]');
    if(active)strip.scrollLeft=active.getBoundingClientRect().left-strip.getBoundingClientRect().left+strip.scrollLeft-(strip.clientWidth-active.clientWidth)/2;
  }
  function refresh(){
    const root=editor();if(!root)return;
    const main=root.closest('.zone-editor'), nav=root.querySelector('nav');
    const top=nav?.scrollTop,left=nav?.scrollLeft;
    main.querySelector('[data-stab=work] .stab-badge').textContent=count();
    root.outerHTML=html();bind(main);
    const next=editor().querySelector('nav');
    if(next){next.scrollTop=top||0;next.scrollLeft=left||0;}
    if(SELECTED_STEP===step){reveal();syncAddress();}
  }
  function open(id,rel=''){
    Object.assign(current(),{id,rel,filter:'all',edition:editionFor(rel)});
    openStep(step);refresh();
  }
  async function assign(rel,scene){
    const slug=ACTIVE_SLUG, state=allStages().find(s=>s.id===step).state;
    if(scene&&link(rel)&&link(rel).scene!==scene&&!confirm('这张图已关联到「'+link(rel).title+'」，要改为当前场次吗？'))return;
    try{
      const payload={storyboard_binding:{rel,scene,key:data().key,revision:state.binding_revision||0},preserve_cursor:true};
      const res=await api('/api/v5/projects/'+slug+'/steps/'+step,'POST',payload);
      if(slug!==ACTIVE_SLUG)return;
      PROJECT=res.project;PROJECTS=res.projects;
      Object.assign(current(),{filter:'all',rel:scene?rel:''});
      renderAll();reveal();
      toast(scene?'已关联到本场':'已解除关联，原图仍在资产库');
    }catch(err){toast(err.message,true);}
  }
  function bind(main){
    const root=main.querySelector('.sb-stage');
    root.onclick=e=>{
      const b=e.target.closest('button');if(!b)return;
      const d=b.dataset, sel=current(), rel=sel.rel;
      if(d.sb==='script')return openManuscript();
      const visibleRows=scenes().filter(r=>visible(r,sel)), i=visibleRows.findIndex(r=>r.id===sel.id), s=visibleRows[i];
      if(d.edition){Object.assign(sel,{edition:d.edition,rel:'',filter:'all'});renderStepperRail();}
      else if(d.filter)sel.filter=d.filter;
      else if(d.sbScene)sel.id=d.sbScene;
      else if(d.delta){
        const list=run(visibleRows,rel),next=list[list.indexOf(rel)+Number(d.delta)];
        if(!next)return;
        sel.id=link(next).scene;sel.rel=next;
      }
      else if(d.variant!=null)sel.rel=s.frames[Number(d.variant)];
      else if(d.artInput)return Sources.asset(d.artInput);
      else if(d.sb==='next'||d.sb==='prev')sel.id=visibleRows[i+(d.sb==='next'?1:-1)].id;
      else if(d.sb==='source')return Sources.asset(rel);
      else if(d.sb==='zoom'){
        MODAL_LIST=run(visibleRows,rel).map(still);
        MODAL_INDEX=MODAL_LIST.findIndex(m=>m.rel_proj===rel);renderLightbox();
        document.getElementById('item-modal').classList.remove('hidden');return;
      }else if(d.sb==='create')return Sources.compose(s);
      else if(d.sb==='pick')return Library.open('image',null,entry=>{
        if(link(entry.id)?.scene===s.id&&!link(entry.id).stale)return open(s.id,entry.id);
        assign(entry.id,s.id);
      },[],true,{full:true,keepStage:true});
      else if(d.sb==='unbind'){
        if(confirm('解除这张图与本场的关联？原图、画布节点和生成记录都会保留。'))assign(rel,'');
        return;
      }else if(d.sb==='view')return Shots.openTrial(s.id);
      else if(d.sb==='trial')return Sequences.fromCanvas(s.id,[{rel}]);
      else if(d.sb==='locate'){
        if(!Pipeline.get().nodes.some(n=>n.kind==='image'&&n.rel===rel))Pipeline.add([Library.node(Library.find(rel))]);
        return Pipeline.locateReference(rel);
      }
      else return;
      refresh();
    };
  }
  return {address,restore,open,html,bind,reveal,refresh,link,count,current};
})();
