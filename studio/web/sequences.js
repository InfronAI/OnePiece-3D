/* The four production views share the same segment, selection and time range. */
const Sequences = (()=>{
  const steps=['segments','segment_trials','edit','final_delivery_qa'];
  const handles=id=>steps.includes(id);
  const pad=n=>String(n).padStart(2,'0');
  const time=n=>pad(Math.floor(n/60))+':'+pad(Math.floor(n%60));
  const range=r=>time(r.start)+' – '+time(r.end);
  const key=i=>'S'+pad(i+1);
  const media=rel=>'/media/'+PROJECT.rel_dir+'/'+rel.split('/').map(encodeURIComponent).join('/');
  const img=(rel,name='')=>rel?`<img src="${esc(media(rel))}" alt="${esc(name)}" loading="lazy" draggable="false">`:'';
  const nameOf=rel=>current?.conceptNames?.get(rel)||PROJECT.provenance.sources[rel]?.title||rel.split('/').pop().replace(/^(PH_art\d+_|PH_v12_canon_\d+_)|\.\w+$/g,'').replaceAll('_',' ');
  const btn=(action,text,style='',disabled=false)=>`<button type="button" class="${style}" data-do="${action}" ${disabled?'disabled':''}>${text}</button>`;
  const projectPath=()=>'/api/v5/projects/'+encodeURIComponent(ACTIVE_SLUG)+'/segments';
  const AUDIO_LABELS={
    sfx_only:'番外母带（仅环境/霸气音效 + 口型，留声优配音轨）',
    full:'试拍导轨（模型直出日语台词 + 环境音效）',
    silent:'静默画面（无音轨）'
  };
  let pos=0,current=null,linked=null,filterMode='all';
  const dirty=()=>!!(current&&(current.busy||current.changed));
  function canLeave(){
    if(current?.busy)return false;
    if(current?.changed&&!confirm('放弃本段尚未保存的修改？'))return false;
    if(current)current.changed=false;
    return true;
  }
  function restore(slug,step){
    current=null;linked=null;filterMode='all';
    const idx=Number(new URL(location).searchParams.get('seq'))-1;
    pos=handles(step)&&Number.isInteger(idx)&&idx>0?idx:0;
  }
  function address(url){
    if(handles(url.searchParams.get('step')))url.searchParams.set('seq',pos+1);
    else url.searchParams.delete('seq');
  }
  function fromCanvas(scene,frames){
    if(!canLeave())return;
    linked={scene,frames:frames.slice(0,2).map(f=>f.rel)};
    openStep('segment_trials');
  }
  window.addEventListener('keydown',e=>{
    if(!current||!current.root?.isConnected||current.root.hidden)return;
    if(document.querySelector('dialog[open], .modal.open, .lightbox:not([hidden])'))return;
    const ctx=current,{root}=ctx;
    if(!e.isComposing&&(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){
      e.preventDefault();
      root.querySelector('[data-do="save"]:enabled')?.click();
      return;
    }
    if(!e.isComposing&&!e.altKey&&!e.ctrlKey&&!e.metaKey&&!e.target.matches('input,textarea,select,[contenteditable="true"]')&&!ctx.changed&&!ctx.busy&&ctx.data?.rows){
      if(e.key==='['&&pos>0){e.preventDefault();pos--;ctx.preview='';draw(ctx);}
      if(e.key===']'&&pos<ctx.data.rows.length-1){e.preventDefault();pos++;ctx.preview='';draw(ctx);}
    }
  });
  async function mount(root,step){
    const ctx={root,step,phase:steps.indexOf(step),slug:ACTIVE_SLUG,changed:false,busy:false};
    current=ctx;
    root.classList.add('seq-editor');
    root.innerHTML='<div class="seq-empty">正在读取剧本与分段…</div>';
    root.onclick=root.oninput=root.onchange=root.onkeydown=null;
    root.tabIndex=-1;
    try{
      const {sequence}=await api(projectPath());
      if(current!==ctx||!root.isConnected)return;
      ctx.data=sequence;
      if(linked){
        const index=sequence.rows.findIndex(r=>r.sections.some(s=>s.id===linked.scene));
        if(index>=0) pos=index;
        if(linked.scene&&sequence.rows.filter(r=>r.sections.some(s=>s.id===linked.scene)).length>1)
          toast('本场跨多段，请核对图片对应的时间范围');
        ctx.linked=linked.frames;
        linked=null;
      }
      draw(ctx);
      root.onclick=e=>{
        const b=e.target.closest('button');
        if(!b||b.disabled||ctx.busy||current!==ctx)return;
        click(ctx,b).catch(err=>toast(err.message,true));
      };
      root.oninput=e=>{
        if(!e.target.matches('[data-edit], [data-trim]'))return;
        const row=ctx.data.rows[pos];
        if(e.target.dataset.edit==='override'){
          root.querySelector('[data-counter]').textContent=e.target.value.length+' 字';
        }
        if(e.target.dataset.edit==='resolution'||e.target.dataset.edit==='model'){
          const nextModel=root.querySelector('[data-edit="model"]')?.value||row.model;
          const nextRes=root.querySelector('[data-edit="resolution"]')?.value||row.settings.resolution;
          const pre=root.querySelector('.seq-params pre');
          if(pre)pre.textContent=JSON.stringify({...row.settings,model:nextModel,resolution:nextRes},null,2);
        }
        ctx.changed=true;
        const save=root.querySelector('[data-do="save"]');
        if(save)save.disabled=false;
        const cancel=root.querySelector('[data-do="cancel"]');
        if(cancel)cancel.hidden=false;
        const status=root.querySelector('.seq-status');
        if(status)status.textContent='有未保存修改';
      };
    }catch(err){
      root.innerHTML=`<div class="seq-empty">${esc(err.message)}${btn('reload','重试')}</div>`;
      root.querySelector('button').onclick=()=>mount(root,step);
    }
  }
  function archive(ctx){
    return `<details class="seq-archive"><summary>制作资料 ⌄</summary><div>
      ${ctx.data.info.issue?'':btn('style','全片风格与声音')+btn('smart_resegment','⚡ 智能按场次/奇观重切')+btn('batch_min_res','全片切最低分辨率（试拍默认）')+btn('batch_1080p','全片切 1080p（定版）')+btn('package','导出全片计划 ↓')}
      ${btn('key_storyboard','分镜库　'+Storyboards.count()+' 张')}
      ${PROJECT.short_shots.count?btn('short_shots','短镜补拍　'+PROJECT.short_shots.count+' 条'):''}
      ${btn('character_bible','历史试拍 ↗')}</div></details>`;
  }
  function matchesFilter(r,phase){
    if(filterMode==='r2v')return r.lint?.is_r2v;
    if(filterMode==='i2v')return !r.lint?.is_r2v;
    if(filterMode==='qa')return phase===1?!r.selected:(r.lint&&r.lint.status!=='clean');
    return true;
  }
  function outline(data,phase){
    const r2vCount=data.rows.filter(r=>r.lint?.is_r2v).length;
    const qaCount=data.rows.filter(r=>phase===1?!r.selected:(r.lint&&r.lint.status!=='clean')).length;
    return `<aside class="seq-list">
      <div class="seq-list-head">
        <h4>全片段落 <span>${data.rows.length} 段</span></h4>
        <div class="seq-filters" role="tablist" aria-label="筛选段落">
          <button type="button" data-filter="all" aria-selected="${filterMode==='all'}">全部</button>
          <button type="button" data-filter="r2v" aria-selected="${filterMode==='r2v'}">锁脸 ${r2vCount}</button>
          <button type="button" data-filter="i2v" aria-selected="${filterMode==='i2v'}">首尾 ${data.rows.length-r2vCount}</button>
          <button type="button" data-filter="qa" aria-selected="${filterMode==='qa'}">${phase===1?'待选 ':'待检 '}${qaCount}</button>
        </div>
      </div>
      <nav aria-label="全片段落">${data.rows.map((r,i)=>{
        if(!matchesFilter(r,phase)&&i!==pos)return '';
        const isR2v=r.lint?.is_r2v;
        const warnDot=r.lint&&r.lint.status!=='clean'?`<i class="seq-dot-${esc(r.lint.status)}" title="含提示词或锚点提醒"></i>`:'';
        return `<button data-index="${i}" aria-current="${i===pos}" title="${esc(r.title)} · ${range(r)}">
          <span class="seq-thumb">${img(r.opening)||key(i)}${phase&&r.selected?'<b>✓</b>':''}</span>
          <span>
            <strong>${warnDot}${esc(r.title)}</strong>
            <small>${key(i)} · ${time(r.start)} · ${r.seconds}s · <em class="tag-${isR2v?'r2v':'i2v'}">${isR2v?'R2V':'I2V'}</em> ${esc(r.settings.resolution)}</small>
          </span></button>`;
      }).join('')}</nav></aside>`;
  }
  function script(r){
    const draft=/^03_segments\/[\w.-]+\/index\.html$/.test(r.revision_page||'') && !r.revision_page.includes('..')
      ? `<a class="link" href="${esc(media(r.revision_page))}" target="_blank" rel="noopener">${esc(r.revision_label||'段落修订稿')} ↗</a>`:'';
    return `${draft}<details class="seq-script"><summary>剧本原文　${r.sections.map(s=>esc(s.id)).join(' / ')} <small>展开看动作与对白</small></summary>
      ${r.sections.map(s=>`<section><b>${esc(s.title)}　${range(s)}</b> <small>${esc(s.heading)}</small>
      ${s.cues.map(c=>`<p><time>+${c.at}s</time><span>${esc(c.text)}</span></p>`).join('')}</section>`).join('')}</details>`;
  }
  function art(r){
    const isR2v=r.lint?.is_r2v;
    return `<div class="seq-art"><div class="seq-line"><b>造型与场景参考</b>${btn('refs','调整','link')}</div>
      <div>${r.refs.map((rel,idx)=>`<button data-zoom="${esc(rel)}" class="${isR2v&&idx<3?'ref-uploaded':''}" title="${esc(nameOf(rel))}${isR2v&&idx<3?'（随请求上传锁脸）':''}">${img(rel,nameOf(rel))}${isR2v&&idx<3?'<em>锁脸</em>':''}</button>`).join('')||'<small>可从画布已确认的参考图中选取</small>'}</div>
      <small>${isR2v?'✓ R2V 锁脸模式：前 3 张造型/场景卡将打包进 image_urls 随请求上传。':'I2V 首尾帧模式：此处仅供本地对照造型光色；如需上传锁脸请切换为 R2V 模型。'}</small></div>`;
  }
  function sceneConcepts(r){
    const guides=(r.concept_frames||[]).filter(g=>g.file!==r.opening&&g.file!==r.closing&&g.at>=r.start&&g.at<r.end);
    if(!guides.length)return '';
    return `<div class="seq-concepts"><b>段内动作关键帧</b>
      ${guides.map(g=>{
        const cutAt=Math.round(g.at);
        const canSplit=cutAt>=r.start+3&&cutAt<=r.end-3;
        return `<div class="seq-concept-card"><button type="button" class="seq-picture" data-zoom="${esc(g.file)}" title="${esc(g.title)}">
          ${img(g.file,g.title)}<span>+${+(g.at-r.start).toFixed(1)} 秒　${esc(g.title)}</span></button>
          <div class="seq-line"><small>${esc(g.caption||'')}</small>
          ${canSplit?`<button type="button" class="link" data-split-at="${cutAt}" data-split-img="${esc(g.file)}">✂ 在此切开并作首帧</button>`:''}</div></div>`;
      }).join('')}
      <small>段内关键帧默认不随首尾帧发送；点「在此切开并作首帧」可将其直接升格为新段落锚点。</small></div>`;
  }
  function promptLintBar(r){
    const lint=r.lint;
    if(!lint)return '';
    if(lint.status==='clean'){
      const anchorMsg=lint.is_r2v?'R2V 多图角色锁脸已就绪':(lint.face_locked?'首尾帧含清晰角色锚点':'宏观奇观首尾锚定');
      return `<div class="seq-lint seq-lint-ok"><span>✓ 原著考据与防幻觉预检通过 · ${esc(anchorMsg)}</span><small>快捷键：[ / ] 切段</small></div>`;
    }
    const hasHallucination=lint.warnings.some(w=>w.code==='hallucination_phrase');
    const hasBlindFace=lint.warnings.some(w=>w.code==='blind_face')&&r.seconds<=15;
    return `<div class="seq-lint seq-lint-${esc(lint.status)}">
      <div class="seq-line"><b>${lint.status==='error'?'⚠ 发现高危致幻词或旧版穿帮帧':'提示词与锁脸建议'}（${lint.warnings.length}）</b>
        <div>
          ${hasHallucination?btn('clean_prompt','✨ 一键视觉化清洗','accent'):''}
          ${hasBlindFace?btn('quick_r2v','⚡ 切为 HappyWan Prime R2V 锁脸','link'):''}
        </div>
      </div>
      <ul>${lint.warnings.map(w=>`<li><b>${esc(w.title)}</b>：${esc(w.detail)}</li>`).join('')}</ul>
    </div>`;
  }
  function promptEditor(r){
    return `${promptLintBar(r)}
      <div class="seq-line seq-prompt-top"><b>完整视觉 Prompt</b><small data-counter>${r.prompt.length} 字</small>
      ${r.override?btn('reset','恢复自动编译','link'):''}${btn('copy','复制全文','link')}</div>
      <textarea class="seq-prompt" data-edit="override" aria-label="完整 Prompt" maxlength="52000" spellcheck="false">${esc(r.prompt)}</textarea>`;
  }
  function settings(ctx,r){
    const args=r.settings;
    const models=ctx.data.models||{};
    const curSpec=models[r.model]||{label:'可灵 4.5 Preview',mode:'i2v',resolutions:['480p','1080p']};
    const isR2v=curSpec.mode==='r2v';
    const approved=ctx.data.info.approved.includes('segments');
    const audioLabel=AUDIO_LABELS[ctx.data.audio_mode]||AUDIO_LABELS.full;
    return `<div class="seq-config">
      <div class="seq-line"><b>视频生成模型路由</b><small>${isR2v?'多图角色锁脸 (R2V)':'首尾帧锚定 (I2V)'}</small></div>
      <select class="seq-model-select" aria-label="视频生成模型" data-edit="model">
        ${Object.entries(models).map(([id,spec])=>{
          const tooLong=r.seconds>spec.max_seconds;
          return `<option value="${esc(id)}" ${r.model===id?'selected':''} ${tooLong?'disabled':''}>${esc(spec.label)}${tooLong?`（需≤${spec.max_seconds}s，请先拆分）`:''}</option>`;
        }).join('')}
      </select>
      <small>声音策略：${esc(audioLabel)}</small>
      <div class="seq-values"><span><small>时长</small>${args.duration} 秒</span>
        <label><small>分辨率</small><select aria-label="分辨率" data-edit="resolution">${(curSpec.resolutions||['480p','1080p']).map(v=>`<option ${args.resolution===v?'selected':''}>${v}</option>`).join('')}</select></label>
        <span><small>${isR2v?'锁脸图数':'水印'}</small>${isR2v?(args.image_urls?.length||0)+' 张':(args.watermark?'开启':'关闭')}</span>
      </div>
      <div class="seq-frames">${['opening','closing'].map((k,i)=>{
        const path=r[k]||'',title=nameOf(path);
        const tag=i?(isR2v?'收势参考 · 可选':'尾帧 · 可选'):(isR2v?'主起势帧':'首帧');
        return `<div><button class="seq-picture" ${path?`data-zoom="${esc(path)}"`:`data-do="${k}"`} title="${esc(path||k)}">${img(path)||'+ 选择图片'}
          <span>${tag}</span></button>
          <div class="seq-line"><small title="${esc(title)}">${esc(title)||'未指定'}</small>
          ${btn(k,path?'更换':'选择','link')}${path?btn('clear-'+k,'移除','link'):''}</div></div>`;
      }).join('')}</div>
      ${ctx.linked?.length?btn('linked','使用带入的首尾帧','accent'):''}
      ${pos&&ctx.data.rows[pos-1].closing&&ctx.data.rows[pos-1].closing!==r.opening?btn('match','用上一段尾帧作为首帧','link'):''}
      ${sceneConcepts(r)}
      <details class="seq-params"><summary>动作与受力复核</summary>
        <p>用同一固定点判断移动方向。核对施力、接触、支撑、惯性和解除受力的先后，检查切镜后手脚与道具的位置。</p>
        ${r.sections.map(s=>`<a href="/script.html?project=${encodeURIComponent(ACTIVE_SLUG)}&amp;motion=1#${encodeURIComponent(s.id)}" target="_blank" rel="noopener">${esc(s.title)} ↗</a>`).join('　')}
      </details>
      <details class="seq-params"><summary>查看请求参数</summary>
        <pre>${esc(JSON.stringify(args,null,2))}</pre><small>此处显示项目路径，导出请求时自动将所选图片编码为 Base64，不含任何密钥。</small></details>
      <div class="seq-line"><small>${!approved?'确认分段后可导出':(r.opening||(isR2v&&r.refs.length))?'含 Base64 图片数据，仅导出到本机':'请选择首帧'}</small>${btn('export','导出请求 JSON ↓','',!(r.opening||(isR2v&&r.refs.length))||!approved)}</div>
    </div>`;
  }
  function planPanel(ctx,r,next){
    const canMerge=next&&next.end-r.start<=45;
    return `<article class="seq-plan seq-direct">
      <section class="seq-copy">${promptEditor(r)}${script(r)}</section>
      <aside>${settings(ctx,r)}
        <div class="seq-cuts"><div class="seq-line"><b>分段控制 · 建议 8–22 秒</b>${next?btn('move','调整切点','link'):''}</div>
          <div class="seq-line">${btn('split','拆成两段','',r.seconds<6)}${next?btn('merge','合并下一段','',!canMerge):''}</div>
          <div class="seq-line">${btn('smart_resegment','⚡ 智能按场次/奇观重切全片','ghost')}</div>
        </div>
        ${art(r)}
      </aside>
    </article>`;
  }
  function player(r,rel){
    return rel?`<video class="seq-player" controls playsinline preload="metadata" src="${esc(media(rel))}"></video>`:
      `<div class="seq-view">${img(r.opening)}<span>${r.opening?'首帧预览':'尚未添加样片'}</span></div>`;
  }
  function currentTake(ctx,r){
    return r.takes.find(t=>t.rel===ctx.preview)||r.takes.find(t=>t.rel===r.selected)||
      r.takes.findLast(t=>!t.history);
  }
  function reviewNotes(take){
    if(!Array.isArray(take?.review))return '';
    const notes=take.review.filter(n=>Number.isFinite(n?.at)&&n.at>=0&&n.at<take.duration);
    if(!notes.length)return '';
    return `<details class="seq-review"><summary>样片复盘 · ${notes.length} 处　<small>点时间回看</small></summary>
      ${notes.map(n=>`<div><button type="button" data-replay="${n.at}" aria-label="从 ${time(n.at)} 回看${esc(n.title)}">▶ ${time(n.at)}</button>
        <p><b>${esc(n.title)}</b>　${esc(n.issue)}<br><small>修订　${esc(n.change)}</small></p></div>`).join('')}
    </details>`;
  }
  function trial(ctx,r){
    const approved=ctx.data.info.approved.includes('segments');
    const take=currentTake(ctx,r);
    return `<article class="seq-trial">
      <section>
        ${player(r,take?.rel)}
        ${take?.audio_issue?`<small role="status">${esc(take.audio_issue)}，可预览。合成前请补好声音。</small>`:take?.audio?'<small>已检测到声音</small>':''}
        ${take?.review_page ? `<a class="link" href="${esc(media(take.review_page))}" target="_blank" rel="noopener">同步对照与逐帧复核 ↗</a>` : ''}
        ${reviewNotes(take)}
        <div class="seq-line"><b>样片版本 · ${r.takes.length}</b>
          ${take?`<small data-video-size></small><a class="link" href="${esc(media(take.rel))}" target="_blank" rel="noopener">原片 ↗</a>`:''}
          ${btn('take','＋ 加入视频','link')}</div>
        <div class="seq-versions">${r.takes.map((t,i)=>`<button data-preview="${i}" aria-pressed="${take===t}"><span>${esc(t.label)}${r.selected===t.rel?'　✓ 已选用':''}</span><small>${t.history?'历史 · ':''}${t.duration.toFixed(1)}s</small></button>`).join('')||'<small>可从项目资产库选择视频，或导出右侧请求 JSON 生成后导入。</small>'}</div>
        ${take?`<div class="seq-line"><small>${take.history?'历史样片，未使用本次修改的提示词':esc(take.origin||'项目样片')}</small>${btn('select',r.selected===take.rel?'取消选用':'选用此版','',!approved)}</div>`:''}
        ${r.comparison?`<a href="${esc(media(r.comparison))}" target="_blank" rel="noopener">历史对照 · 整段与拼接版 ↗</a>`:''}
        ${script(r)}
        ${art(r)}
      </section>
      <section>${promptEditor(r)}${settings(ctx,r)}</section>
    </article>`;
  }
  function editing(ctx,r){
    const chosen=r.takes.find(t=>t.rel===r.selected);
    const enabled=ctx.data.info.approved.includes('segment_trials');
    const total=ctx.data.rows.reduce((n,x)=>n+(x.trim?x.trim[1]-x.trim[0]:0),0);
    return `<article class="seq-plan"><section>${player(r,r.selected)}
       ${chosen?`<div class="seq-line"><b>${esc(chosen.label)}</b><small>片源 ${chosen.duration}s</small></div>
       <div class="seq-trim">${['入点','出点'].map((label,i)=>`<label>${label} <input type="number" data-trim="${i}" value="${r.trim[i]}" min="0" max="${chosen.duration}" step="0.01" ${enabled?'':'disabled'}> 秒</label>${btn('set'+i,'取当前帧','link',!enabled)}`).join('')}</div>`:'<p>本段还未选片。</p>'}
       ${btn('segment_trials','回到选片')}</section>
       <aside><h3>当前剪辑 · ${total.toFixed(2)} 秒</h3><p>已选 ${ctx.data.info.selected} / ${ctx.data.rows.length} 段</p>
       <div class="seq-line">${btn('play','从本段连看','accent',!chosen)}${btn('edl','导出剪辑清单 ↓','',!enabled)}</div>
       ${r.incoming?`<h4>上段落点</h4><p>${esc(r.incoming)}</p>`:''}
       <h4>本段落点</h4><p>${esc(r.landing||r.goal)}</p>${script(r)}</aside></article>`;
  }
  function final(ctx,r){
    const data=ctx.data,ready=data.info.approved.includes('edit'),rel=ctx.delivery||data.final||data.renders[0];
    return `<article class="seq-plan"><section>${player(r,rel)}
      <div class="seq-line"><small>${rel?esc(rel.split('/').pop()):'尚未导入交付视频'}</small>${data.final?'':btn('delivery','选择成片','',!ready)}</div></section>
      <aside><h3>${data.final?'成片已确认':'成片检查'}</h3>
      <p>${ready?'核对剪辑点、音画同步、字幕和片尾。定版会将交付视频与本次剪辑关联。':'先在剪辑精修中确认时序和版本。'}</p>
      <p>${data.info.selected} / ${data.rows.length} 段已选片</p>
      ${ready&&!data.final?btn('render','本地合成 MP4','accent')+'<small>合成会保留同期声，检查每段选用范围和成片音轨。也可选择外部精修后的成片。</small>':''}
      ${ready?btn('edl','导出剪辑清单 ↓'):''}
      ${rel?`<a href="${esc(media(rel))}" download>下载视频 ↓</a>`:''}</aside></article>`;
  }
  function draw(ctx){
    const {root,data,step,phase}=ctx;
    const {info,rows}=data;
    ctx.conceptNames=new Map(rows.flatMap(r=>(r.concept_frames||[]).map(g=>[g.file,g.title])));
    const listTop=root.querySelector('.seq-list nav')?.scrollTop||0;
    root.querySelectorAll('video').forEach(v=>v.pause());
    pos=Math.min(pos,Math.max(0,rows.length-1));
    const row=rows[pos],next=rows[pos+1],approved=info.approved.includes(step),previous=steps[phase-1];
    const label=['确认分段，进入试拍','确认选片，进入剪辑','确认剪辑，查看成片','确认定版'][phase];
    const title=SHORT_STEP_NAMES[step];
    const canConfirm=info.approved.length===phase&&(phase!==1||info.selected===rows.length)&&(phase!==3||ctx.delivery||data.renders.length);
    const prior=phase>info.approved.length;
    const cleanCount=rows.filter(r=>!r.lint||r.lint.status==='clean').length;
    root.innerHTML=`<div class="seq-top"><strong>${pad(phase+3)}　${title}</strong>
      <small>剧本 V${pad(data.script)}　·　分段 P${pad(info.revision)}　·　美术 V${pad(data.art)}　·　${rows.length} 段 / ${time(info.duration)}　·　质检 ${cleanCount}/${rows.length} 净</small>
      <div class="seq-spacer"></div>${archive(ctx)}${phase===0?btn('segment_trials','查看试拍 ↗','ghost'):btn('segments','剧情分段','ghost')}</div>`+
      (info.issue||!row?`<div class="seq-empty"><h3>${esc(info.issue||'尚无段落')}</h3>
      <div class="seq-line">
        ${info.stale&&!info.source_issue?btn('rebase','保留切点更新分段','ghost')+btn('smart_resegment','⚡ 智能按场次/奇观重切','accent'):btn(info.issue.includes('美术')?'project_charter':'script_beats','返回'+(info.issue.includes('美术')?'美术参考':'剧本创作'),'accent')}
      </div></div>`:
      `<div class="seq-shell ${phase===3?'seq-single':''}">
      ${phase!==3?outline(data,phase):''}
      <div class="seq-body">${phase===3?'':`<div class="seq-clock">
       <div class="seq-line"><strong>${key(pos)}　${esc(row.title)}</strong>${phase===0?btn('rename','改名','link'):''}<div class="seq-spacer"></div>
       <small>${range(row)}　·　${row.seconds} 秒　·　${row.lint?.is_r2v?'多图锁脸 R2V':'首尾帧 I2V'}</small></div>
       <nav aria-label="剧本时间线">${rows.map((r,i)=>`<button style="flex:${r.seconds}" data-index="${i}" class="${r.lint?.is_r2v?'bar-r2v':''}" aria-current="${i===pos}" aria-label="定位到 ${esc(r.title)}" title="${key(i)} ${esc(r.title)} · ${range(r)} (${r.seconds}s)">${pad(i+1)}</button>`).join('')}</nav></div>`}
      ${[planPanel,trial,editing,final][phase](ctx,row,next)}
      </div></div>
      <div class="seq-bottom">${btn(previous||'script_beats','← '+SHORT_STEP_NAMES[previous||'script_beats'],'ghost')}
       <span class="seq-status" role="status">${approved?'已确认':prior?'待确认'+SHORT_STEP_NAMES[steps[info.approved.length]]:phase===1?'已选 '+info.selected+' / '+rows.length+' 段':'待确认'}</span><div class="seq-spacer"></div>
       <button type="button" class="ghost" data-do="cancel" hidden>撤销修改</button>
       ${phase<3?btn('save',phase===0?'保存修改':phase===1?'保存设定':'保存切点','',true):''}
       ${approved?(phase<3?btn(steps[phase+1],SHORT_STEP_NAMES[steps[phase+1]]+' →','accent'):''):
        prior?btn(steps[info.approved.length],'前往'+SHORT_STEP_NAMES[steps[info.approved.length]],'accent'):btn('confirm',label,'accent',!canConfirm)}</div>`);
    const video=root.querySelector('.seq-trial video'),size=root.querySelector('[data-video-size]');
    if(video&&size){
      const showSize=()=>{size.textContent=video.videoWidth+' × '+video.videoHeight;};
      if(video.readyState>=1)showSize();
      else video.addEventListener('loadedmetadata',showSize,{once:true});
    }
    const nav=root.querySelector('.seq-list nav');
    if(nav){
      nav.scrollTop=listTop;
      nav.querySelector('[aria-current=true]')?.scrollIntoView({block:'nearest'});
    }
    ctx.changed=false;
    if(current===ctx)syncAddress();
  }
  function download(name,data){
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
    a.download=name; a.click();setTimeout(()=>URL.revokeObjectURL(a.href),20000);
  }
  function refreshProgress(ctx){
    const f=ctx.data.info;
    PROJECT.sequence=f;
    PROJECT.current_step=steps[Math.min(f.approved.length,3)];
    for(const s of PROJECT.stages){
      if(handles(s.id))s.state.status=f.approved.includes(s.id)?'approved':PROJECT.current_step===s.id?'in_progress':'pending';
    }
    renderStepperRail();
    const stage=PROJECT.stages.find(s=>s.id===PROJECT.current_step);
    document.getElementById('flow-resume').textContent='制作进度　'+pad(stage.step_no)+' '+stage.name+' ↗';
    document.getElementById('flow-resume').onclick=()=>openStep(stage.id);
  }
  async function send(ctx,body){
    if(ctx.busy||current!==ctx||ctx.slug!==ACTIVE_SLUG)return;
    ctx.busy=true;ctx.root.inert=true;
    try{
      const data=await api(projectPath(),'POST',{...body,index:pos,token:ctx.data.info.token});
      if(ctx!==current||ctx.slug!==ACTIVE_SLUG)return;
      if(data.payload){
        const r=ctx.data.rows[pos];
        const tag=(r.lint?.is_r2v?'r2v':'kling45');
        download(`${key(pos)}-${tag}.json`,data.payload);
        return;
      }
      ctx.data=data.sequence;
      if(body.action==='take')ctx.preview=body.rel;
      if(body.action==='rebase'||body.action==='smart_resegment')pos=0;
      draw(ctx);refreshProgress(ctx);
      toast(({
        save:'已保存',
        split:'已拆分并绑定切点',
        merge:'已合并',
        take:'已加入候选',
        select:'选片已更新',
        trim:'剪辑已更新',
        confirm:'已确认',
        rebase:'已保存原版本并更新分段',
        smart_resegment:'已按场次与奇观锚点完成智能重切',
        clean_prompt:'已完成视觉化去幻觉清洗',
        batch_settings:'已批量更新全片分辨率'
      })[body.action]||'已更新');
      return true;
    }catch(err){toast(err.message,true);return false;}
    finally{ctx.root.inert=false;ctx.busy=false;}
  }
  function modal(title,content,ok,apply){
    const d=document.createElement('dialog');
    d.className='seq-dialog';
    d.innerHTML=`<form method="dialog"><header><b>${esc(title)}</b><button formnovalidate value="cancel" aria-label="关闭">×</button></header>${content}
       ${ok?`<footer><button formnovalidate value="cancel">取消</button><button value="ok" class="accent">${esc(ok)}</button></footer>`:''}</form>`;
    d.onclose=()=>{if(d.returnValue==='ok')apply(d);d.remove();};
    document.body.appendChild(d);d.showModal();
  }
  function selectRefs(ctx,r){
    const isR2v=r.lint?.is_r2v;
    modal('核对造型与场景'+(isR2v?'（前 3 张随 R2V 请求上传锁脸）':''),`<div class="seq-grid">${References.current().references.map((ref,i)=>`
      <label title="${esc(ref.note)}"><input type="checkbox" value="${esc(ref.rel_proj)}" ${r.refs.includes(ref.rel_proj)?'checked':''}>
      ${img(ref.rel_proj)}<span>${esc(nameOf(ref.rel_proj))}</span></label>`).join('')}</div>`,'保存参考',
      d=>send(ctx,{action:'save',changes:{refs:[...d.querySelectorAll('input:checked')].map(x=>x.value)}}));
  }
  function changePoint(ctx,r,next,split){
    const min=Math.max(r.start+3,split?0:next.end-45),max=Math.min(r.start+45,(split?r.end:next.end)-3);
    const point=split?r.start+Math.floor(r.seconds/2):r.end;
    modal(split?'拆成两段':'调整与下一段的切点',`<p>从本段开头算起，在第 <input aria-label="切点秒数" type="number" value="${point-r.start}" min="${min-r.start}" max="${max-r.start}" required> 秒切开</p>
      <p>可选 ${min-r.start}–${max-r.start} 秒。切点两侧会重新编排提示词并清空选用状态，历史视频保留。</p>`,'应用切点',d=>{
        const at=r.start+Number(d.querySelector('input').value);
        send(ctx,split?{action:'split',at}:{action:'save',changes:{end:at}});
      });
  }
  function playSequence(ctx){
    const row=ctx.data.rows[pos],v=ctx.root.querySelector('video');
    if(!v||!row?.trim)return;
    const [a,b]=row.trim;
    let done=false;
    const advance=()=>{
      if(done||ctx!==current||!v.isConnected||SELECTED_STEP!==ctx.step||document.getElementById('stage-shelf').hidden)return;
      done=true;v.pause();
      if(ctx.data.rows[pos+1]?.selected){pos++;draw(ctx);playSequence(ctx);}
    };
    v.currentTime=a;
    const check=()=>{if(v.paused||!v.isConnected)return;if(v.currentTime>=b)advance();else requestAnimationFrame(check);};
    v.onended=advance;v.onplay=check;
    v.play().catch(()=>toast('请点击播放继续'));
  }
  async function click(ctx,b){
    const {root,data,phase}=ctx,r=data.rows[pos],next=data.rows[pos+1],d=b.dataset,act=d.do;
    if('filter' in d){
      filterMode=d.filter;draw(ctx);return;
    }
    if('splitAt' in d){
      if(ctx.changed)return toast('请先保存本段修改',true);
      const at=Number(d.splitAt),opening=d.splitImg||'';
      await send(ctx,{action:'split',at,opening});
      pos=Math.min(pos+1,ctx.data.rows.length-1);
      draw(ctx);
      return;
    }
    if('replay' in d){
      const video=root.querySelector('.seq-trial video');
      if(!video)return;
      video.currentTime=Number(d.replay);
      video.scrollIntoView({block:'nearest'});
      return video.play().catch(()=>toast('已定位，请点击播放'));
    }
    if(d.zoom)return modal(nameOf(d.zoom),`<div class="seq-large">${img(d.zoom)}</div>`);
    if(act==='copy'){await navigator.clipboard.writeText(root.querySelector('.seq-prompt').value);return toast('提示词已复制');}
    if(act==='cancel'){draw(ctx);return;}
    if(act==='clean_prompt')return send(ctx,{action:'clean_prompt'});
    if(act==='quick_r2v')return send(ctx,{action:'save',changes:{model:'wan/happywan-prime/reference-to-video'}});
    if(act==='save'){
      if(phase===2){
        const [start,end]=[...root.querySelectorAll('[data-trim]')].map(e=>Number(e.value));
        return send(ctx,{action:'trim',start,end});
      }
      const changes={};
      for(const el of root.querySelectorAll('[data-edit]')){
        const k=el.dataset.edit;
        if(k==='override'){
          if(!el.value.trim())return toast('请输入完整提示词，或撤销修改',true);
          if(el.value!==r.prompt)changes.override=el.value===r.generated?'':el.value;
        }else if(el.value!==r[k]&&el.value!==r.settings?.[k])changes[k]=el.value;
      }
      if(r.selected&&!confirm('修改会清除受影响段落的选用状态，保留视频。继续吗？'))return;
      return send(ctx,{action:'save',changes});
    }
    if(act==='set0'||act==='set1'){
      const f=root.querySelector('[data-trim="'+act[3]+'"]');
      f.value=root.querySelector('video').currentTime.toFixed(3);f.dispatchEvent(new Event('input',{bubbles:true}));return;
    }
    if(ctx.changed)return toast('请先保存本段修改',true);
    if('index' in d){pos=Number(d.index);ctx.preview='';draw(ctx);return;}
    if('preview' in d){ctx.preview=r.takes[+d.preview].rel;draw(ctx);return;}
    if(act==='script_beats')return openManuscript(r?.sections[0]?.id);
    if(act==='character_bible')return Shots.openTrial();
    if(handles(act)||['short_shots','key_storyboard','project_charter'].includes(act))return openStep(act);
    if(act==='rebase')return modal('更新分段','<p>保留旧计划和素材。总时长相同会沿用切点，时长变化时按新场次重排。重新核对提示词、首尾帧和选片后再确认。</p>','更新',()=>send(ctx,{action:'rebase'}));
    if(act==='smart_resegment'){
      const arch=root.querySelector('.seq-archive');if(arch)arch.open=false;
      return modal('智能按场次与奇观重切全片','<p>将打破机械 45 秒等长切块，严格按<b>场次边界与关键奇观锚点</b>切分为 8–22 秒独立叙事段落：</p><ul class="seq-modal-list"><li>自动禁止跨昼夜、跨多日混入同一请求</li><li>自动把段内概念关键帧（如破柱对拳、断翼开海）升格为切点首帧</li><li>≤15 秒的人物近景段自动推荐实测零版权拦截的 HappyWan Prime 多图锁脸路由，全片试拍统一默认最低分辨率（480p）</li><li>历史版本自动备份至 <code>03_segments/versions/</code>，原有试拍视频完整保留</li></ul>','确认智能重切',()=>send(ctx,{action:'smart_resegment'}));
    }
    if(act==='batch_min_res'){
      const arch=root.querySelector('.seq-archive');if(arch)arch.open=false;
      return send(ctx,{action:'batch_settings',resolution:'min'});
    }
    if(act==='batch_1080p'){
      const arch=root.querySelector('.seq-archive');if(arch)arch.open=false;
      return send(ctx,{action:'batch_settings',resolution:'1080p'});
    }
    if(act==='style'){
      const arch=root.querySelector('.seq-archive');if(arch)arch.open=false;
      const curMode=data.audio_mode||'full';
      return modal('全片画风基准与声音策略',`<p>每一段共用的底层画风与人物骨相要求。修改后自动重排整片提示词（历史版本自动备份）。</p>
      <textarea rows="7" aria-label="全片提示词" maxlength="8000">${esc(data.style)}</textarea>
      <div class="seq-audio-modes">
        <b>声音输出策略</b>
        ${Object.entries(AUDIO_LABELS).map(([val,txt])=>`<label><input type="radio" name="audio_mode" value="${val}" ${curMode===val?'checked':''}> <span>${esc(txt)}</span></label>`).join('')}
      </div>`,'保存并更新全片',d=>send(ctx,{
        action:'style',
        style:d.querySelector('textarea').value,
        audio_mode:d.querySelector('input[name="audio_mode"]:checked')?.value||curMode
      }));
    }
    if(act==='package'){
      root.querySelector('.seq-archive').open=false;
      const jobs=data.rows.map((x,i)=>({
        id:key(i),title:x.title,range:[x.start,x.end],model:x.model,sections:x.sections,visual_guides:x.refs,concept_frames:x.concept_frames||[],
        incoming:x.incoming,landing:x.landing,selected:x.selected,trim:x.trim,lint:x.lint,
        payload_local:{...x.settings,prompt:x.prompt}
      }));
      download(ACTIVE_SLUG+'-sequences.json',{project:ACTIVE_SLUG,script:data.script,art:data.art,
        audio_mode:data.audio_mode,revision:data.info.revision,approved:data.info.approved,duration:data.info.duration,jobs});
      return;
    }
    if(act==='rename')return modal('段落名称',`<input class="seq-rename" aria-label="段落名称" value="${esc(r.title)}" maxlength="120" required>`,'保存',d=>send(ctx,{action:'save',changes:{title:d.querySelector('input').value}}));
    if(act==='refs')return selectRefs(ctx,r);
    if(act==='split'||act==='move')return changePoint(ctx,r,next,act==='split');
    if(act==='merge')return modal('合并相邻段落',`<p>合并为 ${next.end-r.start} 秒，保留两段的候选，重新编排提示词。</p>`,'合并',()=>send(ctx,{action:'merge'}));
    if(act==='confirm'){
      const yes=await send(ctx,{action:'confirm',step:ctx.step,rel:ctx.delivery||data.renders[0]});
      if(yes&&ctx===current&&phase<3)openStep(steps[phase+1]);return;
    }
    if(act==='linked'){
      const [opening,closing]=ctx.linked;
      ctx.linked=null;
      return send(ctx,{action:'save',changes:{opening,...(closing?{closing}:{})}});
    }
    if(act==='opening'||act==='closing'||act==='take'||act==='delivery'){
      const video=['take','delivery'].includes(act);
      const here=pos;
      return Library.open(video?'video':'image',null,entry=>{
        if(current!==ctx||pos!==here)return;
        const rel=entry.m.rel_proj;
        if(act==='delivery'){ctx.delivery=rel;draw(ctx);}
        else send(ctx,video?{action:'take',rel}:{action:'save',changes:{[act]:rel}});
      },[],!video,{keepStage:true,full:true});
    }
    if(act?.startsWith('clear-'))return send(ctx,{action:'save',changes:{[act.slice(6)]:''}});
    if(act==='match'){
      const ending=data.rows[pos-1]?.closing;
      if(ending)return send(ctx,{action:'save',changes:{opening:ending}});
      return;
    }
    if(act==='select'){
      const rel=currentTake(ctx,r).rel;
      return send(ctx,{action:'select',rel:r.selected===rel?'':rel});
    }
    if(act==='reset')return send(ctx,{action:'save',changes:{override:''}});
    if(act==='export')return send(ctx,{action:'export'});
    if(act==='render'){
      const status=root.querySelector('.seq-status');
      ctx.busy=true; root.inert=true; status.textContent='合成中，请保留本页…';
      try{
        const res=await api(projectPath(),'POST',{action:'render',token:data.info.token});
        if(current!==ctx)return;
        ctx.delivery=res.rel;
        draw(ctx);
        toast('已生成本地合成版，核对后可定版');
      }finally{
        status.textContent='待确认';root.inert=false;ctx.busy=false;
      }
      return;
    }
    if(act==='play')return playSequence(ctx);
    if(act==='edl'){
      let at=0;
      const cuts=data.rows.map(row=>{
        const [start,end]=row.trim;
        const cut={title:row.title,rel:row.selected,start,end,at,script_start:row.start,script_end:row.end};
        at=Number((at+end-start).toFixed(3));return cut;
      });
      download(ACTIVE_SLUG+'-cut.json',{revision:data.info.revision,duration:at,cuts});
    }
  }
  return {handles,mount,dirty,canLeave,restore,address,fromCanvas};
})();
