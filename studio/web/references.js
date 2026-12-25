/* Step 01 and the compact reference strip shared by later production steps. */
const References = (() => {
  const dialog = document.getElementById('ref-dialog');
  const focuses = ['整体氛围','人物造型','场景空间','光影色彩','材质细节','镜头构图','动作特效','其他'];
  const media = rel => Library.media().find(m=>m.kind==='image' && m.rel_proj===rel);
  const url = m => '/media/'+m.rel_root.split('/').map(encodeURIComponent).join('/')+'?t='+m.mtime;
  const name = m => PROJECT.canvas.graph?.nodes.find(n=>n.rel===m.rel_proj)?.title ||
    PROJECT.provenance?.sources?.[m.rel_proj]?.title || prettyAssetName(m).replace(/ [0-9a-f]{20}$/, '');
  const index = rel => rel ? PROJECT.art_direction?.references.findIndex(r=>r.rel_proj===rel) ?? -1 : -1;
  function badge(rel) {
    const i=index(rel);
    if(i<0)return '';
    return `<button data-art-badge class="${i?'':'lead'}" title="在画布中更换主参考图">${PROJECT.art_direction.confirmed?'✓ ':'待确认 '}${i?'美术参考':'主参考图'}</button>`;
  }
  const locked = () => PROJECT.stages[0].state.locked;
  const current = () => PROJECT.art_direction?.confirmed ? PROJECT.art_direction :
    {references:[],direction:'',confirmed:false};
  const isStyle=rel=>!!rel && current().references.some(r=>r.rel_proj===rel);
  function flag(art) {
    return art.confirmed?`<span class="pill pill-approved">已确认 · ${art.references.length} 张</span>`:
      '<span class="pill pill-pending">待画布确认</span>';
  }
  function board() {
    const art=current();
    const cast=PROJECT.screen_tests?.book?.casting;
    const gallery=cast&&Sources.collection(cast.collection);
    const extra=Object.values(PROJECT.provenance?.sources||{}).filter(r=>r.collection_title&&r.board_order&&r.collection?.startsWith('art_explorations/')&&r.collection!==cast?.collection);
    const batch=extra.map(r=>Sources.collection(r.collection,r.collection_title)).filter(Boolean).sort((a,b)=>b.id.localeCompare(a.id,undefined,{numeric:true}))[0];
    const count=batch&&extra.filter(r=>Sources.collection(r.collection)?.id===batch.id).length;
    return `<section id="art-board" class="art-board" aria-label="已确认的美术参考">
      <div class="card-head"><div class="art-title"><h2>画布美术参考</h2>${flag(art)}</div>
        ${art.confirmed?'<button class="ref-action" data-art-prompt>阅读创作总述 ↗</button>':'<button class="ref-action" data-art-canvas>返回画布 ↗</button>'}
      </div>
      ${batch?`<div class="ref-actions"><span>${esc(batch.name)}　${count} 张候选</span><a class="ref-action" target="_blank" rel="noopener" href="${esc(batch.link)}">查看美术图集 ↗</a></div>`:''}
      ${gallery?`<div class="ref-actions"><span>补充选角 · ${esc(cast.name)}　${cast.candidates.length} 张候选</span>
        <a class="ref-action" target="_blank" rel="noopener" href="${esc(gallery.link)}">查看选角图集 ↗</a></div>`:''}
      ${art.references.length?'':'<p>在画布框选图片，点击「确认美术参考」。确认后会在这里显示。</p>'}
      <div class="ref-grid">${art.references.map((r,i)=>{
        const m=media(r.rel_proj);
        return `<article class="ref-card">
          <button class="ref-thumb" data-zoom-ref="${i}" ${m?'':'disabled'}>
            ${m?`<img src="${esc(url(m))}" alt="${esc(name(m))}">`:'图片缺失'}
            <span class="ref-number">${i?esc(r.focus||'参考图'):'主参考图'}</span>
          </button>
          <div class="ref-meta"><div class="reference-name"><b>${esc(m?name(m):r.rel_proj)}</b>
            <button class="ref-action" data-where="${esc(r.rel_proj)}">画布定位 ↗</button></div>
            ${esc(r.note)}</div></article>`;
      }).join('')}</div>
      ${art.confirmed?`<div class="art-prompt">
        <div class="card-head"><label for="ed-art-prompt">创作总述 · Prompt</label>
          <span><button class="ref-action" data-copy-el="ed-art-prompt">复制全文</button>
          ${locked()?'':'<button class="btn btn-subtle" data-save-art>保存 Prompt</button>'}</span>
        </div>
        <textarea id="ed-art-prompt" rows="15" maxlength="${PROJECT.art_direction_limit}" placeholder="写下全片的画风、人物、空间、光色和动作要求…">${esc(art.direction)}</textarea>
        <small class="mono-dim" data-brief-length></small>
      </div>`:''}
    </section>`;
  }
  function strip(step) {
    if (['project_charter','voice_premix','audio_mastering'].includes(step.id)) return '';
    const art=current();
    return `<aside class="ref-strip" aria-label="美术参考对照">
      <div class="ref-mini">${art.references.slice(0,3).map((r,i)=>{
        const m=media(r.rel_proj);
        return m ? `<button data-zoom-ref="${i}" title="${esc(r.focus)}"><img src="${esc(url(m))}" alt="${esc(r.focus)}"></button>` : '';
      }).join('')}</div>
      <div class="ref-strip-text"><strong>美术参考</strong> ${flag(art)}
      <div>${esc(art.direction || PROJECT.charter.style_route)}</div></div>
      <button class="btn btn-subtle" data-go-art>${art.references.length?'查看参考板':'去选图'} →</button>
    </aside>`;
  }
  function showDialog(title,html,footer='') {
    dialog.innerHTML=`<div class="modal-head"><h3 id="ref-dialog-title">${esc(title)}</h3><button id="ref-close" class="icon-btn" aria-label="关闭">×</button></div>
      <div class="ref-dialog-body">${html}</div>${footer?`<div class="ref-dialog-foot">${footer}</div>`:''}`;
    dialog.querySelector('#ref-close').onclick=()=>dialog.close();
    if (!dialog.open) dialog.showModal();
  }
  function fromNodes(nodes) {
    const picked=new Map();
    for(const n of nodes) {
      if(n.kind!=='image'||!n.rel||picked.has(n.rel)||!media(n.rel))continue;
      const existing=PROJECT.art_direction?.references.find(r=>r.rel_proj===n.rel);
      const focus=Object.entries({'人物':'人物造型','场景':'场景空间','色彩':'光影色彩','打斗':'动作特效','道具':'材质细节'})
        .find(([key])=>n.rel.includes(key))?.[1]||'整体氛围';
      picked.set(n.rel,existing||{rel_proj:n.rel,focus,note:(n.text||'').slice(0,500)});
    }
    return [...picked.values()];
  }
  function confirmCanvas(nodes) {
    const slug=ACTIVE_SLUG, picked=fromNodes(nodes);
    if(!picked.length)return toast('请选择有图片的节点',true);
    if(locked()) {
      openStep('project_charter');
      return toast('美术参考已锁定，请先点击「解锁编辑」',true);
    }
    const art=PROJECT.art_direction||{revision:0,references:[],direction:''};
    const others=art.references.filter(r=>!picked.some(p=>p.rel_proj===r.rel_proj));
    const list=[...picked,...others];
    let lead=picked.length===1?picked[0]:picked.find(r=>r.rel_proj===art.references[0]?.rel_proj)||picked[0];
    showDialog('确认美术参考',`
      <div class="pick-settings"><span>已选 ${picked.length} 张图片，点图设置主参考。</span>
        ${others.length?`<label><input type="checkbox" id="keep-others" checked> 保留其余 ${others.length} 张原参考</label>`:''}
      </div>
      <div class="pick-grid">${list.map((r,i)=>{
        const m=media(r.rel_proj);
        return `<article><button data-lead="${i}" type="button"><span>${i>=picked.length?'原参考':'本次选中'}</span>
          ${m?`<img src="${esc(url(m))}" alt="">`:''}<b>${esc(m?name(m):'图片缺失')}</b></button>
          <select aria-label="参考用途 ${i+1}">${focuses.map(f=>`<option ${f===r.focus?'selected':''}>${f}</option>`).join('')}</select>
          <textarea rows="2" maxlength="500" aria-label="参考说明 ${i+1}" placeholder="借鉴哪些细节？">${esc(r.note)}</textarea></article>`;
      }).join('')}</div>`,
      '<span id="pick-summary" role="status"></span><button class="btn btn-subtle" id="pick-cancel">取消</button><button class="btn btn-primary" id="pick-commit">确认并同步</button>');
    const keep=dialog.querySelector('#keep-others'),msg=dialog.querySelector('#pick-summary');
    const commit=dialog.querySelector('#pick-commit'),close=dialog.querySelector('#pick-cancel');
    const items=()=>keep?.checked?list:picked;
    function preview(){
      if(!items().includes(lead))lead=picked[0];
      dialog.querySelectorAll('[data-lead]').forEach((el,i)=>{
        el.parentElement.hidden=i>=items().length;
        el.setAttribute('aria-pressed',String(list[i]===lead));
        el.querySelector('span').textContent=list[i]===lead?'✓ 主参考图':i>=picked.length?'原参考':'本次选中';
      });
      msg.textContent=`本次确认 ${items().length} 张`+(keep&&!keep.checked?'，其余只移出参考板，保留原文件和节点':'，可在剧本页查看画风建议，不会绑定场次');
    }
    if(keep)keep.onchange=preview;
    dialog.querySelectorAll('[data-lead]').forEach((el,i)=>el.onclick=()=>{lead=list[i];preview();});
    close.onclick=()=>dialog.close();preview();
    commit.onclick=async()=>{
      const references=[lead,...items().filter(r=>r!==lead)].map(r=>{
        const box=dialog.querySelectorAll('.pick-grid article')[list.indexOf(r)];
        return {rel_proj:r.rel_proj,focus:box.querySelector('select').value,note:box.querySelector('textarea').value};
      });
      const direction=art.direction || [
        PROJECT.charter.premise && '【故事梗概】\n'+PROJECT.charter.premise,
        PROJECT.charter.style_route && '【美学路线】\n'+PROJECT.charter.style_route,
        '【美术参考】\n'+references.map(r=>r.focus+' · '+(r.note||name(media(r.rel_proj)))).join('\n'),
        PROJECT.preset.iron_rules?.length && '【工艺要求】\n'+PROJECT.preset.iron_rules.join('\n')
      ].filter(Boolean).join('\n\n').slice(0,PROJECT.art_direction_limit);
      commit.disabled=true;
      try {
        const res=await api('/api/v5/projects/'+slug+'/steps/project_charter','POST',{
          preserve_cursor:true,status:'approved',art_direction:{revision:art.revision,references,direction,confirmed:true}
        });

        if(slug!==ACTIVE_SLUG)return;
        PROJECT=res.project;PROJECTS=res.projects;
        if(dialog.contains(commit))dialog.close();
        renderAll();Shots.syncArt();
        toast(`已确认 ${references.length} 张美术参考，主图为 ${name(media(lead.rel_proj))}`);
      } catch(e){msg.textContent=e.message;commit.disabled=false;}
    };
  }
  dialog.onclick=e=>{ if (e.target===dialog) dialog.close(); };
  dialog.onclose=()=>{dialog.innerHTML='';dialog.onkeydown=null;};
  function zoom(i) {
    const refs=current().references, r=refs[i], m=media(r.rel_proj);
    const pair=i!==0 && media(refs[0].rel_proj);
    const figure=(img,label)=>`<figure><img src="${esc(url(img))}" alt="${esc(name(img))}"><figcaption>${esc(label)}</figcaption></figure>`;
    showDialog(`${i+1} / ${refs.length}　${r.focus} · ${m?name(m):'图片缺失'}`,
      `<div class="ref-compare">${pair?figure(pair,'主参考 · '+(refs[0].note||refs[0].focus)):''}${m?figure(m,r.note||r.focus):'图片缺失'}</div>`,
      `<button class="btn btn-subtle" id="ref-back" ${i?'':'disabled'}>← 上一张</button>
       ${pair?'<button class="btn" id="ref-pair">单张查看</button>':''}
       <button class="btn btn-subtle" id="ref-forward" ${i+1<refs.length?'':'disabled'}>下一张 →</button>`);
    const prev=dialog.querySelector('#ref-back'),next=dialog.querySelector('#ref-forward');
    prev.onclick=()=>zoom(i-1); next.onclick=()=>zoom(i+1);
    if (pair) dialog.querySelector('#ref-pair').onclick=e=>{
      const single=dialog.querySelector('figure').classList.toggle('hidden');
      e.currentTarget.textContent=single?'对照主图':'单张查看';
    };
    dialog.onkeydown=e=>{if(e.key==='ArrowLeft')prev.click();if(e.key==='ArrowRight')next.click();};
  }
  // The reader and editable prompt share one text, including any unsaved edits.
  function readBrief(editor,at='') {
    if(!editor)return;
    const refs=current().references.map(r=>({...r,m:media(r.rel_proj)})).filter(r=>r.m);
    const lines=editor.value.trim().split(/\n+/);
    const named=lines[0].startsWith('《');
    const marks=[];
    const copy=lines.map((line,i)=>{
      if(/^【.+】$/.test(line))return `<h3>${esc(line.slice(1,-1))}</h3>`;
      if(!i&&named)return `<h2>${esc(line)}</h2>`;
      const beat=line.match(/^(\d+′\d+″—\d+′\d+″)　(.+)$/);
      if(beat){
        const time=beat[1].split('″')[0].replace('′',':');
        marks.push({time,title:beat[2].split('。')[0].slice(0,28)});
        return `<p class="brief-beat"><b>${esc(beat[1])}</b>${esc(beat[2])}</p>`;
      }
      return `<p class="${i===1&&named?'brief-lead':''}">${esc(line)}</p>`;
    }).join('');
    showDialog('创作总述',`<div class="brief-reader">
      <article>${copy}</article>
      ${refs.length?`<aside><figure></figure><div class="brief-thumbs">
        ${refs.map(({m},i)=>`<button aria-label="${esc(name(m))}" data-index="${i}"><img src="${esc(url(m))}" alt=""></button>`).join('')}
      </div></aside>`:''}</div>`,
      `<span>${editor.value.length} 字</span>
       ${marks.length?`<select aria-label="跳至段落" class="brief-jump">
         <option value="" disabled selected>跳至段落</option><option value="top">全文开头</option>
         ${marks.map(m=>`<option value="${m.time}">${m.time}　${esc(m.title)}</option>`).join('')}
       </select>`:''}
       <button class="btn btn-subtle" data-edit-brief>${locked()?'回到参考板':'回到编辑'}</button>`);
    const buttons=dialog.querySelectorAll('.brief-thumbs button');
    function select(i) {
      const r=refs[i];
      dialog.querySelector('figure').innerHTML=`<a href="${esc(url(r.m))}" target="_blank" rel="noopener" title="查看原图">
        <img src="${esc(url(r.m))}" alt="${esc(name(r.m))}"></a>
        <figcaption><b>${esc(name(r.m))}</b>${esc(r.note)}</figcaption>`;
      buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
    }
    buttons.forEach((b,i)=>b.onclick=()=>select(i));
    if(refs.length)select(0);
    const jump=dialog.querySelector('.brief-jump');
    if(jump){
      const body=dialog.querySelector('.ref-dialog-body');
      const beats=dialog.querySelectorAll('.brief-beat');
      function go(time){
        const target=beats[marks.findIndex(m=>m.time===time)];
        if(!target){body.scrollTop=0;return;}
        body.scrollTop+=target.getBoundingClientRect().top-body.getBoundingClientRect().top-24;
      }
      jump.onchange=()=>{go(jump.value);jump.value='';};
      if(at)go(at);
    }
    dialog.querySelector('[data-edit-brief]').onclick=()=>{
      dialog.close();editor.scrollIntoView({block:'center'});if(!locked())editor.focus({preventScroll:true});
    };
  }
  function bind(main) {
    const editor=main.querySelector('#ed-art-prompt');
    if(editor){
      const counter=main.querySelector('[data-brief-length]');
      const count=()=>{counter.textContent=editor.value.length+' / '+editor.maxLength+' 字';};
      editor.addEventListener('input',count);
      count();
    }
    main.querySelectorAll('[data-where]').forEach(b=>b.onclick=()=>Pipeline.locateReference(b.dataset.where));
    main.querySelectorAll('[data-zoom-ref]').forEach(b=>b.onclick=()=>zoom(+b.dataset.zoomRef));
    main.querySelectorAll('[data-art-prompt]').forEach(b=>b.onclick=()=>readBrief(main.querySelector('#ed-art-prompt')));
    main.querySelectorAll('[data-art-canvas]').forEach(b=>b.onclick=()=>Pipeline.close());
    main.querySelectorAll('[data-go-art]').forEach(b=>b.onclick=()=>openStep('project_charter'));
  }
  return {current,isStyle,media,url,board,strip,bind,locked,index,badge,confirmCanvas,readBrief};
})();
