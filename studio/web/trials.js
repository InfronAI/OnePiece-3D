/* A take is an immutable generation record. Prompt drafts are scoped to a
   screenplay revision and never stand in for the inputs of a past take. */
const TrialDesk=(()=>{
  const queue=()=>PROJECT.screen_tests;
  const book=()=>queue().book?.scenes||{};
  const casting=()=>queue().book?.casting;
  function castingGroup(){
    const c=casting();
    return c&&Sources.collection(c.collection,c.name);
  }
  // Only a single saved choice can supply this role. Keep a multi-pick as a shortlist.
  let choices={};
  function castingState(){
    const c=casting(),ids=choices.project===PROJECT&&choices.collection===c?.collection?choices.ids:null;
    if(!ids)return {note:'正在读取初选'};
    if(choices.error)return {note:'未能读取初选'};
    if(!ids.length)return {note:'待选'};
    if(ids.length!==1)return {note:'初选 '+ids.length+' 张 · 待定'};
    const actor=c.candidates.find(x=>x.code===ids[0]);
    if(!actor||!Library.find(actor.rel))return {note:'候选图已移除'};
    return {actor,note:'初选 '+actor.code};
  }
  function draftPart(part){
    if(!part?.casting||!castingGroup())return part;
    const {actor}=castingState();
    if(!actor)return part;
    const inputs=[...part.inputs,{rel:actor.rel,caption:actor.title,role:casting().role}];
    const replace=text=>text.replaceAll(casting().default_look,actor.look);
    const lines=replace(part.seedance.prompt).split('\n');
    const last=lines.findLastIndex(line=>line.startsWith('@Image'));
    lines.splice(last+1,0,`@Image${inputs.length} ${actor.title}。${casting().role}`);
    return {...part,inputs,seedance:{...part.seedance,
      prompt:lines.join('\n')},
      kling:{...part.kling,multi_prompt:part.kling.multi_prompt.map(m=>({...m,prompt:replace(m.prompt)}))}};
  }
  const media=path=>'/media/'+PROJECT.rel_dir+'/'+path.split('/').map(encodeURIComponent).join('/');
  const url=path=>esc(media(path));
  const stages={queued:'排队中',submitting:'提交中',rendering:'生成中',failed:'失败',ready:'候选'};
  const kling4=r=>r?.model==='kling/kling-4.0/image-to-video';
  const label=r=>r?.model_label||(r?.mode==='local'?'本地试剪':kling4(r)?'可灵 4.0':r?.mode==='kling'?'可灵 3.0':r?.mode==='seedance'?'Seedance 2.5':r?.model||'拍摄稿');
  const state=r=>!r?'待试拍':r.selected?'已选用':stages[r.status]||r.status;
  const json=data=>JSON.stringify(data,null,2);
  const api={seedance:'https://media.onerouter.pro/v1/videos/generations',kling:'https://queue.fal.run/fal-ai/kling-video/v3/standard/text-to-video'};
  const model={seedance:'bytedance/seedance-2.5/reference-to-video',kling:'fal-ai/kling-video/v3/standard/text-to-video'};
  // Offline shot plans have no submission control. Keep them independent of take history.
  const offline=()=>queue().book?.format==='trial-plan-1';
  const samples=p=>queue().takes.filter(t=>t.plan_batch===queue().book.batch&&t.segment_id===p.id&&t.status==='ready');
  function reviewLink(t){
    if(!t?.review_rel||!/^screen_tests\/[\w-]+\/index\.html$/.test(t.review_rel))return '';
    const hash=t.segment_id?'#'+encodeURIComponent(t.segment_id):'';
    return `<a class="btn btn-subtle" target="_blank" rel="noopener" href="${url(t.review_rel)}${hash}">${hash?'左右对比':'▶ 连看样片'} ↗</a>`;
  }
  function planRow(f,s){
    const p=f.plan;
    return `<button data-file="${esc(f.id)}" data-type="draft" aria-current="${f.id===s.id}" aria-label="${esc(p.id+' '+p.title)}">
      <span class="td-thumb"><img alt="" loading="lazy" src="${url(p.boards[0].rel)}"><i>${esc(p.seconds)}s</i></span>
      <span class="td-info"><small>${esc(p.id)} · ${esc(f.draft.title)}</small><b>${esc(p.title)}</b><small>${esc(p.timecode)}</small></span></button>`;
  }
  function plannedPanel(f,s){
    const book=queue().book,p=f.plan,model=book.models[s.tab],r=p.profiles[s.tab],payload=r.payload;
    const entries=Object.entries(book.models);
    const frames=entries.slice(0,3).map(([k,v])=>`<button data-profile="${esc(k)}" aria-pressed="${s.tab===k}">${esc(v.label)}</button>`).join('');
    const more=entries.slice(3);
    const picker=more.length?`<select aria-label="更多试拍模型" data-models class="${more.some(([k])=>k===s.tab)?'is-on':''}">
      <option disabled value="" ${more.some(([k])=>k===s.tab)?'':'selected'}>更多模型 · ${more.length}</option>
      ${more.map(([k,v])=>`<option value="${esc(k)}" ${s.tab===k?'selected':''}>${esc(v.label)}</option>`).join('')}
    </select>`:'';
    const docs=/^https:\/\/(?:api\.infron\.ai|fal\.ai)\//.test(model.docs)?`<a target="_blank" rel="noopener" href="${esc(model.docs)}">接口文档 ↗</a>`:'';
    return `<nav class="td-tabs" aria-label="试拍模型">${frames}${picker}</nav><div class="td-scroll">
      <div class="td-line"><strong>${esc(model.mode)}</strong>${docs}</div>
      ${facts([['平台',model.platform],['请求',r.request_seconds+' 秒'],['成片取用',p.seconds+' 秒'],['分辨率',payload.resolution||(s.tab==='hailuo'?'768p':null)],
        ['画幅',payload.aspect_ratio||'随首帧'],['音频',r.sound_mode],['种子',payload.seed]])}
      ${r.trim_tail?`<small class="td-trim">结尾留 ${esc(r.trim_tail)} 秒剪辑余量，前 ${esc(p.seconds)} 秒按剧本走。</small>`:''}
      <details class="td-raw"><summary>完整请求参数 · ${esc(model.label)}</summary>
        <p>POST ${esc(model.endpoint)}</p><p>${esc(model.model)}</p>
        <small>${esc(model.description)} 模板标注图片位置，实际输入见各版记录。</small>
        <button data-copy-trial="payload">复制请求模板</button><pre>${esc(json(payload))}</pre>
        <h4>本地图片映射</h4>${r.inputs.map(x=>`<p>${esc(x.slot)}　${esc(x.rel)}</p>`).join('')}
      </details>
      <div class="td-line"><h4>提示词</h4><button data-copy-trial="prompt">复制提示词</button></div>
      <pre class="td-prompt">${esc(payload.prompt)}</pre>
      ${p.post.length?`<small>后期叠字　${esc(p.post.join(' · '))}</small>`:''}
    </div>`;
  }
  function plannedScreen(f,s){
    const p=f.plan,b=queue().book,r=p.profiles[s.tab],takes=samples(p);
    const conflicts=b.production_key!==PROJECT.screenplay?.production_key||b.art_revision!==PROJECT.art_direction?.revision||
      p.boards.some(x=>!PROJECT.storyboard?.frames[x.rel]||PROJECT.storyboard.frames[x.rel].stale||PROJECT.storyboard.frames[x.rel].scene!==f.scene);
    const beats=p.boards.map((x,i)=>`<button data-still="${esc(x.rel)}" title="${esc(x.caption)} · 查看原始分镜">
      <img src="${url(x.rel)}" alt="${esc(x.caption)}"><small>${String(x.number).padStart(3,'0')}　+${esc(p.beats[i].offset)}s</small><b>${esc(x.caption)}</b></button>`).join('');
    return `${conflicts?'<p class="td-warning">当前剧本、参考或分镜已变化。这里保留本版快照，请重新核对。</p>':''}
      ${takes.length?`<div class="td-links"><strong>播放</strong>${reviewLink(takes.find(t=>t.review_rel))}${takes.map(t=>`<button class="btn btn-subtle" data-file="${esc(t.id)}">${esc(label(t))} · ${esc(t.seconds)}s</button>`).join('')}</div>`:''}
      <div class="td-line"><strong>本段剧情 · ${p.boards.length} 格</strong><button data-do="board">定位分镜 ↗</button></div>
      <div class="td-sequence">${beats}</div>
      <h4>表演与运镜</h4><p>${esc(p.camera)}</p>
      <div class="td-line"><strong>${esc(b.models[s.tab].label)} · 拟输入 ${r.inputs.length} 张</strong><small>按参数顺序</small></div>
      <div class="td-images"><div><div>${r.inputs.map(x=>figure(x.rel,x.tag+' · '+x.caption,x.role)).join('')}</div></div></div>
      <details class="td-text"><summary>本段剧本原文 · ${esc(p.timecode)}</summary>
        ${p.beats.map(x=>`<small>+${esc(x.offset)} 秒　${esc(x.lens)}</small><p>${esc(x.text)}</p>`).join('')}
        <details><summary>展开本场全文</summary><p>${esc(f.draft.original_body)}</p></details></details>
      <h4>声音与对白</h4><p>${esc(p.sound)}</p>
      ${p.zh.length?p.zh.map((v,i)=>`<p>${esc(v)}<br><small>${esc(p.ja[i])}</small></p>`).join(''):'<small>本段没有对白</small>'}
    `;
  }
  function plannedDesk(f,s,list){
    const b=queue().book,p=f.plan;
    if(!Object.hasOwn(p.profiles,s.tab))s.tab='seedance';
    const items=list.filter(x=>x.plan),i=items.indexOf(f),ready=samples(p).filter(t=>t.mode!=='local');
    return `<section class="trial-space td-desk td-offline">
      <aside><div class="td-head"><strong>${PROJECT.short_shots?.count?'旧版试拍':'试拍'} ${String(b.edition).padStart(2,'0')} · ${b.segments} 段</strong><small>${Object.keys(b.models).length} 种模型</small></div>
      ${ShortShots.trialLink()}<label class="td-search"><input type="search" aria-label="搜索试拍档案" placeholder="搜场次、动作、台词或格号"></label>
      <nav class="td-files" aria-label="试拍档案">${list.map(x=>fileRow(x,s)).join('')}</nav><small class="td-none" hidden>没有匹配的档案</small></aside>
      <section class="td-main">
        <header class="td-head"><div><h2>${esc(p.id)}　${esc(p.title)} <span>${ready.length?'云端样片 '+ready.length+' 版':'云端未提交'}</span></h2>
          <small>剧本 V${String(b.revision).padStart(2,'0')}　${esc(p.timecode)}　${esc(p.heading)}</small></div>
          <div class="td-links">
            <button data-skip="-1" ${i===0?'disabled':''}>← 上一段</button><small>${i+1} / ${items.length}</small>
            <button data-skip="1" ${i===items.length-1?'disabled':''}>下一段 →</button>
            <a href="/script.html?project=${encodeURIComponent(ACTIVE_SLUG)}#${encodeURIComponent(f.scene)}" target="_blank" rel="noopener">剧本 ↗</a>
            <a href="${url('screen_tests/prompts.json')}" download="${esc(b.batch)}.json">下载全部配置 ↓</a>
          </div></header>
        <div class="td-columns"><div class="td-screen">${plannedScreen(f,s)}</div><section class="td-panel">${plannedPanel(f,s)}</section></div>
      </section></section>`;
  }
  function files(nodes){
    const records=[], ids=new Set([...nodes.map(x=>x.id),...queue().takes.map(t=>t.shot_id),...Object.keys(book())]);
    for(const scene of ids){
      const draft=book()[scene],n=nodes.find(x=>x.id===scene);
      const versions=queue().takes.filter(t=>t.shot_id===scene).sort((a,b)=>b.version-a.version);
      if(offline()){
        const pending=new Set(versions);
        for(const plan of draft?.parts||[]){
          records.push({id:'draft-'+plan.id,scene,draft,n,plan});
          for(const take of versions)if(take.plan_batch===queue().book.batch&&take.segment_id===plan.id){
            records.push({id:take.id,scene,take,n,count:versions.length});
            pending.delete(take);
          }
        }
        for(const take of pending)records.push({id:take.id,scene,take,n,count:versions.length});
        continue;
      }
      for(const take of versions)records.push({id:take.id,scene,take,draft,n,count:versions.length});
      if(!versions.length&&draft?.parts?.length)records.push({id:'draft-'+scene,scene,draft,n});
    }
    return records;
  }
  function name(f){
    const title=f.take?.title||f.draft?.title||f.n?.short_title||f.scene;
    return title.startsWith(f.scene+' · ')?title.slice(f.scene.length+3):title;
  }
  function fileRow(f,s){
    if(f.plan)return planRow(f,s);
    const t=f.take, active=f.id===s.id;
    const thumb=t?.poster_rel?`<img alt="" loading="lazy" src="${url(t.poster_rel)}">`:
      t?.rel_proj?`<video muted preload="metadata" src="${url(t.rel_proj)}#t=0.1"></video>`:'<span class="td-paper">稿</span>';
    return `<button data-file="${esc(f.id)}" data-type="${t?'take':'draft'}" aria-current="${active}" aria-label="${esc([f.scene,name(f),t?'V'+t.version:'',state(t)].filter(Boolean).join(' '))}">
      <span class="td-thumb" ${t?.status==='ready'?'title="点击缩略图查看生成详情"':''}>${thumb}<i>${esc(t?.seconds??f.draft?.parts[0]?.seconds)}s</i></span>
      <span class="td-info"><small>${esc(f.scene)}${t?' · V'+esc(t.version):''}　${esc(state(t))}</small><b>${esc(name(f))}</b>
      <small>${t?esc(label(t)):'Seedance / 可灵'}</small></span></button>`;
  }
  function facts(pairs){
    return `<dl class="td-facts">${pairs.filter(([k,v])=>v!=null&&v!=='').map(([k,v])=>`<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>`;
  }
  function figure(rel,text,role=''){
    if(!rel)return '';
    return `<button data-still="${esc(rel)}" title="${esc(role||text)} · 查看来源与参数"><img loading="lazy" alt="" src="${url(rel)}"><span>${esc(text)}</span></button>`;
  }
  function plannedImages(part,tab){
    if(tab!=='kling')return part.inputs;
    if(!kling4(part.kling))return [];
    return part.klingInputs||part.inputs.slice(0,1);
  }
  function plan(f,s){
    const d=f.draft,group=castingGroup();
    if(!d?.design)return '';
    const part=d.parts[s.part]||d.parts[0],slot=part.casting,{actor,note}=slot?castingState():{};
    const images=plannedImages(part,s.tab);
    if(s.tab==='script'&&d.scene_boards?.length){
      const group=(title,list)=>`<div class="td-images"><div><h4>${title}</h4><div>${list.map(x=>figure(x.rel,x.caption,x.role)).join('')}</div></div></div>`;
      return `<section class="td-cast">${group('本场分镜 · '+d.scene_boards.length+' 格',d.scene_boards)}
        ${d.scene_refs?.length?group('造型与环境 · 仅供美术对照',d.scene_refs):''}
        <small>${esc(d.design)}</small></section>`;
    }
    return `<section class="td-cast"><div class="td-line"><h4>${!images.length?'造型与剧情对照 · 仅发送文字':'镜头稿 · 参考图'}</h4>
      ${slot&&group?`<a href="${esc(group.link)}" target="_blank" rel="noopener">${esc(casting().name)} · ${esc(note)}　筛选 ↗</a>`:''}</div>
      <div class="td-images"><div><div>${(images.length?images:part.inputs).map(x=>figure(x.rel,x.caption,x.role)).join('')}
      ${actor?figure(actor.rel,actor.title,casting().role):''}</div></div></div>
      <small>${esc(d.design)}</small></section>`;
  }
  function pictures(input,outputs=[]){
    return `<div class="td-images"><div><h4>输入参考图 · ${input.length}</h4><div>${input.map((r,i)=>figure(r.rel,(i+1)+'　'+r.caption,r.role)).join('')||'<small>没有输入图片</small>'}</div></div>
      ${outputs.length?`<div><h4>视频输出帧</h4><div>${outputs.map((path,i)=>figure(path,i?'尾帧':'首帧')).join('')}</div></div>`:''}
    </div>`;
  }
  function takeMedia(f){
    const r=f.take;
    if(!r) return `<div class="td-plan"><small>待试拍　/　剧本 V${esc(queue().book.revision)}</small><h3>${esc(f.draft.parts[0].title)}</h3>
      <p>${esc(f.draft.parts[0].goal)}</p>${pictures(f.draft.parts[0].inputs)}<h4>场次原文　${esc(f.draft.timecode)}</h4>
      <p>${esc(f.draft.source)}</p><p>${esc(f.draft.dialogue)}</p></div>`;
    const ins=r.input_map||(r.inputs||[r.first,r.last]).filter(Boolean).map((rel,i)=>({rel,caption:PROJECT.provenance?.sources?.[rel]?.title||Sources.entry(rel)?.title||
        (r.mode==='seedance'?rel.split('/').pop().replace(/\.jpg$/,''):(i?'指定尾帧':'指定首帧'))}));
    const actions=`<div class="td-links">${r.status==='ready'?`<a target="_blank" rel="noopener" href="${url(r.rel_proj)}">原片 ↗</a>
      <button data-do="source">生成详情</button><button data-place="${esc(r.rel_proj)}">放到画布</button>
      ${f.count>1?'<button data-do="compare">版本对照</button>':''}<button class="btn btn-subtle" data-do="select">${r.selected?'取消选用':'选用此版'}</button>`:
      r.status==='queued'?'<button class="btn btn-subtle" data-do="refresh">刷新结果</button>':''}</div>`;
    return `${r.status==='ready'?`<video class="td-player" preload="metadata" controls playsinline ${r.poster_rel?'poster="'+url(r.poster_rel)+'"':''} src="${url(r.rel_proj)}"></video>`:
      `<p>${esc(r.error||state(r))}</p>`}${actions}${pictures(ins,r.output_frames)}
      ${r.clip?`<div class="td-links"><a target="_blank" rel="noopener" href="${url(r.clip)}">中段视频 ↗</a></div>`:''}
      ${r.review_note?`<p class="td-warning"><b>看片记录　</b>${esc(r.review_note)}</p>`:''}`;
  }
  function actual(r){
    const local=r.mode==='local';
    const params=r.params||{duration:String(r.seconds),generate_audio:false,...(local?{fps:r.fps,pacing:r.pacing}:{})};
    return {platform:r.provider||(local?'本地':'fal.ai'),model:r.model||(local?'FFmpeg':'fal-ai/kling-video/v3/standard/image-to-video'),
      endpoint:r.api||(local?'本地处理':'https://queue.fal.run/fal-ai/kling-video/v3/standard/image-to-video'),
      text:r.prompt||'此版没有记录提示词。',params,inputs:r.inputs||[r.first,r.last].filter(Boolean)};
  }
  function info(f,s){
    const t=f.take,d=f.draft,parts=d?.parts||[],part=draftPart(parts[s.part]||parts[0]);
    const tab=s.tab||(t?'sent':'seedance');
    const tabs=[...(t?[['sent',t.mode==='local'?'试剪记录':'实际发送']]:[]),...(part?[['seedance','Seedance 2.5 稿'],['kling',kling4(part.kling)?'可灵 4.0 稿':'可灵 3.0 稿']]:[]),['script','剧本原文']];
    const nav=`<div class="td-tabs">${tabs.map(([id,title])=>`<button data-view="${id}" aria-pressed="${tab===id}">${title}</button>`).join('')}</div>`;
    const original=t?.script_body||(!t||t.script_revision===queue().book.revision?d?.original_body:'');
    if(tab==='script'&&original)return nav+`<div class="td-scroll">
      <h4>剧本 V${esc(t?.script_revision??queue().book.revision)}　${esc(t?.timecode||d?.timecode)}</h4>
      <p>${esc(d?.heading)}</p><p style="white-space:pre-wrap">${esc(original)}</p>
      ${t?.excerpt_timecode?`<h4>本次试拍　${esc(t.excerpt_timecode)}</h4><p>${esc(t.instruction)}</p>`:''}
      ${d?.direction_notes&&d.original_body===original?`<h4>全场导演稿</h4><p style="white-space:pre-wrap">${esc(d.direction_notes)}</p>`:''}
      ${t?.dialogue_ja||f.n?.dialogue_ja?`<details><summary>日语对照</summary><p>${esc(t?.dialogue_ja||f.n.dialogue_ja)}</p></details>`:''}</div>`;
    if(tab==='script')return nav+`<div class="td-scroll"><h4>生成依据　${esc(t?.timecode||d?.timecode)}</h4><p>${esc(t?.summary||d?.source)}</p>
      <h4>原稿对白 · 中文</h4><p>${esc(t?.dialogue_zh||d?.dialogue||'无')}</p>
      ${t?.dialogue_ja||f.n?.dialogue_ja?`<details><summary>日语对照</summary><p>${esc(t?.dialogue_ja||f.n.dialogue_ja)}</p></details>`:''}</div>`;
    const sent=tab==='sent', kling=tab==='kling';
    const payload=sent?null:part[tab],{prompt,multi_prompt,...params}=payload||{};
    const v4=kling&&kling4(payload), multi=kling&&!v4;
    const images=sent?[]:plannedImages(part,tab);
    const input=sent?actual(t):{
      platform:multi?'fal.ai':'Infron',model:payload.model||model[tab],endpoint:multi?api.kling:api.seedance,
      text:multi?multi_prompt.map((m,i)=>`镜头 ${i+1} · ${m.duration} 秒\n${m.prompt}`).join('\n\n'):prompt,
      params,inputs:images.map(x=>x.rel)};
    const p=input.params,match=!sent&&t?.mode===tab&&t.prompt===input.text&&json(t.inputs)===json(input.inputs)&&Number(p.duration)===t.seconds&&p.seed===t.params?.seed&&payload.model===t.model&&
      ['resolution','aspect_ratio','generate_audio','n','dynamic_range','watermark'].every(key=>p[key]===t.params?.[key]);
    const status=sent?(t.mode==='local'?'本地记录':t.status==='ready'?'已生成':'提交记录'):match?'与本次发送一致':'草稿 · 未提交';
    let data;
    if(v4)data={...payload,start_image_url:input.inputs[0],...(input.inputs[1]?{end_image_url:input.inputs[1]}:{})};
    else if(!sent)data=kling?payload:{...payload,image_urls:input.inputs};
    else if(t.payload_local)data=t.payload_local;
    else if(t.mode==='seedance')data={...p,model:input.model,prompt:input.text,duration:String(p.duration),image_urls:input.inputs};
    else if(t.mode==='kling')data={...p,...(kling4(t)?{model:t.model}:{}),prompt:input.text,start_image_url:t.first,...(t.last?{end_image_url:t.last}:{})};
    else data={...p,first:t.first,last:t.last,clip:t.clip};
    const chips=sent||parts.length===1?'':`<div class="td-parts">${parts.map((part,i)=>`<button aria-pressed="${s.part===i}" title="${esc(part.title)}" data-part="${i}">${part.short?'试拍插镜':parts.length===3?(i===1?'完整稿 · 上':'完整稿 · 下'):'完整稿 '+(i+1)} · ${part[tab]?.duration||part.seconds}s</button>`).join('')}</div>`;
    const old=d&&(queue().book.revision!==PROJECT.storyboard?.revision||d.source!==f.n?.beat_summary||d.dialogue!==f.n?.dialogue_zh);
    const tech=facts([['平台',input.platform],['模式',sent?label(t):v4?'可灵 4.0 · 图生视频':kling?'可灵 3.0 · 多镜头文生视频':'Seedance 2.5 · 参考生视频'],
      ['时长',(sent?t.seconds:p.duration)+' 秒'],['画面',sent&&t.width?[p.resolution,t.width+' × '+t.height,t.fps&&t.fps+' fps'].filter(Boolean).join(' · '):[p.resolution,p.aspect_ratio].filter(Boolean).join(' · ')],
      ['声音',sent?t.audio?'带音轨':'无声':p.generate_audio==null?'模型默认':p.generate_audio?'开启':'关闭'],['种子',p.seed],
      ['费用',sent&&t.cost_usd!=null?'$'+t.cost_usd:'']]);
    const heading=sent?(t.created_at||'').slice(0,16).replace('T',' '):part.titles?.[tab]||part.title;
    return nav+chips+`<div class="td-scroll">
      <div class="td-line"><strong>${esc(status)}</strong><small>${esc(heading)}</small></div>
      ${!sent&&old?'<p class="td-warning">剧本有更新，请核对这份旧稿。</p>':''}${tech}
      ${!sent&&part.casting&&castingGroup()?`<p class="td-warning">${esc(casting().name)} · ${esc(castingState().note)}。${castingState().actor?(kling?'已采用初选造型的文字描述。':'已加入这份草稿的输入图。'):'在选角页保存一张初选后，此稿会带入该造型。'} <a target="_blank" rel="noopener" href="${esc(castingGroup().link)}">查看候选 ↗</a></p>`:''}
      ${sent?'':multi?'<small>这份文生视频稿只发送文字。</small>':
        `<div class="td-plan-inputs">${images.map((x,i)=>`<button data-still="${esc(x.rel)}" title="${esc(x.role)}">${v4?(i?'尾帧':'首帧'):'@Image'+(i+1)} · ${esc(x.caption)} ↗</button>`).join('')}</div>`}
      <div class="td-line"><h4>${sent&&t.mode==='local'?'本地试剪说明':'提示词'}</h4><button data-copy-trial="prompt">复制提示词</button></div>
      <pre class="td-prompt">${esc(input.text)}</pre>
      ${!sent&&part.post?`<p class="td-warning">${esc(part.post)}</p>`:''}
      <details class="td-raw"><summary>${sent&&t.mode==='local'?'本地剪辑参数':'API 与完整参数'}</summary><p>${esc(input.endpoint)}</p><p>${esc(input.model)}</p>
      ${input.inputs.length?'<small>图片显示为项目相对路径，发送时按顺序读取原图。</small>':''}
      <button data-copy-trial="payload">复制参数</button><pre>${esc(json(data))}</pre></details>
      ${sent?'':v4?'<div class="td-docs"><a target="_blank" rel="noopener" href="https://api.infron.ai/models/kling/kling-4.0/image-to-video/api-reference">可灵 4.0 接口格式 ↗</a></div>':`<div class="td-docs"><a target="_blank" rel="noopener" href="${kling?'https://blog.fal.ai/kling-3-0-prompting-guide/':'https://console.volcengine.com/ark/region%3Acn-beijing/docs/seedance-2-5-prompt-guide'}">提示词指南 ↗</a>
      <a target="_blank" rel="noopener" href="${kling?'https://fal.ai/models/fal-ai/kling-video/v3/standard/text-to-video/api':'https://api.infron.ai/models/bytedance/seedance-2.5/reference-to-video/api-reference'}">接口格式 ↗</a></div>`}
    </div>`;
  }
  function html(s,list,nodes){
    const f=list.find(x=>x.id===s.id)||(offline()&&list.find(x=>x.plan))||list.find(x=>x.take?.status==='ready')||list[0];
    if(f.id!==s.id)Object.assign(s,{id:f.id,tab:'',part:0,filter:'all'});
    if(f.plan)return plannedDesk(f,s,list);
    const t=f.take, title=name(f);
    const board=Object.entries(PROJECT.storyboard?.frames||{}).find(([,b])=>b.scene===f.scene&&!b.stale);
    const reel=t?.reel;
    const gallery=f.draft?.parts.some(p=>p.casting)&&castingGroup();
    return `<section class="trial-space td-desk">
      <aside><div class="td-head"><strong>试拍档案 · ${list.length}</strong><button data-do="edit">＋ 新建试拍</button></div>
      ${ShortShots.trialLink()}<label class="td-search"><input aria-label="搜索试拍档案" type="search" placeholder="搜索场次、标题、模型"></label>
      <nav class="td-files" aria-label="试拍档案">${list.map(x=>fileRow(x,s)).join('')}</nav><small class="td-none" hidden>没有匹配的档案</small></aside>
      <section class="td-main">
        <header class="td-head"><div><h2>${esc(f.scene)}　${esc(title)} <span>${t?'V'+esc(t.version)+' · ':''}${esc(state(t))}</span></h2>
          <small>剧本 ${esc(t?.timecode||f.draft.timecode)}　${esc(t?.instruction||f.draft.parts[0].title)}</small></div>
          <div class="td-links">${gallery?`<a class="td-cast-link" target="_blank" rel="noopener" href="${esc(gallery.link)}">${esc(casting().name)}选角 ↗</a>`:''}
            ${reviewLink(t)}
            ${reel&&/^screen_tests\/[\w-]+\/preview\.mp4$/.test(reel.path)?`<button class="btn btn-subtle" data-do="reel">▶ 连看 ${esc(reel.seconds)} 秒</button>`:''}
            ${board?'<button data-do="board">本场分镜 ↗</button>':''}
            <a href="/script.html?project=${encodeURIComponent(ACTIVE_SLUG)}#${encodeURIComponent(f.scene)}" target="_blank" rel="noopener">回看剧本 ↗</a></div></header>
        <div class="td-columns"><div class="td-screen">${plan(f,s)}<section class="td-record">
          ${f.draft?.design&&t?`<h4 class="td-record-title">试拍记录 · V${esc(t.version)}　/　实际输入与输出</h4>`:''}${takeMedia(f)}</section></div>
          <section class="td-panel">${info(f,s)}</section></div>
      </section>
    </section>`;
  }
  let refreshPicks;
  window.addEventListener('focus',()=>refreshPicks?.());
  function bind(main,s,nodes,act){
    const root=main.querySelector('.td-desk'),list=files(nodes),f=list.find(x=>x.id===s.id);
    const panel=root.querySelector('.td-panel'),search=root.querySelector('input[type=search]');
    refreshPicks=null;
    if(f?.draft?.parts.some(p=>p.casting)&&castingGroup()){
      const project=PROJECT,collection=casting().collection;
      let request=0;
      refreshPicks=async()=>{
        if(!root.isConnected||PROJECT!==project)return;
        const key=++request;
        let ids=[],error=false;
        try{
          const res=await fetch(media(collection.replace(/index\.html$/,'selection.json')),{cache:'no-store'});
          const data=await res.json();
          if(!res.ok||!Array.isArray(data.ids))throw Error();
          ids=data.ids;
        }catch{error=true;}
        if(!root.isConnected||PROJECT!==project||key!==request)return;
        if(choices.project===project&&choices.collection===collection&&choices.error===error&&json(ids)===json(choices.ids))return;
        choices={project,collection,ids,error};
        const strip=root.querySelector('.td-cast');
        if(strip)strip.outerHTML=plan(f,s);
        if(['seedance','kling'].includes(s.tab)||(!f.take&&!s.tab))panel.innerHTML=info(f,s);
      };
      refreshPicks();
    }
    function showPlan(){
      const screen=root.querySelector('.td-screen');
      const preview=!!f.draft?.design&&(['seedance','kling'].includes(s.tab)||s.tab==='script'&&f.draft.scene_boards?.length);
      screen.classList.toggle('td-preview',preview);
      if(preview)screen.querySelector('.td-player')?.pause();
      screen.scrollTop=0;
    }
    showPlan();
    search.value=s.search||'';
    search.oninput=()=>{
      s.search=search.value;
      const term=s.search.trim().toLowerCase();
      let found=0;
      const byId=new Map(list.map(x=>[x.id,x.plan]));
      root.querySelectorAll('.td-files [data-file]').forEach(b=>{
        const p=byId.get(b.dataset.file);
        const haystack=p?[b.textContent,p.camera,p.sound,...p.beats.map(t=>t.text),...p.boards.map(x=>String(x.number).padStart(3,'0')+' '+x.caption)].join(' '):b.textContent;
        b.hidden=!haystack.toLowerCase().includes(term);
        if(!b.hidden)found++;
      });
      root.querySelector('.td-none').hidden=!!found;
    };
    search.oninput();
    if(f.plan||f.take){
      requestAnimationFrame(()=>{
        if(!root.isConnected)return;
        const nav=root.querySelector('.td-files'),active=nav.querySelector('[aria-current=true]');
        if(!active||active.hidden)return;
        const a=active.getBoundingClientRect(),n=nav.getBoundingClientRect();
        if(a.bottom>n.bottom||a.top<n.top)nav.scrollTop+=a.top-n.top-(n.height-a.height)/2;
        if(a.left<n.left||a.right>n.right)nav.scrollLeft+=a.left-n.left;
      });
    }
    function switchProfile(key){
      if(!f.plan||!Object.hasOwn(f.plan.profiles,key))return;
      s.tab=key;
      panel.innerHTML=plannedPanel(f,s);
      const screen=root.querySelector('.td-screen');
      screen.innerHTML=plannedScreen(f,s);screen.scrollTop=0;
      syncAddress();
    }
    panel.onchange=e=>{if(e.target.matches('[data-models]'))switchProfile(e.target.value);};
    root.onclick=async e=>{
      const b=e.target.closest('button');
      if(!b)return;
      const d=b.dataset;
      if(f.plan&&d.profile)return switchProfile(d.profile);
      if(f.plan&&d.skip){
        const drafts=list.filter(x=>x.plan),next=drafts[drafts.indexOf(f)+Number(d.skip)];
        if(next){s.search='';act.select(next);}
        return;
      }
      if(d.file){
        const file=list.find(x=>x.id===d.file);
        if(file.take?.status==='ready'&&e.target.closest('.td-thumb')){
          root.querySelector('video.td-player')?.pause();
          if(d.file!==s.id)act.select(file);
          return Sources.asset(file.take.rel_proj);
        }
        return act.select(file);
      }
      if(d.view||d.part!==undefined){
        if(d.view)s.tab=d.view;else s.part=Number(d.part);
        const strip=root.querySelector('.td-cast');
        if(strip)strip.outerHTML=plan(f,s);
        showPlan();
        panel.innerHTML=info(f,s);
        return;
      }
      if(d.still||d.do==='source'){
        root.querySelector('video.td-player')?.pause();
        const rel=d.still||f.take.rel_proj;
        if(Sources.entry(rel))return Sources.asset(rel);
        if(d.still)return act.show(b.innerText,`<img src="${url(d.still)}" alt="" style="width:100%;max-height:68vh;object-fit:contain">`);
        return toast('素材已移除，无法打开',true);
      }
      if(d.copyTrial){
        const text=panel.querySelector(d.copyTrial==='payload'?'.td-raw pre':'.td-prompt').textContent;
        try{await navigator.clipboard.writeText(text);toast('已复制');}
        catch{toast('请选中内容手动复制',true);}
        return;
      }
      if(d.do==='reel'){
        root.querySelector('video.td-player')?.pause();
        const reel=f.take.reel;
        act.show(reel.title,`<div class="td-reel">
          <video controls autoplay playsinline src="${url(reel.path)}"></video>
          <nav>${reel.chapters.map((c,i)=>`<button class="btn btn-subtle" data-cue="${i}">${esc(c.title)}</button>`).join('')}
          <a href="${url(reel.path)}" download="${esc(reel.title)}.mp4">下载连剪 ↓</a></nav>
          <p>${esc(reel.note)}</p></div>`);
        const modal=document.querySelector('#shot-dialog .td-reel'),v=modal.querySelector('video');
        const cues=[...modal.querySelectorAll('[data-cue]')];
        const paint=()=>cues.forEach((cue,i)=>cue.setAttribute('aria-current',
          String(v.currentTime>=reel.chapters[i].start && v.currentTime<(reel.chapters[i+1]?.start??Infinity))));
        v.ontimeupdate=paint;paint();
        cues.forEach((cue,i)=>cue.onclick=()=>{v.currentTime=reel.chapters[i].start;v.play().catch(()=>{});});
        return;
      }
      if(d.do==='edit')return act.edit();
      if(d.do==='board')return Storyboards.open(f.scene,f.plan?.boards[0].rel||f.take?.storyboard||'');
      if(d.do==='compare')return act.compare();
      if(['select','refresh'].includes(d.do))return act.request(f.id,d.do);
    };
  }
  return {files,html,bind};
})();
