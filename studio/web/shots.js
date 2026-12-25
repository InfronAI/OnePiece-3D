/* One editable timeline feeds both the script area and the shot-test area. */
const Shots=(()=>{
  const sessions=new Map(), dialog=document.getElementById('shot-dialog');
  const index = () => Library.media().filter(m=>!['discarded','rejected'].includes(m.state.status));
  const lookup = rel => index().find(m=>m.rel_proj===rel);
  const src = m => esc(References.url(m));
  const stage = id => document.querySelector(`[data-area="${id}"] .zone-editor`);
  const projectKey = () => 'studio.shots.v1.'+ACTIVE_SLUG;
  function session() {
    if (!sessions.has(ACTIVE_SLUG)) {
      const tl=structuredClone(PROJECT.script_timeline || {title:PROJECT.charter.title,total_duration_s:PROJECT.charter.target_duration_s});
      if (!tl.nodes?.length) {
        let cursor=0;
        const tc=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0');
        tl.nodes=(PROJECT.script_beats?.acts?.length ? PROJECT.script_beats.acts:[{}]).map((act,i)=>{
          const start=cursor;cursor+=Number(act.target_s)||5;
          return {id:'N'+String(i+1).padStart(2,'0'),act:act.act||'第一幕',timecode:tc(start)+'–'+tc(cursor),
            short_title:act.title||'新镜头',beat_summary:act.summary || (!i && PROJECT.charter.premise) || '',dialogue_zh:'',dialogue_ja:''};
        });
      }
      for(const n of tl.nodes)delete n.reference_rel;
      // Keep trial-only shots reachable even if their script drafts were never saved.
      const restored=new Set();
      for (const r of PROJECT.screen_tests.takes) {
        if (r.source==='canvas') continue;
        if (tl.nodes.some(n=>n.id===r.shot_id)) continue;
        tl.nodes.push({id:r.shot_id,act:'从试拍找回',short_title:r.title,timecode:r.timecode,
          beat_summary:r.summary,dialogue_zh:r.dialogue_zh||'',dialogue_ja:r.dialogue_ja||''});
        restored.add(r.shot_id);
      }
      let settings;
      try {settings=JSON.parse(localStorage.getItem(projectKey()));} catch {}
      const selected=tl.nodes.some(n=>n.id===settings?.selected) ? settings.selected:tl.nodes[0].id;
      sessions.set(ACTIVE_SLUG,{tl,selected,inputs:settings?.inputs || {},dirty:false,busy:false,restored,
        desk:{id:'',editing:false,tab:'',part:0,filter:'all'}});
    }
    return sessions.get(ACTIVE_SLUG);
  }
  function remember() {
    const {selected,inputs}=session();
    try {localStorage.setItem(projectKey(),JSON.stringify({selected,inputs}));} catch {}
  }
  const nodes=()=>session().tl.nodes;
  const current=()=>nodes().find(n=>n.id===session().selected) || nodes()[0];
  const isLocked=()=>PROJECT.stages[1].state.locked;
  function shotSample(n){
    return References.isStyle(n.sample_rel)?null:lookup(n.sample_rel);
  }
  function inputs() {
    const s=session(),n=current(),sample=shotSample(n);
    if (!Object.hasOwn(s.inputs,n.id)) s.inputs[n.id]={
      first:'',last:'',clip:sample?.kind==='video'?n.sample_rel:'',
      instruction:'',seconds:5,pacing:'normal',mode:'local'
    };
    // Discard automatic choices cached by the old editor, including its fallback still.
    const t=s.inputs[n.id];
    if(!t.explicitFirst)t.first=sample?.kind==='image'?sample.rel_proj:'';
    for(const key of ['first','last'])if(References.isStyle(t[key]))t[key]='';
    return t;
  }
  function snapshot() {
    const n=current(),v=inputs();
    return {first:v.first,last:v.last,seconds:v.seconds,pacing:v.pacing,mode:v.mode,instruction:v.instruction,
      shot_id:n.id,title:n.short_title||n.title||n.id,timecode:n.timecode||'',
      dialogue_ja:n.dialogue_ja||'',dialogue_zh:n.dialogue_zh||'',
      summary:n.beat_summary||'',dialogue:n.dialogue_ja||n.dialogue_zh||'',
      direction:References.current().direction||PROJECT.charter.style_route||'',clip:v.mode==='local'?v.clip:''};
  }
  const options=(list,val)=>list.map(([k,v])=>`<option value="${esc(k)}" ${String(k)===String(val)?'selected':''}>${esc(v)}</option>`).join('');
  function sceneList() {
    return nodes().map((n,i)=>`<button data-scene="${i}" aria-pressed="${n.id===current().id}">
      <span>${esc(n.id)}　${esc(n.timecode)}</span><strong>${esc(n.short_title||'未命名镜头')}</strong></button>`).join('');
  }
  function scriptHTML() {
    const n=current(), disabled=isLocked()?'disabled':'';
    return `<section class="shot-script">
      <div class="scene-index">
        <div class="row-between"><strong>镜头列表 · ${nodes().length}</strong><button class="ref-action" id="add-scene" ${disabled}>＋ 新增</button></div>
        <div class="scene-buttons">${sceneList()}</div>
      </div>
      <div class="scene-fields">
        <div class="row-between"><strong>${esc(n.id)}　${esc(n.act || '镜头内容')}</strong>
          <small class="scene-dirty">${session().dirty?'未保存':session().restored.has(n.id)?'试拍草稿 · 保存后写入剧本':'剧本时间线'}</small></div>
        <label>镜头标题<input type="text" data-script="short_title" value="${esc(n.short_title)}" maxlength="220" ${disabled}></label>
        <label>时码<input type="text" data-script="timecode" value="${esc(n.timecode)}" maxlength="64" placeholder="00:00–00:05" ${disabled}></label>
        <label>画面与动作<textarea data-script="beat_summary" rows="5" maxlength="4000" placeholder="场景、人物动作、镜头从哪里开始，到哪里结束……" ${disabled}>${esc(n.beat_summary)}</textarea></label>
        <div class="shot-lines">${[['dialogue_zh','中文台词'],['dialogue_ja','日文台词']].map(([k,title])=>`<label>${title}<textarea rows="2" data-script="${k}" maxlength="2000" ${disabled}>${esc(n[k])}</textarea></label>`).join('')}</div>
      </div>
    </section>`;
  }
  function slot(which,label,rel) {
    const m=lookup(rel);
    return `<div class="frame-slot" data-slot="${which}"><button data-choose="${which}" title="${m?esc(prettyAssetName(m)):'从画布选择'+label}">
      ${m?`<img draggable="false" src="${src(m)}" alt="${esc(label)}">`:`<strong>＋ ${rel?'图片缺失，重新选择':'选择'+label}</strong>`}
      <span>${esc(label)}</span></button>
      ${rel?`<button class="clear-frame" data-clear="${which}" title="移除${label}">×</button>`:''}</div>`;
  }
  function trialsHTML() {
    const n=current(), t=inputs(), cloud=t.mode==='kling', queue=PROJECT.screen_tests;
    const desk=session().desk, files=TrialDesk.files(nodes());
    if(files.length&&!desk.editing)return TrialDesk.html(desk,files,nodes());
    const clips=index().filter(m=>m.kind==='video');
    const choices=nodes().map(x=>[x.id,x.id+' · '+(x.short_title||'未命名')]);
    const busy=session().busy;
    const blocked=PROJECT.short_shots?.count&&!PROJECT.short_shots.released;
    const available=nodes().filter(scene=>queue.takes.some(r=>r.shot_id===scene.id&&r.status==='ready'));
    const reviews=new Set(queue.takes.filter(r=>r.status==='ready'&&
      /^screen_tests\/[\w-]+\/index\.html$/.test(r.review_rel)).map(r=>r.review_rel));
    return `<section class="trial-space">
      ${files.length?'<button class="ref-action td-back" data-return-trials>← 返回样片与提示词</button>':''}
      ${available.length?`<nav class="trial-scenes" aria-label="有样片的场次"><span>试拍样片</span>
        ${available.map(sc=>`<button class="btn btn-subtle" data-preview-scene="${esc(sc.id)}" aria-pressed="${sc.id===n.id}">${esc(sc.id.length<9?sc.id+'　':'')}${esc(sc.short_title)}</button>`).join('')}
        ${[...reviews].map((rel,i)=>`<a class="btn btn-subtle" target="_blank" rel="noopener" href="/media/${esc(PROJECT.rel_dir)}/${esc(rel)}">▶ 连看样片${reviews.size>1?' '+(i+1):''} ↗</a>`).join('')}
      </nav>`:''}
      <div class="trial-inputs">
        ${ShortShots.trialLink()}
        <div class="trial-scene"><label>剧本镜头<select id="trial-scene">${options(choices,n.id)}</select></label><button class="ref-action" data-trial-boards>本场分镜</button><button class="ref-action" data-jump="script_beats">编辑剧本 ↗</button></div>
        <p id="trial-summary">${esc(n.beat_summary||'先在第二步写下画面与动作')}</p>
        <div class="frame-pair">${slot('first','首帧',t.first)}<button class="swap-slot" id="swap-slots" title="交换首尾帧" ${t.last?'':'disabled'}>⇄</button>${slot('last','尾帧（可选）',t.last)}</div>
        <label>镜头要求<textarea rows="2" maxlength="1600" id="trial-instruction" placeholder="例如，先跟随人物，再切到冰面特写。">${esc(t.instruction)}</textarea></label>
        <div class="trial-selects">
          <label>方式<select data-tune="mode">${options([['local','本地试剪'],['kling','Kling 3.0 · 云端']],t.mode)}</select></label>
          <label>时长<select data-tune="seconds">${options([3,4,5,6,8,10].map(i=>[i,i+' 秒']),t.seconds)}</select></label>
          <label>节奏<select data-tune="pacing">${options([['quick','快切'],['normal','自然'],['linger','停留']],t.pacing)}</select></label>
        </div>
        ${cloud?'':`<label>中段素材<select data-tune="clip">${options([['','仅按时长展示所选帧'],...clips.map(m=>[m.rel_proj,prettyAssetName(m)])],t.clip)}</select></label>`}
        <div class="trial-submit"><small>${cloud&&blocked?'短镜逐条通过并交接后可使用云端试拍。':cloud?(queue.cloud_ready?'将上传剧本描述和所选帧，按次计费。':'工作台未配置 FAL_KEY，可先用本地试剪。'):'本地无声试剪只调整素材和切点。镜头要求随版本保存。'}</small>
        <button class="btn btn-primary" id="make-take" ${busy||(cloud&&(blocked||!queue.cloud_ready))?'disabled':''}>${busy?'处理中…':cloud?'生成新版本':'试剪一版'}</button></div>
      </div>
      <div class="take-review">${historyHTML()}</div>
    </section>`;
  }
  function video(row) {
    const poster=/^screen_tests\/[\w-]+\/[\w-]+\.jpg$/.test(row.poster_rel)
      ? ` poster="/media/${esc(PROJECT.rel_dir)}/${esc(row.poster_rel)}"`:'';
    return `<video controls preload="metadata" playsinline${poster} src="/media/${esc(PROJECT.rel_dir)}/${esc(row.rel_proj)}"></video>`;
  }
  function historyHTML() {
    const n=current(), shots=PROJECT.screen_tests.takes.filter(r=>r.shot_id===n.id);
    const ready=shots.filter(x=>x.status==='ready');
    const sample=shotSample(n);
    const still=lookup(inputs().first);
    const screen=sample?.kind==='video'?`<video controls playsinline preload="metadata" src="${src(sample)}"></video>`:
      still?`<img src="${src(still)}" alt="选中的首帧">`:'';
    return `<div class="row-between"><strong>版本对照 · ${shots.length}</strong>
      ${ready.length>1?'<button class="ref-action" id="compare-takes">并排比较 ↗</button>':''}</div>
      ${!shots.length?`<div class="take-empty">${screen}<strong>${sample?.kind==='video'?'剧本原样片':still?'首帧预览':'等待首帧'}</strong><div>试拍后，每版会留在这里，方便回看和选用。</div></div>`:''}
      ${shots.map(r=>{
        const seedance=r.mode==='seedance';
        const diff=!seedance&&hasChanges(r);
        return `<article class="take-card ${r.selected?'picked':''}" data-take="${r.id}">
          <div class="row-between"><strong>V${r.version}　${seedance?'Seedance 2.5':r.mode==='local'?'试剪':'Kling'} · ${r.seconds}s</strong><small>${r.selected?'已选用':seedance?'候选样片':diff?'输入有变更':'当前参数'}</small></div>
          ${r.status==='ready'?video(r):`<p>${esc(r.error || (r.status==='queued'?'已排队，刷新可获取结果':'正在处理'))}</p>`}
          ${seedance?`<p>${esc(r.instruction)}</p>`:''}
          <div class="take-actions">
          ${seedance?'<button class="ref-action" data-action="details">来源与提示词</button>':'<button class="ref-action" data-action="load">载入参数</button>'}
          ${r.status==='ready'?`<button class="ref-action" data-place="${esc(r.rel_proj)}">放到画布</button>`:''}
          ${r.status==='ready'?`<button class="btn btn-subtle" data-action="select">${r.selected?'取消选用':'选用此版'}</button>`:''}
          ${r.status==='queued'?'<button class="btn btn-subtle" data-action="refresh">刷新结果</button>':''}</div>
          <details><summary>剧本与参数</summary><p>${esc([r.timecode,r.title,r.summary,r.dialogue_zh,r.dialogue_ja,r.direction,r.instruction].filter(Boolean).join('\n'))}</p>
            <small>${esc([r.first,r.clip,r.last].filter(Boolean).map(rel=>rel.split('/').pop()).join(' → '))}</small>
            ${isLocked()||seedance?'':'<button class="ref-action" data-action="restore">将这版文字带回剧本</button>'}</details>
        </article>`;
      }).join('')}`;
  }
  function hasChanges(r) {
    return Object.entries(snapshot()).some(([k,value])=>typeof value==='string'?value.trim()!==(r[k]||''):value!==r[k]);
  }
  function updateLabels() {
    stage('character_bible')?.querySelectorAll('[data-take]').forEach(el=>{
      const row=PROJECT.screen_tests.takes.find(r=>r.id===el.dataset.take);
      if(row?.mode==='seedance')return;
      if (row) el.querySelector('small').textContent=(row.selected?'已选用 · ':'')+(hasChanges(row)?'输入有变更':'当前参数');
    });
  }
  function chosenHTML() {
    const chosen=PROJECT.screen_tests.takes.filter(t=>t.selected).sort((a,b)=>nodes().findIndex(n=>n.id===a.shot_id)-nodes().findIndex(n=>n.id===b.shot_id));
    return `<section class="chosen"><div class="row-between"><strong>已选试拍 · ${chosen.length}</strong><button data-jump="character_bible" class="ref-action">回到试拍 ↗</button></div>
      <div class="chosen-grid">${chosen.map(r=>`<div>${video(r)}<span>${esc(r.shot_id)} · ${esc(r.title)} · V${r.version}</span></div>`).join('')}</div></section>`;
  }
  function redraw(id,selector,html) {
    const main=stage(id),element=main?.querySelector(selector);
    if (element) {
      element.outerHTML=html();
      wire(main,id);
    }
  }
  function drawTrials(){
    const old=stage('character_bible')?.querySelector('.td-files');
    const y=old?.scrollTop||0;
    redraw('character_bible','.trial-space',trialsHTML);
    const list=stage('character_bible')?.querySelector('.td-files');
    if(list)list.scrollTop=y;
  }
  function drawScript(){redraw('script_beats','.shot-script',scriptHTML);}
  function select(id) {
    session().selected=id;remember();
    if(SELECTED_STEP==='character_bible')syncAddress();
    drawScript();drawTrials();
    const active=stage('script_beats')?.querySelector('[data-scene][aria-pressed=true]');
    if(active) {
      active.parentElement.scrollTop=Math.max(0,active.offsetTop-100);
      active.parentElement.scrollLeft=Math.max(0,active.offsetLeft-40);
    }
  }
  function go(id) {
    openStep(id);
    stage(id)?.querySelector('.zone-body')?.scrollTo(0,0);
  }
  function frame(which,rel) {
    const t=inputs();
    if(References.isStyle(rel))return toast('美术参考仅用于画风，请另选剧情关键帧',true);
    if (rel && !lookup(rel)) return toast('请重新选择本项目素材',true);
    t[which]=rel;
    if (which==='first') t.explicitFirst=true;
    remember();drawTrials();
  }
  function show(title,content) {
    dialog.innerHTML=`<div class="modal-head"><h3 id="shot-title">${esc(title)}</h3><button id="close-shot" class="icon-btn" aria-label="关闭">×</button></div>
      <div class="ref-dialog-body">${content}</div>`;
    dialog.querySelector('#close-shot').onclick=()=>dialog.close();
    dialog.showModal();
  }
  dialog.onclose=()=>dialog.replaceChildren();
  dialog.onclick=e=>{if (e.target===dialog) dialog.close();};
  function pick(which) {
    const bank=index().filter(m=>m.kind==='image'&&!References.isStyle(m.rel_proj)&&!m.stem.startsWith('forensic_'));
    const rank=m=>Storyboards.link(m.rel_proj)?.scene===current().id||m.rel_proj===current().sample_rel?0:m.step_id==='key_storyboard'?1:m.step_id==='keyframe_production'?2:3;
    bank.sort((a,b)=>rank(a)-rank(b));
    if(!bank.length)return toast('还没有可用的剧情关键帧，请先在画布制作或导入');
    show(which==='first'?'选择首帧':'选择尾帧',`<div class="ref-bank">${bank.map((m,i)=>`<button data-pick="${i}" aria-pressed="${m.rel_proj===inputs()[which]}">
      <img loading="lazy" src="${src(m)}" alt=""><span>${esc(rank(m)===0?'本镜素材 · ':(SHORT_STEP_NAMES[m.step_id]||'画布')+' · ')}${esc(prettyAssetName(m))}</span></button>`).join('')}</div>`);
    dialog.querySelectorAll('[data-pick]').forEach(b=>b.onclick=()=>{frame(which,bank[b.dataset.pick].rel_proj);dialog.close();});
  }
  function compare() {
    const versions=PROJECT.screen_tests.takes.filter(r=>r.shot_id===current().id && r.status==='ready');
    show('版本对照 · '+current().short_title,`<button class="btn btn-primary" id="sync-takes">同步播放</button>
      <div class="take-compare">${[0,1].map(i=>`<div><select aria-label="${i?'右':'左'}侧版本">${options(versions.map((r,j)=>[j,'V'+r.version+' · '+r.seconds+'s']),i)}</select><div></div></div>`).join('')}</div>`);
    dialog.querySelectorAll('select').forEach(b=>{
      b.onchange=()=>{
        const r=versions[b.value];
        b.nextElementSibling.innerHTML=video(r)+`<p>${esc(r.prompt)}</p>`;
      };
      b.onchange();
    });
    dialog.querySelector('#sync-takes').onclick=()=>dialog.querySelectorAll('video').forEach(v=>{v.currentTime=0;v.play().catch(()=>{});});
  }
  async function request(suffix,body) {
    const slug=ACTIVE_SLUG,s=session();
    if (s.busy) return;
    s.busy=true;drawTrials();
    try {
      const res=await api(`/api/v5/projects/${slug}/takes${suffix}`,'POST',body);
      if (slug!==ACTIVE_SLUG) return;
      PROJECT.screen_tests=res.screen_tests;
      const take=res.screen_tests.takes.find(r=>r.id===body.token);
      if(take){Object.assign(s.desk,{id:take.id,editing:false,tab:'',part:0,filter:'all'});syncAddress();}
      if (take?.error) toast(take.error,true);
      else if (take) toast(take.status==='ready'?'已生成试剪版本 V'+take.version:'试拍任务已提交');
      renderStepperRail();
      Pipeline.updatePreview('character_bible');
      redraw('animatic_layout','.chosen',chosenHTML);
    } catch(e) {toast(e.message,true);}
    finally { s.busy=false;if (slug===ACTIVE_SLUG) drawTrials(); }
  }
  function make() {
    const data=snapshot();
    if (!data.summary.trim()) {go('script_beats');return toast('请填写这一镜的画面与动作',true);}
    if (!data.first) return pick('first');
    if (data.mode==='kling') {
      if(PROJECT.short_shots?.count&&!PROJECT.short_shots.released)return toast('请先审阅并交接短镜',true);
      if (!confirm(`将本镜剧本、画面基调、镜头要求和${data.last?'首尾两帧':'首帧'}上传至 fal.ai，付费生成 ${data.seconds} 秒无声样片。确认提交一次？`)) return;
      data.confirmed_upload=true;
    }
    data.token=crypto.randomUUID().replaceAll('-','');
    request('',data);
  }
  function wire(main,id) {
    main.querySelectorAll('[data-jump]').forEach(b=>b.onclick=()=>go(b.dataset.jump));
    if (id==='script_beats') {
      const n=current(), s=session();
      main.querySelectorAll('[data-scene]').forEach(b=>b.onclick=()=>select(nodes()[b.dataset.scene].id));
      main.querySelectorAll('[data-script]').forEach(f=>f.oninput=()=>{
        n[f.dataset.script]=f.value; s.dirty=true;
        main.querySelector('.scene-dirty').textContent='未保存';
        main.querySelector('[data-scene][aria-pressed=true] strong').textContent=n.short_title||'未命名镜头';
        main.querySelector('[data-scene][aria-pressed=true] span').textContent=n.id+'　'+n.timecode;
        const summary=stage('character_bible')?.querySelector('#trial-summary');
        if (summary) {
          summary.textContent=n.beat_summary||'先在第二步写下画面与动作';
          const selector=stage('character_bible').querySelector('#trial-scene');
          selector.selectedOptions[0].textContent=n.id+' · '+(n.short_title||'未命名');
          updateLabels();
        }
        if (f.dataset.script==='short_title') Pipeline.updatePreview('script_beats');
      });
      main.querySelector('#add-scene').onclick=()=>{
        let i=nodes().length+1;
        while(nodes().some(nd=>nd.id==='N'+String(i).padStart(2,'0')))i++;
        const next={id:'N'+String(i).padStart(2,'0'),act:n.act||'',short_title:'新镜头',beat_summary:'',timecode:'',dialogue_zh:'',dialogue_ja:''};
        s.tl.nodes.push(next);s.dirty=true;select(next.id);renderStepperRail();
        Pipeline.updatePreview('script_beats');
        main.querySelector('[data-script="short_title"]').select();
      };
    }
    if (id==='character_bible') {
      const desk=session().desk;
      if(main.querySelector('.td-desk')){
        TrialDesk.bind(main,desk,nodes(),{
          select(file){
            Object.assign(desk,{id:file.id,tab:file.plan?desk.tab:'',part:0});
            select(file.scene);
          },
          edit(){desk.editing=true;drawTrials();syncAddress();},
          request:(id,action)=>request('/'+id+'/'+action,{}),
          compare,show
        });
        return;
      }
      const back=main.querySelector('[data-return-trials]');
      if(back)back.onclick=()=>openTrial(null,desk.id);
      const t=inputs();
      main.querySelector('#trial-scene').onchange=e=>select(e.target.value);
      main.querySelectorAll('[data-preview-scene]').forEach(b=>b.onclick=()=>select(b.dataset.previewScene));
      main.querySelector('[data-trial-boards]').onclick=()=>Storyboards.open(current().id,t.first);
      main.querySelector('#trial-instruction').oninput=e=>{t.instruction=e.target.value;remember();updateLabels();};
      main.querySelectorAll('[data-tune]').forEach(b=>b.onchange=()=>{
        t[b.dataset.tune]=b.dataset.tune==='seconds'?Number(b.value):b.value;remember();drawTrials();
      });
      main.querySelectorAll('[data-choose]').forEach(b=>b.onclick=()=>pick(b.dataset.choose));
      main.querySelectorAll('[data-clear]').forEach(b=>b.onclick=()=>frame(b.dataset.clear,''));
      main.querySelector('#swap-slots').onclick=()=>{[t.first,t.last]=[t.last,t.first];t.explicitFirst=true;remember();drawTrials();};
      main.querySelector('#make-take').onclick=make;
      main.querySelectorAll('[data-slot]').forEach(target=>{
        target.ondragover=e=>{e.preventDefault();target.classList.add('over');};
        target.ondragleave=()=>target.classList.remove('over');
        target.ondrop=e=>{
          e.preventDefault();target.classList.remove('over');
          const rel=e.dataTransfer.getData('application/x-studio-image');
          if(rel)frame(target.dataset.slot,rel);
        };
      });
      const cmp=main.querySelector('#compare-takes');
      if(cmp) cmp.onclick=compare;
      main.querySelectorAll('[data-action]').forEach(b=>b.onclick=()=>{
        const key=b.closest('[data-take]').dataset.take;
        const r=PROJECT.screen_tests.takes.find(x=>x.id===key);
        if(b.dataset.action==='details')return Sources.asset(r.rel_proj);
        if (b.dataset.action==='load') {
          for (const k of ['first','last','seconds','clip','instruction','pacing','mode']) t[k]=r[k];
          t.explicitFirst=true;
          remember();drawTrials();toast('已载入 V'+r.version+' 的试拍参数，保留当前剧本');
        } else if (b.dataset.action==='restore') {
          if (isLocked() || !confirm('将这一镜的标题、时码、动作与台词替换成 V'+r.version+' 的内容？点击剧本区的保存后才写入项目。')) return;
          Object.assign(current(),{short_title:r.title,timecode:r.timecode,beat_summary:r.summary,
            dialogue_zh:r.dialogue_zh||'',dialogue_ja:r.dialogue_ja||''});
          session().dirty=true;
          select(r.shot_id);go('script_beats');
          Pipeline.updatePreview('script_beats');
        } else request('/'+key+'/'+b.dataset.action,{});
      });
    }
  }
  function bind(main,step) {
    wire(main,step.id);
  }
  function use(rel,which) {
    if (lookup(rel)?.kind!=='image'||References.isStyle(rel)) return;
    session().desk.editing=true;
    frame(which,rel);go('character_bible');
  }
  function shortcuts(m) {
    if(References.isStyle(m.rel_proj))return `<button class="ref-action" data-place="${esc(m.rel_proj)}">放到画布</button>`;
    return `<div class="frame-shortcuts" data-frame-path="${esc(m.rel_proj)}">
      <button class="ref-action" data-place="${esc(m.rel_proj)}">放到画布</button>
      <button class="ref-action" data-as="first">用作首帧</button>
      <button class="ref-action" data-as="last">用作尾帧</button></div>`;
  }
  document.addEventListener('click',e=>{
    const b=e.target.closest('[data-as]');
    if (b) use(b.closest('[data-frame-path]').dataset.framePath,b.dataset.as);
  });
  document.addEventListener('dragstart',e=>{
    const path=e.target.closest('.ref-card,.mcard')?.querySelector('[data-frame-path]')?.dataset.framePath;
    if (path) e.dataTransfer.setData('application/x-studio-image',path);
  });
  function syncArt() {
    const s=session();
    for (const n of nodes()) {
      const t=s.inputs[n.id];
      if(t)for(const key of ['first','last'])if(References.isStyle(t[key]))t[key]='';
    }
    inputs();remember();drawTrials();
  }
  function fromCanvas(node) {
    let n=nodes().find(x=>x.id===node.scene||x.id===node.id);
    if (isLocked()) return toast('请先在剧本页解锁编辑',true);
    if (n && !confirm('用画布上的内容更新这一镜的草稿？在剧本区点保存后才会写入项目。')) return;
    if (!n) {
      n={id:node.id,act:'画布创作',timecode:'',dialogue_zh:'',dialogue_ja:''};
      nodes().push(n);
    }
    n.short_title=node.title;n.beat_summary=node.text;session().dirty=true;
    select(n.id);go('script_beats');renderStepperRail();
    return n.id;
  }
  function refresh() {
    drawTrials();redraw('animatic_layout','.chosen',chosenHTML);
    renderStepperRail();
  }
  function prepare({scene,first,last,clip,instruction,seconds,pacing,summary}) {
    session().desk.editing=true;
    if(scene&&nodes().some(t=>t.id===scene))select(scene);
    const extra=summary && summary!==current().beat_summary?summary:'';
    const t=inputs();
    Object.assign(t,{first:first||'',last:last||'',clip:clip||'',instruction:[extra,instruction].filter(Boolean).join('\n').slice(0,1600),
       seconds,pacing,explicitFirst:!!first,mode:'local'});
    remember();drawTrials();go('character_bible');
    toast('已带入画布参数，请核对当前剧本镜头');
  }
  function fromStoryboard(id,rel){
    if(!nodes().some(n=>n.id===id)||Storyboards.link(rel)?.scene!==id||References.isStyle(rel))return toast('请先核对当前场次和图片',true);
    select(id);
    use(rel,'first');
    toast('已带入本场剧情和首帧，尚未试拍');
  }
  function address(url){
    const {desk}=session();
    const file=desk.editing?null:TrialDesk.files(nodes()).find(f=>f.id===desk.id);
    url.searchParams.set('scene',file?.scene||current().id);
    if(file?.take)url.searchParams.set('take',file.id);
    if(file?.plan){
      url.searchParams.set('segment',file.plan.id);
      if(desk.tab)url.searchParams.set('profile',desk.tab);
    }
  }
  function openTrial(id,token,segment,profile){
    const files=TrialDesk.files(nodes()), desk=session().desk;
    const file=files.find(x=>x.plan&&x.plan.id===segment&&(!id||x.scene===id))||
      files.find(x=>x.id===token&&(!id||x.scene===id))||
      (id?files.find(x=>x.scene===id):files.find(x=>x.id===desk.id&&x.take))||
      (!id&&files.find(x=>x.take?.status==='ready'))||(!id&&files[0]);
    const tab=file?.plan&&Object.hasOwn(file.plan.profiles,profile)?profile:'';
    Object.assign(desk,{id:file?.id||'',editing:!file,tab,part:0,filter:'all'});
    if(file)select(file.scene);
    else if(nodes().some(n=>n.id===id))select(id);
    else drawTrials();
    go('character_bible');
  }
  return {nodes,current,address,scriptHTML,trialsHTML,chosenHTML,bind,use,drawTrials,shortcuts,syncArt,prepare,refresh,fromCanvas,fromStoryboard,openTrial,scriptDirty:()=>session().dirty,
    clear:slug=>sessions.delete(slug),dirty:()=>[...sessions.values()].some(s=>s.dirty),
    timeline:()=>structuredClone(session().tl),saved:slug=>{const s=sessions.get(slug);if(s){s.dirty=false;s.restored.clear();}}};
})();
