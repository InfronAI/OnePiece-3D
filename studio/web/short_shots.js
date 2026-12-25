/* A short shot is an edit on the master timeline. Model variants share this edit. */
const ShortShots=(()=>{
  const stage='short_shots', sessions=new Map();
  const endpoint=slug=>'/api/v5/projects/'+encodeURIComponent(slug)+'/short-shots';
  const current=()=>allStages().find(x=>x.id===stage);
  const progress=()=>PROJECT.short_shots?.count ? PROJECT.short_shots.approved+'/'+PROJECT.short_shots.count : '待拆解';
  const names={pending:'待审',revise:'待改',approved:'已通过'};
  const url=rel=>'/media/'+[...PROJECT.rel_dir.split('/'),...rel.split('/')].map(encodeURIComponent).join('/');
  const host=()=>document.querySelector('[data-area="short_shots"] .ss-stage');
  function state(){
    const key=ACTIVE_SLUG+'/'+PROJECT.short_shots.key;
    if(!sessions.has(key)) sessions.set(key,{id:'',profile:'',scene:'',status:'',query:'',drafts:new Map()});
    return sessions.get(key);
  }
  function restore(u){
    Object.assign(state(),{id:u.searchParams.get('clip'),profile:u.searchParams.get('profile')});
  }
  function address(u){
    const s=state();
    if(s.id)u.searchParams.set('clip',s.id);
    if(s.profile)u.searchParams.set('profile',s.profile);
  }
  function open(scene,rel){
    Object.assign(state(),{target:{scene,rel},scene:'',status:'',query:'',profile:''});
    openStep(stage);
  }
  function previewLink(){
    const {preview:p,opening:o,comparison:ab}=PROJECT.short_shots||{};
    const board=o?`<a class="ss-open-cut" href="${esc(url(o.path))}" target="_blank" rel="noopener">前 ${esc(String(o.count))} 镜 · 人物分镜 V02 ↗</a>`:'';
    const comparison=ab?`<a class="ss-open-cut" href="${esc(url(ab.path))}" target="_blank" rel="noopener">▶ ${esc(ab.label)} ↗</a>`:'';
    return comparison+board+(p?`<a class="ss-open-cut" href="${url(p.path)}" target="_blank" rel="noopener">▶ 前 ${p.count} 镜连看 · ${p.seconds} 秒 ↗</a>`:'');
  }
  function trialLink(){
    if(!PROJECT.short_shots?.count)return '';
    return `<div class="ss-trial">${previewLink()}<a href="/?project=${encodeURIComponent(ACTIVE_SLUG)}&amp;step=short_shots">短镜拆解　${progress()} 通过 ↗</a>
      ${PROJECT.short_shots.released ? `<a download="已审短镜.json" href="${endpoint(ACTIVE_SLUG)}/approved">下载已审清单 ↓</a>` : '<small>审阅中 · 未提交生成</small>'}</div>`;
  }
  function html(){
    if(PROJECT.short_shots.issue&&!PROJECT.short_shots.count)return '<div class="card">'+esc(PROJECT.short_shots.issue)+'</div>';
    return PROJECT.short_shots?.count ? '<section class="ss-stage" aria-label="短镜拆解"><p>正在读取拆解表…</p></section>' :
      '<div class="card"><h3>暂无短镜</h3>确定剧本与关键分镜后，将分镜拆成每条 1–3 秒的连续动作。<p>此项目还没有短镜计划。</p></div>';
  }
  function gate(main){
    const v=PROJECT.short_shots;
    const button=main.querySelector('[data-control=f-next]');
    if(!button)return;
    button.title='补拍清单不影响整段试拍';
    const badge=main.querySelector('[data-stab=work] .stab-badge');
    if(badge)badge.textContent=progress();
  }
  function bind(main){
    gate(main);
    if(main.querySelector('.ss-stage') && !main.closest('.zone').hidden)reveal();
  }
  const active=(s)=>s.byId.get(s.id);
  const frame=(s,n)=>s.plan.frames[n-1];
  const record=(s,c)=>s.reviews[c.id]||{model:c.default,status:'pending',note:'',edits:{},revision:0};
  const draft=(s,c)=>s.drafts.get(c.id)||record(s,c);
  const model=(s,c)=>Object.hasOwn(s.plan.models,s.profile)?s.profile:draft(s,c).model;
  const prompt=(s,c,k)=>draft(s,c).edits[k]??c.profiles[k].payload.prompt;
  const options=(list,value)=>list.map(([key,title])=>`<option value="${esc(key)}" ${key===value?'selected':''}>${esc(title)}</option>`).join('');
  const btn=(cmd,label,extra='')=>`<button type="button" data-ss="${cmd}" ${extra}>${esc(label)}</button>`;
  const still=(x,cls='')=>`<button class="ss-still ${cls}" type="button" data-enlarge="${esc(x.rel)}" title="放大 · ${esc(x.caption)}"><img src="${url(x.rel)}" alt="${esc(x.caption)}" loading="lazy"></button>`;
  function findStart(s){
    if(s.target){
      const {scene,rel}=s.target;
      const old=s.plan.legacy.find(x=>x.rel===rel);
      const board=s.plan.frames.find(x=>x.rel===rel||(old&&x.scene===old.scene&&x.text.includes(old.text)));
      s.id=(s.plan.clips.find(c=>board&&c.boards.includes(board.number))||s.plan.clips.find(c=>c.scene===scene))?.id;
      s.target=null;
    }
    if(!active(s))s.id=(s.plan.clips.find(c=>record(s,c).status!=='approved')||s.plan.clips[0]).id;
    s.profile=model(s,active(s));
  }
  async function reveal(){
    const root=host();
    if(!root||!root.isConnected)return;
    const s=state(), slug=ACTIVE_SLUG;
    try{
      if(!s.plan){
        s.loading??=api(endpoint(slug)).finally(()=>s.loading=null);
        const data=await s.loading;
        if(root!==host()||slug!==ACTIVE_SLUG)return;
        if(data.key!==PROJECT.short_shots.key||!data.plan)throw Error('拆解表已变化，请刷新项目');
        Object.assign(s,data,{byId:new Map(data.plan.clips.map(c=>[c.id,c]))});
        PROJECT.short_shots=data.summary;
      }
      if(s.mounted===root&&!s.target)return;
      s.mounted=root;
      findStart(s);
      const d=s.plan;
      root.innerHTML=`<aside class="ss-index">
        <div class="ss-index-top"><div class="ss-between"><b>审阅进度</b><strong></strong></div><progress aria-label="已通过" max="${d.clips.length}"></progress>
        ${previewLink()}
        <label><select aria-label="选择场次" data-filter="scene">${options([['','全部场次 · '+Object.keys(d.scenes).length],...Object.entries(d.scenes).map(([id,x])=>[id,id+'　'+x.title])],s.scene)}</select></label>
        <div class="ss-between"><select aria-label="审阅状态" data-filter="status">${options([['','全部状态'],...Object.entries(names),['link','有衔接'],['dirty','未保存']],s.status)}</select>
        <input aria-label="搜索短镜" placeholder="搜动作、台词…" type="search" data-filter="query" value="${esc(s.query)}"></div>
        <div class="ss-between"><small class="ss-found"></small>${btn('resume','下一条待审 ↗')}</div></div>
        <nav aria-label="短镜清单"></nav>
        <footer>${esc(d.version)} · ${d.seconds} 秒 · ${d.fps} fps<br>${d.frames.length} 张主分镜　${d.legacy.length} 张旧版对照<br>另 ${d.stale_count} 张旧图与当前剧本不符</footer>
        </aside><article class="ss-story"></article><section class="ss-config" aria-label="试拍配置"></section>
        <dialog class="ss-zoom">${btn('close','关闭 ×')}<img alt=""></dialog>`;
      root.onclick=e=>handle(root,s,e);
      root.oninput=e=>{
        const field=e.target.dataset.filter;
        if(field){
          s[field]=e.target.value;
          list(root,s,false);
          const c=active(s);
          if(s.matches.length&&!s.matches.includes(c))go(root,s,s.matches[0].id);
          else draw(root,s);
          scrollToActive(root);
        }
        else if(e.target.matches('textarea'))edit(root,s,e.target);
      };
      root.onkeydown=e=>{
        if(e.key==='Escape'&&root.querySelector('dialog[open]'))e.stopPropagation();
        if(e.target.closest('textarea,input,select,dialog')||e.altKey||e.metaKey||e.ctrlKey)return;
        if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
          e.preventDefault();go(root,s,neighbor(s,e.key==='ArrowRight'?1:-1)?.id);
        }
      };
      list(root,s,true);draw(root,s);
    }catch(e){root.textContent=e.message;}
  }
  function list(root,s,locate){
    const nav=root.querySelector('nav'), q=s.query.trim().toLowerCase();
    const matches=s.plan.clips.filter(c=>(!s.scene||c.scene===s.scene)
      &&(!s.status||(s.status==='link'?c.join!=='cut'||c.end_board:s.status==='dirty'?s.drafts.has(c.id):s.status===record(s,c).status))
      &&(!q||[c.id,c.title,c.action,c.entry,c.exit,c.sound,c.camera,...(c.performers||[]).map(x=>[x.name,x.code,x.gesture].join(' ')),...c.boards.map(n=>frame(s,n).code+' '+frame(s,n).text),...c.audio.map(l=>l.ja)].join(' ').toLowerCase().includes(q)));
    s.matches=matches;
    root.querySelector('.ss-found').textContent=matches.length+' 条 · '+PROJECT.short_shots.revise+' 待改';
    root.querySelector('.ss-index strong').textContent=progress();
    root.querySelector('progress').value=PROJECT.short_shots.approved;
    nav.innerHTML=matches.map(c=>{
      const item=record(s,c);
      return `<button data-clip="${c.id}" aria-current="${c.id===s.id}" data-status="${item.status}">
        <img loading="lazy" decoding="async" alt="" src="${url((c.composition||frame(s,c.key)).rel)}">
        <span><small>${c.id} · ${c.seconds}s</small><b>${esc(c.title)}</b></span>
        <i title="${names[item.status]}">${s.drafts.has(c.id)?'✎':item.status==='approved'?'✓':item.status==='revise'?'改':'○'}</i></button>`;
    }).join('')||'<p>当前筛选下没有短镜。</p>';
    if(locate)scrollToActive(root);
  }
  function scrollToActive(root){
    const nav=root.querySelector('nav'),row=nav.querySelector('[aria-current=true]');
    if(!row)return;
    const a=nav.getBoundingClientRect(),b=row.getBoundingClientRect();
    if(b.top<a.top||b.bottom>a.bottom)nav.scrollTop+=b.top-a.top-(a.height-b.height)/2;
  }
  function neighbor(s,offset){
    const i=s.matches.findIndex(x=>x.id===s.id);
    return i<0?s.matches[0]:s.matches[i+offset];
  }
  function go(root,s,id,k=''){
    if(!s.byId.has(id)||s.saving)return;
    s.id=id;s.profile=k||draft(s,active(s)).model;
    for(const node of root.querySelectorAll('nav [aria-current=true]'))node.setAttribute('aria-current','false');
    root.querySelector('nav [data-clip="'+id+'"]')?.setAttribute('aria-current','true');
    scrollToActive(root);draw(root,s);
  }
  function resetFilters(root,s){
    for(const e of root.querySelectorAll('[data-filter]'))s[e.dataset.filter]=e.value='';
    list(root,s,false);
  }
  function nextPending(root,s){
    const rest=[...s.plan.clips.slice(active(s).index),...s.plan.clips.slice(0,active(s).index)];
    const match=rest.find(x=>record(s,x).status==='pending')||rest.find(x=>record(s,x).status==='revise');
    if(!match)return toast('已逐条通过，可以确认交接');
    if(!s.matches.includes(match))resetFilters(root,s);
    go(root,s,match.id);
  }
  function story(s,c){
    const d=s.plan,f=c.composition||frame(s,c.key),refs=c.boards.map(n=>frame(s,n));
    const legacy=d.legacy.filter(x=>x.scene===c.scene&&refs.some(y=>y.text.includes(x.text)));
    const next=s.byId.get(c.next),prev=s.byId.get(c.prev);
    const lead=frame(s,c.lead||c.key);
    const edge=(x,start)=>{
      const type=start?c.join:x?.join;
      const tag=!x?(start?'开场':'片尾'):type==='continuation'?'接剪辑末帧':type==='match'?'共用分镜 '+frame(s,start?c.key:c.end_board).code:'切镜';
      return `<button ${x?'data-edge="'+x.id+'"':'disabled'}><small>${start?'← '+(x?.id||''):(x?.id||'')+' →'}　${esc(tag)}</small>${x?esc(start?x.exit:x.entry):''}</button>`;
    };
    return `<header class="ss-between"><div><small>${c.id}　${esc(d.scenes[c.scene].title)}　·　${c.index} / ${d.clips.length}</small>
      <h2>${esc(c.title)}</h2></div><div class="ss-arrows">${btn('back','←',neighbor(s,-1)?'aria-label="上一条"':'disabled')}${btn('next','→',neighbor(s,1)?'aria-label="下一条"':'disabled')}</div></header>
      <div class="ss-picture${c.composition?' ss-revised':''}">${still(f,'ss-hero')}<small>${esc(f.code)}　${esc(f.lens)} · ${esc(f.caption)}</small>${btn('frame',c.composition?'原分镜 ↗':'关键分镜 ↗')}</div>
      <div class="ss-between ss-time"><strong>${c.timecode}　·　${c.seconds} 秒</strong><small>第 ${c.in_frame+1}–${c.out_frame} 帧　${c.out_frame-c.in_frame} 帧</small></div>
      ${c.composition?`<div class="ss-intent"><b>人物分镜 V02</b>${esc(c.director_note)}
        <a target="_blank" rel="noopener" href="${esc(url(d.opening.path))}#${encodeURIComponent(c.id)}">看大图 ↗</a></div>`:''}
      ${c.opening_pose?`<div class="ss-quote ss-poses">${still(c.opening_pose)}<div><b>起幅</b>　${esc(c.opening_pose.caption)}<br><small>${esc(c.camera)}</small></div></div>`:''}
      <div class="ss-beat">${[['入画',c.entry],['动作',c.action],['落点',c.exit]].map(([a,b])=>`<div><small>${a}</small>${esc(b)}</div>`).join('')}</div>
      ${c.performers?.length?`<section class="ss-actors" aria-label="人物与动作参考"><b>人物与动作参考</b>
        ${c.performers.map(x=>`<div class="ss-quote">${still(x)}<div><b>${esc(x.name)}　<small>${esc(x.code)}</small></b><div>${esc(x.gesture)}</div></div></div>`).join('')}</section>`:''}
      <div class="ss-edges">${edge(prev,true)}${edge(next,false)}</div>
      ${c.start_from?`<div class="ss-warn">待 ${c.start_from} 选片后，取成片剪辑出点前的最后一帧。上图仅对照剧情。</div>`:!c.composition&&lead!==f?`<div class="ss-warn">从 ${esc(lead.code)}「${esc(lead.caption)}」起势，推进到上图的动作。</div>`:''}
      <div class="ss-facts">${[['场景',c.head],['机位',c.camera],['光色',c.light],['声音',c.sound]].filter(([a])=>a!=='机位'||!c.opening_pose).map(([a,b])=>`<div><small>${a}</small>${esc(b)}</div>`).join('')}</div>
      ${c.audio.map(l=>`<blockquote><small>${l.id} · ${l.continued?'接上句':'入句'}${l.carries?' · 延续到下镜':''}　${l.start/10}–${l.stop/10}s</small><br>${esc(l.zh)}<br>${esc(l.ja)}</blockquote>`).join('')}
      <details open><summary>剧本原文 · V${String(d.script_revision).padStart(2,'0')}　${refs.length} 张关联分镜</summary>
      ${refs.map(x=>`<div class="ss-quote">${still(x)}<div><small>${esc(x.code)}　${esc(x.caption)}</small><p>${esc(x.text)}</p></div></div>`).join('')}</details>
      ${legacy.length?`<details><summary>同段旧版对照 · ${legacy.length} 张，仅供查阅</summary>${legacy.map(x=>still(x)).join('')}</details>`:''}
      ${c.art.length?`<details><summary>美术参考 · ${c.art.length} 张</summary>${c.art.map(x=>`<div class="ss-quote">${still(x)}<div>${esc(x.caption)}<br><small>${esc(x.role)}</small></div></div>`).join('')}</details>`:''}`;
  }
  function config(s,c){
    const k=model(s,c),m=s.plan.models[k],v=c.profiles[k],r=record(s,c);
    const options=Object.entries(s.plan.models).map(([id,x])=>btn('model',x.label,`data-profile="${id}" aria-pressed="${k===id}"`)).join('');
    const refs=v.inputs.map(x=>`<div class="ss-input">${x.rel?still(x):'<span class="ss-dependency">待提帧</span>'}
      <span><b>${esc(x.tag)}</b>　${esc(x.caption)}<small>${esc(x.role)}</small></span></div>`).join('');
    return `<div class="ss-scroll">
      <div class="ss-between"><b>试拍提示词</b><small>${esc(m.platform)} · 仅预审</small></div>
      <div class="ss-models">${options}</div>
      <div class="ss-spec">${esc(m.mode)}　·　${esc(v.payload.resolution)}　·　请求 ${v.request_seconds} 秒</div>
      <div class="ss-bar"><span style="width:${c.seconds/v.request_seconds*100}%"></span></div>
      <div class="ss-between"><b>取前 ${c.seconds} 秒</b><small>${v.trim_tail?'尾部裁去 '+v.trim_tail+' 秒':'全段取用'}</small></div>
      <details class="ss-inputs" open><summary>计划输入 · ${v.inputs.length} 项</summary>${c.performers?.length && !v.inputs.some(x=>c.performers.some(p=>p.rel===x.rel))?'<small>人物造型已写入提示词。本方案只传分镜图。</small>':''}${refs}</details>
      <div class="ss-between"><b>Prompt</b><span>${btn('reset','恢复原稿')} ${btn('copy','复制')}</span></div>
      <textarea class="ss-prompt" aria-label="${esc(m.label)} 提示词" maxlength="5000" spellcheck="false">${esc(prompt(s,c,k))}</textarea>
      <details><summary>接口与参数 · ${esc(m.model)}</summary>
        <div>${esc(m.description)}</div><small>POST ${esc(m.endpoint)}</small><pre>${esc(JSON.stringify({...v.payload,prompt:undefined},null,2))}</pre>
        ${v.inputs.map(x=>`<p>${esc(x.slot)}　${esc(x.rel||'待提取 '+x.from_clip+' 取用末帧')}</p>`).join('')}
        ${/^https:\/\/(?:api\.infron\.ai|fal\.ai)\//.test(m.docs)?`<a target="_blank" rel="noopener noreferrer" href="${esc(m.docs)}">模型文档 ↗</a>`:''}</details>
      <textarea class="ss-note" rows="2" aria-label="审阅意见" maxlength="2000" placeholder="审阅意见 · 可选">${esc(draft(s,c).note)}</textarea></div>
      <footer><div class="ss-between"><strong data-status="${r.status}">${names[r.status]}${r.revision?' · '+esc(s.plan.models[r.model].label):''}</strong>
        <small class="ss-changes"></small></div>
        <div class="ss-actions">${btn('revise','待改')}${btn('pending',r.status==='approved'?'撤回并保存':'保存草稿')}${btn('approved','通过并下一条 →')}</div></footer>`;
  }
  function changes(root,s){
    const status=root.querySelector('.ss-changes'),msg=PROJECT.short_shots.issue;
    const outside=!s.matches.includes(active(s));
    status.textContent=msg||(outside?'当前筛选无结果':s.saving?'保存中…':s.drafts.has(s.id)?'修改未保存':'保存时采用当前模型');
    root.querySelectorAll('.ss-actions button').forEach(b=>b.disabled=!!msg||outside||!!s.saving||current().state.locked);
    gate(root.closest('.zone-editor'));
  }
  function draw(root,s,configOnly=false){
    const c=active(s),storyPane=root.querySelector('.ss-story');
    if(!configOnly){
      storyPane.innerHTML=story(s,c);
      storyPane.scrollTop=0;
    }
    root.querySelector('.ss-config').innerHTML=config(s,c);
    changes(root,s);syncAddress();
  }
  function edit(root,s,el){
    const c=active(s),k=model(s,c),d=draft(s,c),edits={...d.edits},orig=record(s,c);
    let note=d.note;
    if(el.classList.contains('ss-note'))note=el.value;
    else if(el.value===c.profiles[k].payload.prompt)delete edits[k];
    else edits[k]=el.value;
    if(note===orig.note&&JSON.stringify(edits)===JSON.stringify(orig.edits))s.drafts.delete(c.id);
    else s.drafts.set(c.id,{...d,note,edits,model:k});
    changes(root,s);
    const icon=root.querySelector('nav [aria-current=true] i');
    if(icon)icon.textContent=s.drafts.has(c.id)?'✎':orig.status==='approved'?'✓':orig.status==='revise'?'改':'○';
  }
  async function save(root,s,status){
    if(s.saving||!s.matches.includes(active(s)))return;
    const c=active(s),d=draft(s,c),k=model(s,c),slug=ACTIVE_SLUG;
    if(Object.values(d.edits).some(x=>!x.trim()))return toast('请补全提示词或恢复原稿',true);
    const next=neighbor(s,1);
    s.saving=true;root.inert=true;changes(root,s);
    try{
      const body={id:c.id,key:s.key,revision:d.revision,edits:d.edits,note:d.note,status,model:k};
      const data=await api(endpoint(slug),'POST',body);
      s.reviews[c.id]=data.record;s.drafts.delete(c.id);s.saving=false;
      if(slug!==ACTIVE_SLUG||s!==state())return;
      PROJECT.short_shots=data.summary;
      PROJECT.current_step=stage;
      Object.assign(current().state,{status:'in_progress',last_audit:null,release_key:null});
      renderStepperRail();
      document.querySelectorAll('.ss-trial').forEach(n=>n.outerHTML=trialLink());
      if(root!==host())return;
      root.closest('.zone-editor').querySelector('.header-badges').innerHTML=pillHtml('in_progress');
      list(root,s,false);
      if(status==='approved'&&next&&s.matches.includes(next)&&record(s,next).status!=='approved')go(root,s,next.id);
      else if(status==='approved'&&!data.summary.ready)nextPending(root,s);
      else if(!s.matches.includes(c)&&s.matches.length)go(root,s,s.matches[0].id);
      else draw(root,s,true);
      toast(data.summary.ready?'全部通过，可确认交接':c.id+' 已保存 · '+names[status]);
    }catch(e){toast(e.message,true);}
    finally{s.saving=false;root.inert=false;if(root===host())changes(root,s);}
  }
  function handle(root,s,event){
    const button=event.target.closest('button');
    if(!button||s.saving)return;
    const a=button.dataset,c=active(s),dialog=root.querySelector('dialog');
    if(a.clip)return go(root,s,a.clip);
    if(a.edge){
      if(!s.matches.includes(s.byId.get(a.edge)))resetFilters(root,s);
      return go(root,s,a.edge);
    }
    if(a.enlarge){
      const img=dialog.querySelector('img');
      img.src=url(a.enlarge);img.alt=button.querySelector('img').alt;
      return dialog.showModal();
    }
    if(Object.hasOwn(names,a.ss))return save(root,s,a.ss);
    const field=root.querySelector('.ss-prompt');
    switch(a.ss){
      case 'model':s.profile=a.profile;return draw(root,s,true);
      case 'close':return dialog.close();
      case 'copy':return navigator.clipboard.writeText(field.value).then(()=>toast('已复制提示词'),()=>field.select());
      case 'reset':field.value=c.profiles[model(s,c)].payload.prompt;return edit(root,s,field);
      case 'frame':return Storyboards.open(c.scene,frame(s,c.key).rel);
      case 'back':case 'next':return go(root,s,neighbor(s,a.ss==='back'?-1:1)?.id);
      case 'resume':return nextPending(root,s);
    }
  }
  function dirty(){return [...sessions.values()].some(x=>x.saving||x.drafts.size)}
  return {html,bind,reveal,open,restore,address,trialLink,progress,dirty};
})();
