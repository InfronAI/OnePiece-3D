/* Asset provenance is shared by references to the same file. Stage state is never mutated. */
const Sources=(()=>{
  const dlg=document.getElementById('source-dialog');
  const q=sel=>dlg.querySelector(sel);
  const kindNames={text:'文本',script:'剧本',image:'图片',video:'视频',audio:'音频',trial:'试拍',palette:'历史记录'};
  const labels={resolution:'分辨率',size:'尺寸',image_size:'画幅',aspect_ratio:'宽高比',quality:'质量',transparent_background:'透明背景'};
  const formats={landscape_16_9:'横幅 16:9',portrait_16_9:'竖幅 9:16',square_hd:'方形 1:1',landscape_4_3:'横幅 4:3',portrait_4_3:'竖幅 3:4',auto:'自动',auto_2K:'自动 2K',auto_4K:'自动 4K',medium:'标准',low:'低',high:'高',true:'是',false:'否'};
  const trace=()=>PROJECT.provenance;
  const date=iso=>new Date(iso).toLocaleString('zh-CN',{hour12:false});
  const url=rel=>'/media/'+PROJECT.rel_dir+'/'+rel.split('/').map(encodeURIComponent).join('/');
  const json=obj=>esc(JSON.stringify(obj,null,2));
  const pair=(k,v)=>`<div class="src-pair"><span>${k}</span><div>${v}</div></div>`;
  const ext=(href,title)=>`<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${esc(title)} ↗</a>`;
  const web=href=>/^https?:\/\//i.test(href)?ext(href,href):'未记录';
  const btn=(action,text)=>`<button type="button" class="btn btn-subtle" data-src="${action}">${text}</button>`;
  const status=msg=>{q('.src-msg').textContent=msg;};
  let state,trail=[];
  // Only known project-local review pages can be opened from a source record.
  function collection(path,title){
    if(typeof path!=='string')return null;
    if(path==='art_explorations/official/index.html'){
      return {id:'official',name:'官方原图',link:url(path),order:2};
    }
    const art=path.match(/^art_explorations\/(\d{2,})\/index\.html$/);
    if(art)return {id:'art-'+art[1],name:'美术 '+art[1]+(title?' · '+title:''),link:url(path),order:3};
    const frames=path.match(/^06_panels\/(storyboard_v(\d+)_(\d+))\/index\.html$/);
    if(frames)return {id:frames[1],name:'剧情分镜 '+frames[3],version:frames[2],link:url(path),order:1};
    return null;
  }
  function collectionLink(path,title){
    const group=collection(path,title);
    return group?`<a class="src-wall" target="_blank" rel="noopener" href="${esc(group.link)}">${esc(group.name)} · 查看图集 ↗</a>`:'';
  }
  // A frame exported from a take can be another take's input. It has no model of its own.
  function entry(rel){
    const e=Library.find(rel);
    if(e)return e;
    const take=PROJECT.screen_tests.takes.find(t=>t.output_frames?.includes(rel));
    if(!take)return null;
    return {id:rel,kind:'image',derived:true,category:'试拍输出帧',
      title:take.shot_id+' · V'+take.version+' '+(rel===take.output_frames[0]?'首帧':'尾帧'),
      m:{kind:'image',rel_proj:rel,rel_root:PROJECT.rel_dir+'/'+rel,mtime:take.id,take:take.id}};
  }
  function related(rel,caption=''){
    const e=entry(rel);
    if(!e)return `<span class="src-dim">${esc(rel)} · 无可用文件</span>`;
    return `<button class="src-link" type="button" data-inspect="${esc(rel)}">
      ${e.kind==='image'?Library.preview(e):''}<span>${esc(caption)}${esc(e.title)}</span> ↗</button>`;
  }
  function inputs(row){
    if(!row.inputs?.length)return row.kind==='generated'&&row.engine?pair('输入图','无 · 文生图'):'';
    return `<h4>输入图 · ${row.inputs.length}</h4>${row.inputs.map((rel,i)=>related(rel,(i+1)+'　')).join('')}`;
  }
  function recorded(row){
    const apiTitle=row.engine==='imagegen'?'调用工具':'API';
    return `${row.provider?pair('平台',esc(row.provider)):''}
      ${pair(apiTitle,esc(row.api||'未记录'))}
      ${pair('模型',esc(row.model||(row.engine==='imagegen'?'底层名称和版本未返回':'未记录')))}
      ${row.returned_model&&row.returned_model!==row.model?pair('返回模型',esc(row.returned_model)):''}
      ${row.upstream?pair('上游服务',esc(row.upstream)):''}
      ${row.cost_usd!=null?pair('实际费用',esc(row.cost_usd)+' 美元'):''}
      ${row.created||row.created_at||row.completed?pair('记录时间',date(row.created||row.created_at||row.completed)):''}
      ${row.drawn_from_revision?pair('剧本依据','初绘 V'+esc(String(row.drawn_from_revision).padStart(2,'0'))+' · 当前关联 V'+esc(String(row.script_revision).padStart(2,'0'))):''}
      ${row.sheet?.file&&Array.isArray(row.sheet.rect)?pair('原始组图',ext(url(row.sheet.file),'第 '+row.sheet.index+' 格')+'　'+esc(row.sheet.rect.slice(2).join(' × '))+' px'):''}
      ${row.correction?.inputs?.length?pair('修正输入',row.correction.inputs.map((path,i)=>ext(url(path),'输入图 '+(i+1))).join('　')):''}
      ${row.correction?.sheet?.file?pair('修正组图',ext(url(row.correction.sheet.file),'第 '+row.correction.sheet.index+' 格')):''}
      ${row.request_id?pair('请求 ID',esc(row.request_id)):''}
      ${row.returned_seed!=null?pair('返回种子',esc(row.returned_seed)):''}
      ${row.params?.resolution?pair('分辨率',esc(row.params.resolution)):''}
      ${row.params?.seed!=null?pair('请求种子',esc(row.params.seed)):row.returned_seed==null?pair('随机种子',row.engine==='imagegen'?'未返回':'未记录'):''}
      ${row.parent?pair('源版本',related(row.parent)):''}
      ${inputs(row)}
      <h4>提示词 ${row.prompt?btn('copy','复制'):''}</h4>
      <pre class="src-prompt">${esc(row.prompt||'未记录')}</pre>
      <h4>调用参数</h4><pre>${Object.keys(row.params||{}).length?json(row.params):'未记录'}</pre>
      ${row.inputs?.length?`<p>${row.engine==='imagegen'?'referenced_image_paths 使用上方输入图的本机路径。':row.engine?'image_urls 按顺序传入上方图片的数据。':''}</p>`:''}`;
  }
  function graphInfo(n,e){
    if(!n)return '';
    const g=Pipeline.get();
    function links(dir){
      const ids=g.edges.filter(edge=>edge[dir]===n.id).map(edge=>edge[dir==='a'?'b':'a']);
      return ids.map(id=>`<button type="button" data-jump="${esc(id)}">${esc(g.nodes.find(t=>t.id===id)?.title||id)} ↗</button>`).join(' ')||'无';
    }
    return `<div class="src-graph"><h4>节点关系</h4>
      ${pair('所属组',esc(n.groupName||'未编组'))}
      ${pair('关联阶段',esc(n.tags.map(id=>allStages().find(s=>s.id===id)?.name||id).join(' · ')||'无'))}
      ${pair('上游',links('b'))}${pair('下游',links('a'))}
      ${pair('节点 ID',esc(n.id))}
      ${n.text&&e?pair('说明',esc(n.text)):''}</div>`;
  }
  function info(){
    const {n,e,source:s,manual:m,rel}=state;
    const take=PROJECT.screen_tests.takes.find(t=>t.id===(n?.take||e?.m?.take));
    if(!rel){
      const kind=n?.kind||e.kind;
      return `<h3>${kindNames[kind]}信息</h3>
        ${pair('来源',n?.scene?'项目剧本 · '+esc(n.scene):kind==='palette'?'项目资产库':'画布内创建')}
        ${kind==='trial'?pair('时长',n.seconds+' 秒')+pair('节奏',{normal:'自然',quick:'快切',linger:'停留'}[n.pacing]||'自然'):''}
        ${e?.colors?pair('色值',esc(e.colors.join('　'))):''}
        ${pair('内容',esc(n?.text||e?.note||'暂无内容'))}
        ${graphInfo(n,e)}`;
    }
    const manual=m?`<section><h4>手动补录 · ${date(m.updated)}</h4>
      ${m.kind==='generated'?recorded(m):m.kind==='web'?pair('原帖 URL',web(m.url)):pair('来源','本地文件')}
      ${m.note?pair('备注',esc(m.note)):''}</section>`:'';
    let detail='';
    if(s.kind==='generated')detail=`<h3>生成记录</h3>${recorded(s)}
      ${s.correction?.prompt?`<details><summary>画面修正</summary><pre class="src-prompt">${esc(s.correction.prompt)}</pre></details>`:''}`;
    else if(take?.mode==='seedance'||(take?.provider==='Infron'&&take.model)||take?.input_map){
      detail=`<h3>剧情试拍 · ${esc(take.shot_id)}　V${esc(take.version)}</h3>
        ${pair('剧本场次',esc(take.title+' · '+take.timecode))}
        ${pair('画面说明',esc(take.instruction))}
        ${recorded(take)}`;
    }else if(take){
      const remote=take.mode==='kling';
      detail=`<h3>试拍记录 · V${esc(take.version)}</h3>${recorded({api:remote?'https://queue.fal.run/fal-ai/kling-video/v3/standard/image-to-video':'本机 FFmpeg',
        model:remote?'fal-ai/kling-video/v3/standard/image-to-video':'本地剪辑',prompt:take.prompt,request_id:take.request_id,
        params:remote?{duration:String(take.seconds),generate_audio:false}:{fps:take.fps,seconds:take.seconds,pacing:take.pacing},
        inputs:[take.first,take.last,take.clip].filter(Boolean)})}`;
    }else if(s.kind==='manifest'){
      detail=`<h3>项目清单 · ${esc(s.model)}</h3><p>${esc(s.note)}</p>${pair('依据',ext(url(s.evidence),'首版交付清单'))}`;
    }else if(s.kind==='web'){
      const official=s.collection==='art_explorations/official/index.html';
      detail=`<h3>${official?'官方原图 · 美术参考':'网络素材'}</h3>
        ${s.source?pair('发布方',esc(s.source)):''}
        ${s.category?pair('类型',esc(s.category)+(s.episode?' · 第 '+esc(s.episode)+' 话':'')):''}
        ${s.context?pair('画面',esc(s.context)):''}
        ${s.page_title?pair('来源标题',esc(s.page_title)):''}
        ${pair(official?'官方出处':'原帖 URL',web(s.url))}
        ${s.image_url?pair('原图 URL',web(s.image_url)):''}
        ${official?pair('图集',ext(url(s.collection)+'#'+encodeURIComponent(s.code),'查看 '+s.code)):''}`;
    }
    else if(!m)detail=`<h3>项目文件</h3><p>没有原始来源记录。可补充社区原帖、模型信息或本地文件说明。</p>`;
    if(take){
      const output=[take.width&&take.height?take.width+' × '+take.height:'',take.fps?take.fps+' fps':'',take.seconds?take.seconds+' 秒':''].filter(Boolean);
      detail=(e?.derived?`<h3>从原片截取</h3>${related(take.rel_proj)}<p>以下提示词、输入图和参数属于原片。</p>`:'')
        +(output.length?pair('视频输出',esc(output.join(' · '))):'')+detail;
    }
    state.prompt=s.prompt||take?.prompt||m?.prompt||'';
    return `${detail}
      ${s.mirror?pair('图床副本',web(s.mirror))+'<p>图床只记录托管位置，原始出处需另行核实。</p>':''}
      ${manual}
      ${s.kind==='generated'||take?'':btn('edit',m?'编辑补录':'＋ 补录来源')}
      ${s.sha256?`<details><summary>文件校验与原始记录</summary>
      ${s.original?pair('生成文件',esc(s.original)):''}
      ${pair('归档 SHA-256',esc(s.sha256))}
      ${(s.input_sha256||[]).map((v,i)=>pair('输入 '+(i+1),esc(v))).join('')}</details>`:''}`;
  }
  function picker(selected=[]){
    return `<div class="src-refs">${selected.map(rel=>chip(rel)).join('')}</div>
      <select aria-label="添加输入图" data-pick><option value="">＋ 从资产库添加输入图</option>
      ${Library.list().filter(i=>i.kind==='image').map(i=>`<option value="${esc(i.id)}">${esc(i.title)}</option>`).join('')}</select>`;
  }
  function chip(rel){
    const item=Library.find(rel);
    return `<button type="button" data-remove="${esc(rel)}" title="移除这张输入图">
      ${item?Library.preview(item):''}${esc(item?.title||rel)} ×</button>`;
  }
  function getInputs(){
    return [...dlg.querySelectorAll('[data-remove]')].map(b=>b.dataset.remove);
  }
  function manualForm(){
    const m=state.manual||{};
    return `<form id="src-edit"><h3>补录来源</h3>
      <p>记录随素材保存在本项目。请勿粘贴密钥、授权头或带签名的私有链接。</p>
      <label>来源类型<select name="kind">
        ${[['web','网上社区或网页'],['generated','模型生成'],['local','本地文件']].map(([k,v])=>`<option value="${k}" ${m.kind===k?'selected':''}>${v}</option>`).join('')}
      </select></label>
      <fieldset data-kind="web"><label>原始来源 URL<input type="url" name="url" placeholder="https://…" maxlength="2048" required value="${esc(m.url)}"></label></fieldset>
      <fieldset data-kind="generated">
        <label>API 或工具名<input name="api" maxlength="1024" value="${esc(m.api)}"></label>
        <label>模型与版本<input name="model" maxlength="300" value="${esc(m.model)}"></label>
        <label>提示词<textarea rows="4" name="prompt" maxlength="16000">${esc(m.prompt)}</textarea></label>
        <h4>输入图</h4>${picker(m.inputs)}
        <label>当时的参数 · JSON 对象<textarea name="params" rows="3" maxlength="12000" placeholder='{"seed": 42}'>${m.params?json(m.params):''}</textarea></label>
      </fieldset>
      <label>作者、授权或其他说明<textarea name="note" rows="3" maxlength="2000">${esc(m.note)}</textarea></label>
      <div class="src-actions">${btn('info','取消')}<button class="btn btn-primary">保存来源</button></div></form>`;
  }

  function remix(draft){
    const {source:s,manual:m,n,e,rel}=state;
    const old=draft||state.composition||((s.kind==='generated'&&s)||m||s);
    const byModel=Object.keys(trace().engines).find(k=>trace().engines[k].model&&old.model?.startsWith(trace().engines[k].model+'/'));
    const engine=trace().provider==='Infron'&&!draft&&(!old.engine||old.engine==='imagegen')?byModel||'seedream':old.engine||byModel||'imagegen';
    const refs=old.inputs??[rel];
    const prompt=old.prompt||n?.text||e?.note||'';
    state.template=old;
    if(state.story){
      const body=state.story.body;
      state.excerpts=[...new Set([body,old.script_excerpt,...body.split('\n')].filter(line=>line&&body.includes(line)))];
      state.excerpt=state.excerpts.includes(old.script_excerpt)?old.script_excerpt:body;
    }
    state.token=crypto.randomUUID().replaceAll('-','');
    return `<form id="src-remix">
      <h3>${state.story?'制作本场分镜':'重新生成一张'}</h3>
      ${trace().provider==='Infron'?'<p>本项目已连接 Infron.ai。提交前可更换模型、输入图和提示词。</p>':''}
      ${state.story?'<p>生成后自动关联到本场。下方输入图只提供美术风格，可增删，最多 5 张。</p>':
      `<p>原图和记录会保留。生成结果会作为新版本加入资产库${n?'，并从本节点连出新节点':''}。</p>`}
      ${!state.story&&(old.kind==='manifest'||!old.engine&&!draft)?'<p class="src-alert">缺少完整的调用记录。请核对下方新请求的模型和参数。</p>':''}
      <label>生成方式<select name="engine">${Object.entries(trace().engines).map(([k,c])=>`<option value="${k}" ${engine===k?'selected':''}>${esc(c.label)}</option>`).join('')}</select></label>
      ${state.story?`<label>出图段落<select data-excerpt>${state.excerpts.map((text,i)=>`<option value="${i}" ${state.excerpt===text?'selected':''}>${i?esc(text.slice(0,46)+(text.length>46?'…':'')):'本场全文'}</option>`).join('')}</select></label>`:''}
      <label>提示词<textarea required name="prompt" rows="5" maxlength="16000" placeholder="描述希望保留和改变的部分">${esc(prompt)}</textarea></label>
      <h4>输入图 · 可移除后改用文生图</h4>${picker(refs)}
      <div class="src-fields"></div><div class="src-api"></div>
      <div class="src-actions"><button class="btn btn-subtle" value="draft">${state.story?'保存分镜请求':'保存再生成请求'}</button>
        <button type="submit" class="btn btn-primary" value="generate" hidden>确认生成</button></div></form>`;
  }
  function settings(){
    const engine=q('[name=engine]').value,config=trace().engines[engine],t=state.template;
    const last=(!t.engine||t.engine===engine)?t.params||{}:{};
    q('.src-fields').innerHTML=Object.entries(config.options).map(([key,values])=>
      `<label>${labels[key]}<select data-option="${key}">${values.map(v=>`<option value="${v}" ${last[key]===v?'selected':''}>${formats[v]||v}</option>`).join('')}</select></label>`).join('')+
      (config.seed?`<label>随机种子<input type="number" min="0" max="2147483647" step="1" name="seed" value="${esc(last.seed)}" placeholder="随机"></label>`:'');
    endpoint();
  }
  function endpoint(){
    const engine=q('[name=engine]').value,n=getInputs().length,remote=engine!=='imagegen',ready=trace().ready;
    const run=q('button[value=generate]');
    run.hidden=!remote;run.disabled=true;
    const via=trace().provider==='Infron';
    const spec=trace().engines[engine];
    q('select[data-pick]').disabled=!!spec.text_only;
    q('button[value=draft]').disabled=!!(spec.text_only&&n);
    if(spec.text_only&&n){
      q('.src-api').innerHTML='<p class="src-alert">这个模型在工作台仅支持文生图。请移除上方输入图，或选择支持图生图的模型。</p>';
      return;
    }
    const suffix=via?(n?'/image-to-image':'/text-to-image'):(n?'/edit':engine==='seedream'?'/text-to-image':'');
    const path=remote?trace().engines[engine].model+suffix:'';
    q('.src-api').innerHTML=remote?`${pair('新请求',esc(via?trace().endpoint:trace().endpoint+path))}
      ${via?pair('调用模型',esc(path)):''}
      <p>单张 · ${spec.text_only?'文生图 · ':''}${via?'标准通道 · 版本记录可查进度':'同步返回'}</p>
      ${ready?`<label class="src-consent"><input type="checkbox" name="confirmed">允许将提示词${n?'和 '+n+' 张参考图':''}发到 ${esc(trace().provider)}，按账户计费。</label>`:
        '<p class="src-alert">本机服务未配置 FAL_KEY。可保存请求，配置后从版本记录继续。</p>'}`:
      '<p>内置 imagegen 由对话调用。保存后，把版本记录里的请求编号发给我即可继续。保存本身不会出图或收费。</p>';
  }
  function versions(){
    const {rel,source}=state;
    const list=Object.values(trace().jobs).filter(j=>state.story?j.scene===state.story.id:j.parent===rel).reverse();
    const order={draft:'本地请求 · 未提交',submitted:'已提交 · 等待结果',queued:'Infron 生成中',ready:'已生成',error:'未取得结果'};
    return `<h3>版本与请求</h3>${source.parent?related(source.parent,'源版本 · '):''}
      ${list.length?'':'<p>还没有生成请求。</p>'}
      ${list.map(j=>`<div class="src-job">
      <h4>${order[j.status]} · ${esc(trace().engines[j.engine]?.label)}</h4>
      <p>${date(j.created)}　${esc(j.id)}</p>
      ${j.status==='draft'?'<p>保存在项目的 asset_history.json 中，未发送给模型。</p>':''}
      ${j.status==='queued'?`<button class="btn btn-primary" data-poll="${esc(j.id)}">查询结果</button>`:''}
      ${j.cost_usd!=null?pair('实际费用',esc(j.cost_usd)+' 美元'):''}
      ${j.error?`<p class="src-alert">${esc(j.error)}</p>`:''}
      ${j.output?related(j.output,'新版本 · '):''}
      <details><summary>查看这次请求</summary><pre>${json(j)}</pre></details>
      <div class="src-actions"><button class="btn btn-subtle" data-request="${j.id}">复制请求</button>
      <button class="btn btn-subtle" data-reuse="${j.id}">沿用设置</button></div></div>`).join('')}`;
  }
  function kindChange(){
    dlg.querySelectorAll('[data-kind]').forEach(el=>el.hidden=el.disabled=el.dataset.kind!==q('[name=kind]').value);
  }
  function tab(view,draft){
    if(!state||state.busy)return;
    const sel=view==='edit'?'info':view;
    dlg.querySelectorAll('[data-tab]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.tab===sel));
    const page=q('.src-body');
    page.innerHTML=({info,edit:manualForm,remix,versions})[view](draft);
    schedulePoll();
    if(view==='edit')kindChange();
    if(view==='remix')settings();
    page.scrollTop=0;
    status('');
  }
  function compose(story){
    if(!trace()||state?.busy)return;
    const rel=Storyboards.current().rel;
    const styles=References.current().references.map(r=>r.rel_proj).filter(r=>Library.find(r));
    const original=(trace().sources[rel]?.inputs||[]).filter(r=>styles.includes(r));
    const inputs=(original.length?original:styles).slice(0,5);
    const excerpt=Storyboards.link(rel)?.excerpt;
    const focus=excerpt&&story.body.includes(excerpt)?excerpt:story.body;
    const prompt=`创作一张 16:9 横向剧情分镜，单幅画面，无字幕、标识和边框。${inputs.length?'输入图仅参考人物造型、用色、光影和笔触，构图和动作请依照剧本重新设计。':''}
场景　${story.heading||story.title}
节奏　${story.tempo||'自然'}
请从以下剧情中选取一个最能读懂动作和人物关系的瞬间，明确视线、重心、前后景和受力方向。
${focus}`;
    state={story,rel:'',source:{},slug:ACTIVE_SLUG,composition:{inputs,prompt,script_excerpt:focus}};
    dlg.innerHTML=`<div class="src-top"><div><small>关键分镜　/　${esc(story.timecode)}</small>
      <h2 id="source-title">${esc(story.title)}</h2></div>
      <button type="button" class="icon-btn" data-src="close" aria-label="关闭详情">×</button></div>
      <div class="src-layout"><section class="src-left">
        <h3>本场剧本</h3><p>${esc(story.heading)}</p>
        <div class="sb-script">${esc(story.body)}</div>
        <p>画面动作取自剧本，右侧可调整提示词和风格参考。</p>
      </section><section class="src-right">
        <div class="src-tabs"><button type="button" data-tab="remix">制作分镜</button><button type="button" data-tab="versions">本场请求</button></div>
        <div class="src-body"></div><div class="src-msg" role="status"></div>
      </section></div>`;
    tab('remix');if(!dlg.open)dlg.showModal();
  }
  function open(n,e,view='info'){
    if(!trace())return toast('请重启工作台服务以查看生成记录',true);
    if(!e&&!n)return toast('素材已移除，无法打开',true);
    if(state?.busy)return;
    const rel=n?.rel||e?.m?.rel_proj||'',kind=n?.kind||e.kind;
    const pic=kind==='image'&&rel&&e;
    const source=trace().sources[rel]||{},manual=trace().manual[rel];
    const board=Storyboards.link(rel);
    state={n,e,source,manual,rel,slug:ACTIVE_SLUG};
    const g=Pipeline.get();
    const references=e?g.nodes.filter(t=>t.rel===e.id||t.asset===e.id):[];
    const entries=[['info',rel?'来源与参数':'节点信息']];
    if(pic&&!e.derived)entries.push(['remix','重新生成'],['versions','版本记录']);
    const frames=kind==='video'&&PROJECT.screen_tests.takes.find(t=>t.rel_proj===rel)?.output_frames;
    const content=e?Library.preview(e,true):`<div class="src-text">${esc(n.text||n.title)}</div>`;
    dlg.innerHTML=`<div class="src-top">${trail.length?btn('back','← 返回'):''}<div><small>${esc(e?.category||'画布节点')}　/　${kindNames[kind]}</small>
      <h2 id="source-title">${esc(n?.title||e.title)}</h2></div>
      <button type="button" class="icon-btn" data-src="close" aria-label="关闭详情">×</button></div>
      <div class="src-layout"><section class="src-left">
        <div class="src-media">${content}</div>
        ${e?.m?`<div class="src-tools"><span><b data-size></b> ${e.m.size_bytes?(e.m.size_bytes/1048576).toFixed(2)+' MB':''}</span>${ext(References.url(e.m),'打开原文件')}</div>
          <div class="src-path">${esc(rel)}</div>`:''}
        ${frames?.length?`<div class="src-frames">${frames.map(path=>related(path)).join('')}</div>`:''}
        ${e&&!n&&!e.derived?`<div class="src-actions">${btn('place','＋ 放到画布')}${references.length?btn('focus','定位已有节点 · '+references.length):''}</div>`:''}
        ${n&&e?graphInfo(n,e):''}
        ${!n&&e?.note?pair('使用说明',esc(e.note)):''}
        ${board?`<div class="src-actions">${btn('board','查看对应剧情 · '+esc(board.title||board.scene)+' ↗')}</div>`:''}
        ${collectionLink(source.collection,source.collection_title)}</section>
        <section class="src-right">
          <div class="src-tabs">${entries.map(([id,label])=>`<button type="button" data-tab="${id}">${label}</button>`).join('')}</div>
          <div class="src-body"></div><div class="src-msg" role="status"></div>
        </section></div>`;
    const img=q('.src-media img');
    if(pic&&img){
      const size=q('[data-size]');
      img.onload=()=>size.textContent=img.naturalWidth+' × '+img.naturalHeight+'　';
      img.loading='eager';
      if(img.complete&&img.naturalWidth)img.onload();
    }
    tab(view);
    if(!dlg.open)dlg.showModal();
    dlg.scrollTop=0;
  }
  const asset=id=>open(null,entry(id));
  const node=(n,view)=>n&&open(n,Library.find(n.rel||n.asset),view);
  async function copy(text){
    try{await navigator.clipboard.writeText(text);status('已复制');}
    catch{status('复制失败，可展开记录手动复制。');}
  }
  dlg.onclick=evt=>{
    const b=evt.target.closest('button');if(!b||!state||state.busy)return;
    const d=b.dataset;
    if(d.tab)return tab(d.tab);
    if(d.src==='back'&&trail.length){
      const prev=trail.pop();
      if(prev.story){compose(prev.story);return tab(prev.view);}
      return open(prev.n,prev.e,prev.view);
    }
    if(d.inspect||d.jump){
      trail.push({n:state.n,e:state.e,story:state.story,view:q('[data-tab][aria-pressed=true]').dataset.tab});
      if(d.inspect)return asset(d.inspect);
      return node(Pipeline.get().nodes.find(t=>t.id===d.jump));
    }
    if(d.request)return copy(JSON.stringify(trace().jobs[d.request],null,2));
    if(d.poll)return poll(d.poll);
    if(d.reuse)return tab('remix',trace().jobs[d.reuse]);
    if(d.remove){b.remove();if(q('#src-remix'))endpoint();return;}
    if(d.src==='close')return dlg.close();
    if(d.src==='board'){
      const rel=state.rel;
      dlg.close();Library.close();Storyboards.open(Storyboards.link(rel).scene,rel);return;
    }
    if(d.src==='copy')return copy(state.prompt);
    if(d.src==='edit'||d.src==='info')return tab(d.src);
    if(d.src==='place'||d.src==='focus'){
      const {e}=state;
      dlg.close();Library.close();Pipeline.close();
      const list=d.src==='place'?Pipeline.add([Library.node(e)]):Pipeline.get().nodes.filter(t=>t.rel===e.id||t.asset===e.id);
      if(list.length)Pipeline.fit(list);
    }
  };
  dlg.onchange=evt=>{
    const t=evt.target;
    if(t.hasAttribute('data-excerpt')){
      const next=state.excerpts[Number(t.value)], field=q('[name=prompt]');
      field.value=field.value.includes(state.excerpt)?field.value.replace(state.excerpt,()=>next):field.value+'\n'+next;
      state.excerpt=next;
      return endpoint();
    }
    if(t.name==='kind')return kindChange();
    if(t.name==='engine')return settings();
    if(t.name==='confirmed')q('[value=generate]').disabled=!t.checked;
    if(t.hasAttribute('data-pick')&&t.value){
      const inputs=getInputs();
      if(inputs.includes(t.value)||inputs.length>=5)status('请使用至多 5 张不同的输入图。');
      else {q('.src-refs').insertAdjacentHTML('beforeend',chip(t.value));status('');}
      t.value='';if(q('#src-remix'))endpoint();
    }
  };
  dlg.oninput=evt=>{
    if(evt.target.name!=='confirmed'&&q('[name=confirmed]')){
      q('[name=confirmed]').checked=false;
      q('[value=generate]').disabled=true;
    }
  };

  function request(form,submitter){
    const data=Object.fromEntries(new FormData(form));
    if(form.id==='src-edit'){
      if(data.kind==='generated'){
        try{data.params=JSON.parse(data.params||'{}');}
        catch{throw Error('参数需要是有效的 JSON 对象');}
        data.inputs=getInputs();
      }
      return {...data,rel:state.rel,action:'annotate',revision:state.manual?.revision||0};
    }
    const params={};
    for(const sel of form.querySelectorAll('[data-option]')){
      const field=sel.dataset.option;
      params[field]=trace().engines[data.engine].options[field][sel.selectedIndex];
    }
    if(data.seed)params.seed=Number(data.seed);
    const assoc=Storyboards.link(state.rel);
    const scene=state.story?.id||(!assoc?.stale&&!assoc?.draft&&assoc?.scene);
    const story=scene?{storyboard_scene:scene,production_key:PROJECT.storyboard.key,
      storyboard_excerpt:state.story?state.excerpt:assoc.excerpt}:{};
    return {...story,rel:state.rel,action:submitter?.value==='generate'?'generate':'draft',prompt:data.prompt,
            inputs:getInputs(),token:state.token,engine:data.engine,provider:trace().provider,params,confirmed:data.confirmed==='on'};
  }
  let timer;
  function schedulePoll(){
    clearTimeout(timer);
    const btn=q('[data-poll]');
    if(btn)timer=setTimeout(()=>poll(btn.dataset.poll),7000);
  }
  function register(res){
    const id=res.media.rel_proj;
    if(!PROJECT.canvas.media.some(x=>x.rel_proj===id))PROJECT.canvas.media.push(res.media);
    trace().sources[id]={...res.job,kind:'generated'};
    if(res.job.scene){
      const j=res.job, sc=PROJECT.storyboard.scenes.find(s=>s.id===j.scene);
      PROJECT.storyboard.frames[id]={scene:j.scene,excerpt:j.script_excerpt,revision:j.script_revision,
        title:j.scene_title,stale:!sc||!sc.body.includes(j.script_excerpt)||sc.timecode!==j.scene_range};
      if(Storyboards.current().id===j.scene)Object.assign(Storyboards.current(),{rel:id,filter:'all'});
      Storyboards.refresh();renderStepperRail();
    }
    Library.refresh();
    return id;
  }
  function addVersion(res,ctx){
    const id=register(res);
    if(ctx.n&&Pipeline.get().nodes.includes(ctx.n)&&!Pipeline.get().nodes.some(x=>x.rel===id)){
      Pipeline.add([Library.node(Library.find(id))],null,ctx.n.id);
    }
    asset(id);status('新版本已保存，原图已保留。');
  }
  async function poll(token){
    clearTimeout(timer);
    const ctx=state;
    if(!ctx||ctx.polling||!dlg.open)return;
    ctx.polling=true;
    try{
      const res=await api('/api/v5/projects/'+ctx.slug+'/provenance','POST',{action:'refresh',token});
      if(ctx.slug!==ACTIVE_SLUG)return;
      trace().jobs[token]=res.job;
      if(ctx!==state||!q('[data-poll]')||ctx.busy||!dlg.open){
        if(res.media&&!Library.find(res.media.rel_proj)){
          register(res);
        }
        return;
      }
      if(res.media)return addVersion(res,ctx);
      if(res.job.status==='queued'){
        status('正在生成。关闭后可从版本记录继续查询。');
        schedulePoll();
      }else tab('versions');
    }catch(e){if(ctx===state&&dlg.open)status(e.message);}
    finally{ctx.polling=false;}
  }
  dlg.onsubmit=async evt=>{
    evt.preventDefault();
    if(!state||state.busy)return;
    const form=evt.target;
    const {slug,rel,n}=state;
    try{
      const body=request(form,evt.submitter);
      if(body.action==='generate'&&!body.confirmed)throw Error('请确认提交给 '+trace().provider+'。');
      state.busy=true;
      dlg.querySelectorAll('button').forEach(b=>{if(!b.disabled)b.dataset.busy='';b.disabled=true;});
      form.inert=true;
      status(body.action==='generate'?'正在生成，请留在本页…':'保存中…');
      const res=await api('/api/v5/projects/'+slug+'/provenance','POST',body);
      state.busy=false;
      if(res.manual){
        trace().manual[rel]=state.manual=res.manual;
        tab('info');status('已保存手动补录。');
      }else{
        const job=res.job;
        trace().jobs[job.id]=job;
        if(res.media){
          addVersion(res,state);
        }else{
          tab('versions');
          status(job.error||(job.status==='queued'?'Infron 已受理。此页会自动查询，不会重复提交。':'已保存到项目，尚未调用模型。'));
        }
      }
    }catch(err){status(err.message);}
    finally{
      state.busy=false;form.inert=false;
      dlg.querySelectorAll('[data-busy]').forEach(b=>{b.disabled=false;delete b.dataset.busy;});
    }
  };
  dlg.oncancel=e=>{if(state?.busy)e.preventDefault();};
  dlg.onclose=()=>{clearTimeout(timer);state=null;trail=[];dlg.replaceChildren();};
  return {asset,node,collection,compose,entry};
})();

