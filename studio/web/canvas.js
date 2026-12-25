/* Free-form workspace. Stage selection is a filter, never a parent or a camera constraint. */
const Pipeline=(()=>{
  const $=id=>document.getElementById(id), view=$('flow-viewport'),world=$('flow-world'),shelf=$('stage-shelf');
  const cards=$('cards'),menu=$('board-menu'),bar=$('selection-tools'),marquee=$('marquee');
  const sessions=new Map(),clone=structuredClone,uid=()=>crypto.randomUUID().replaceAll('-','');
  const types={text:'文本',script:'剧本',image:'图片',video:'视频',audio:'音频',palette:'历史记录',trial:'试拍'};
  const paths={
    plus:'M12 4v16M4 12h16', text:'M4 7V4h16v3M12 4v16M8 20h8',
    script:'M6 3h12v18H6ZM9 8h6M9 12h6M9 16h3',image:'M3 4h18v16H3ZM3 17l5-6 4 4 4-4 5 5M15 8h1',
    video:'M3 6h13v12H3ZM16 10l5-3v10l-5-3',audio:'M3 10v4M7 6v12M12 3v18M17 7v10M21 10v4',
    trial:'M3 10h18v10H3ZM3 10L2 5l18-3 1 5ZM12 13l4 2.5-4 2.5Z',palette:'M3 6h18v12H3ZM9 6v12M15 6v12',
    hand:'M7 12V6q0-3 3-2v7-8q2-2 3 0v8-7q3-2 3 1v7-5q3-2 3 1v7q0 7-7 7-4 0-6-4L3 13q0-3 4-1Z',
    select:'M5 3l14 10-7 1-3 7Z',upload:'M12 16V3m-5 5 5-5 5 5M4 15v5h16v-5',
    undo:'M4 10h11a5 5 0 0 1 0 10h-3M9 5l-5 5 5 5',redo:'M20 10H9a5 5 0 0 0 0 10h3M15 5l5 5-5 5',
    trash:'M3 6h18M6 6l1 15h10l1-15M9 6V3h6v3M10 10v7M14 10v7',
    copy:'M4 4h11v4H8v7H4ZM9 9h11v11H9Z',group:'M3 3h6v6H3ZM15 3h6v6h-6ZM3 15h6v6H3ZM15 15h6v6h-6ZM9 6h6M9 18h6M6 9v6M18 9v6',
    reference:'M4 12l5 5L20 6',tag:'M3 3h9l9 9-9 9-9-9ZM8 8h.1',more:'M5 12h.2M12 12h.2M19 12h.2'
  };
  const icon=k=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[k]}"/></svg>`;
  const tool=(k,label,txt='')=>`<button data-tool="${k}" title="${label}" aria-label="${label}">${icon(k)}${txt}</button>`;
  let s, selected=new Set(),hoverEdge=null,drag=null,space=false,mode='hand',flyId,connecting=null;
  const get=slug=>slug ? sessions.get(slug)?.g : s?.g;
  const byId=id=>s.g.nodes.find(n=>n.id===id);
  const selection=()=>s.g.nodes.filter(n=>selected.has(n.id));
  const card=id=>cards.querySelector('[data-node="'+id+'"]');
  const W=326, height=n=>({text:207,script:240,image:254,video:254,audio:162,palette:151,trial:366})[n.kind];
  const activeStage=()=>allStages().find(st=>st.id===SELECTED_STEP);
  const relevant=()=>s.g.nodes.filter(n=>n.tags.includes(SELECTED_STEP)||
    (SELECTED_STEP==='key_storyboard' && Storyboards.link(n.rel))||
    (SELECTED_STEP==='project_charter' && References.index(n.rel)>=0));
  function locateReference(rel) {
    const hits=s.g.nodes.filter(n=>n.kind==='image' && n.rel===rel);
    if (!hits.length) return toast('画布上没有这张图，可以从资产库重新放入');
    close();Library.close();choose(hits.map(n=>n.id));fit(hits);
  }
  const rect=()=>view.getBoundingClientRect();
  const pt=(x,y)=>({x:s.cx+(x-rect().left-view.clientWidth/2)/s.z,y:s.cy+(y-rect().top-view.clientHeight/2)/s.z});
  const screen=e=>pt(e.clientX,e.clientY);
  const cameraKey=()=> 'studio.freeboard.camera.'+(view.clientWidth<720?'small.':'')+ACTIVE_SLUG;
  const make=(props,x,y)=>({id:uid(),x,y,tags:[],title:types[props.kind],text:'',scene:'',rel:'',asset:'',group:'',groupName:'',seconds:5,pacing:'normal',take:'',...props});
  function script(n) {return {kind:'script',scene:n.id,title:n.short_title||n.id,text:n.beat_summary||''};}
  function seed() {
    const g={nodes:[],edges:[],assets:{},revision:0};
    const brief=References.current();
    const refs=brief.references.map(r=>References.media(r.rel_proj)).filter(Boolean);
    if (!refs.length) return g;
    const [look,person,place]=refs;
    const create=(n,x,y,tags)=>{const c=make({...n,tags},x,y);g.nodes.push(c);return c;};
    const ref=(m,x,y,tags,i)=>create({kind:'image',rel:m.rel_proj,asset:m.rel_proj,title:brief.references[i].focus+' · '+prettyAssetName(m),text:brief.references[i].note},x,y,tags);
    const art='project_charter',test='segment_trials',story='script_beats',anim='segments';
    ref(look,433,-38,[art],0);
    if (person)ref(person,0,12,[art],1);
    if (place)ref(place,0,331,[art],2);
    const scene=Shots.nodes().find(n=>n.id==='N05')||Shots.nodes()[0];
    if (scene) {
      const b=create(script(scene),433,299,[story,anim]);
      const c=create({kind:'trial',title:'段落试拍',text:''},890,38,[test,anim]);
      g.edges.push({a:b.id,b:c.id});
      if (scene.sample_kind==='video' && scene.sample_rel) {
        const sample=create({kind:'video',rel:scene.sample_rel,asset:scene.sample_rel,title:'原样片 · '+scene.short_title},890,474,[story,'segment_trials']);
        g.edges.push({a:sample.id,b:c.id});
      }
    }
    return g;
  }
  function indicator() {
    if (!s)return;
    $('board-save').textContent=s.error?'保存失败 · 备份并重试':s.saving||s.dirty?'正在保存…':s.g.revision?'已保存':'双击空白处添加节点';
    $('board-save').classList.toggle('failed',!!s.error);
    $('history-tools').querySelector('[data-tool=undo]').disabled=!s.past.length;
    $('history-tools').querySelector('[data-tool=redo]').disabled=!s.future.length;
  }
  async function flush(session=s) {
    if (!session||!session.dirty||session.saving)return;
    session.dirty=false;session.saving=true;session.error=false;
    if(s===session)indicator();
    try {
      session.request=api('/api/v5/projects/'+session.slug+'/canvas','POST',session.g);
      const res=await session.request;
      session.g.revision=res.revision;
    } catch(e) {
      session.error=true;session.dirty=true;toast(e.message,true);
    } finally {
      session.saving=false;
      if (session.dirty&&!session.error) flush(session);
      if(s===session)indicator();
    }
  }
  async function settle() {
    const session=s;
    if(!session)return;
    clearTimeout(session.timer);
    while(session.dirty||session.saving) {
      if(session.saving)await session.request;
      else await flush(session);
      if(session.error)throw Error('画布保存失败，请先备份或重试');
    }
  }
  function forget(slug) {
    const old=sessions.get(slug);
    if(!old)return;
    clearTimeout(old.timer); sessions.delete(slug);
    if(s!==old)return;
    cancelAnimationFrame(flyId); hideStage(); hideMenu(); Library.close();
    cards.replaceChildren(); $('stage-editors').replaceChildren();
    selected.clear(); hoverEdge=null; drag=null; connecting=null; s=null;
  }
  // Keep the bin in the same undo snapshot and save revision as the board.
  // A link stays here until both of its endpoints are live again.
  function reconcile(before,after) {
    const live=new Set(after.nodes.map(n=>n.id));
    const removed=before.nodes.filter(n=>!live.has(n.id));
    if(!removed.length && !before.recycle && !after.recycle)return;
    const nodes=new Map(),edges=new Map();
    const when=new Date().toISOString();
    for(const n of removed)nodes.set(n.id,{...n,removedAt:when});
    for(const bin of [before.recycle,after.recycle]){
      for(const n of bin?.nodes||[])if(!live.has(n.id) && !nodes.has(n.id))nodes.set(n.id,n);
    }
    for(const e of [...before.edges,...(before.recycle?.edges||[]),...(after.recycle?.edges||[])]) {
      if(nodes.has(e.a)||nodes.has(e.b))edges.set(e.a+':'+e.b,e);
    }
    if(nodes.size)after.recycle={nodes:[...nodes.values()],edges:[...edges.values()]};
    else delete after.recycle;
  }
  async function restoreNodes(items,links) {
    const session=s;
    const media=new Set(Library.media().map(m=>m.rel_proj));
    if(items.some(n=>n.rel && !media.has(n.rel)))throw Error('缺少原文件，请先在「文件」中恢复素材');
    const ids=new Set(s.g.nodes.map(n=>n.id));
    const restored=clone(items.filter(n=>!ids.has(n.id)));
    if(!restored.length)throw Error('节点已在画布上');
    change(g=>{
      selected.clear();hoverEdge=null;
      for(const n of restored) {
        delete n.removedAt;
        g.nodes.push(n); ids.add(n.id); selected.add(n.id);
      }
      const existing=new Set(g.edges.map(e=>e.a+':'+e.b));
      for(const {a,b} of links) {
        const key=a+':'+b;
        if((selected.has(a)||selected.has(b)) && ids.has(a)&&ids.has(b)&&!existing.has(key)){
          g.edges.push({a,b}); existing.add(key);
        }
      }
    });
    closeDrawer();close();Library.close();fit(restored);
    await settle();
    if(s===session)toast('已恢复 '+restored.length+' 个节点');
  }
  function changed(before,paint=true) {
    reconcile(before,s.g);
    s.past.push(before); if(s.past.length>60)s.past.shift();
    s.future=[];queue(paint);
  }
  function queue(paint) {
    syncTrash();
    s.dirty=true;
    clearTimeout(s.timer);const session=s;
    s.timer=setTimeout(()=>flush(session),380);
    if (paint)draw();else indicator();
  }
  function change(fn) {const before=clone(s.g);fn(s.g);changed(before);}
  function history(back) {
    const stack=back?s.past:s.future;
    if(!stack.length)return;
    const before=s.g;
    (back?s.future:s.past).push(before);
    s.g={...stack.pop(),revision:before.revision};
    reconcile(before,s.g);
    selected.clear();hoverEdge=null;queue(true);
  }
  function paint(save=false) {
    const x=view.clientWidth/2-s.cx*s.z,y=view.clientHeight/2-s.cy*s.z;
    world.style.transform=`translate(${x}px,${y}px) scale(${s.z})`;
    world.classList.toggle('far',s.z<.48);
    const grid=26*s.z*2**Math.ceil(Math.log2(.69/s.z));
    view.style.backgroundSize=`${grid}px ${grid}px`;
    view.style.backgroundPosition=`${x}px ${y}px`;
    $('flow-scale').textContent=Math.round(s.z*100)+'%';
    if (save) {
      s.initial=false;
      try {localStorage.setItem(cameraKey(),JSON.stringify([s.cx,s.cy,s.z]));}catch{}
    }
  }
  function bounds(nodes) {
    return {l:Math.min(...nodes.map(n=>n.x)),r:Math.max(...nodes.map(n=>n.x+W)),
            t:Math.min(...nodes.map(n=>n.y)),b:Math.max(...nodes.map(n=>n.y+height(n)))};
  }
  function fit(nodes=s.g.nodes,animate=true) {
    if (!nodes.length){s.cx=s.cy=0;s.z=1;paint();return;}
    const {l,r,t,b}=bounds(nodes);
    const pad=view.clientWidth<600?34:110;
    const dock=view.clientWidth<770?105:45;
    const z=Math.max(.025,Math.min(1.18,(view.clientWidth-pad)/(r-l),(view.clientHeight-90-dock)/(b-t)));
    const x=(l+r)/2,y=(t+b)/2+dock/(2*z);
    cancelAnimationFrame(flyId);
    if(!animate || matchMedia('(prefers-reduced-motion: reduce)').matches){s.cx=x;s.cy=y;s.z=z;paint(animate);return;}
    const start=performance.now(),ox=s.cx,oy=s.cy,oz=s.z;
    function move(now) {
      const t=Math.max(0,Math.min(1,(now-start)/300)),k=t*t*(3-2*t);
      s.cx=ox+(x-ox)*k;s.cy=oy+(y-oy)*k;s.z=oz+(z-oz)*k;paint(t===1);
      if(t<1)flyId=requestAnimationFrame(move);
    }
    flyId=requestAnimationFrame(move);
  }
  function zoom(z,focus={x:s.cx,y:s.cy}) {
    cancelAnimationFrame(flyId);z=Math.max(.025,Math.min(3,z));
    s.cx=focus.x+(s.cx-focus.x)*s.z/z;s.cy=focus.y+(s.cy-focus.y)*s.z/z;s.z=z;paint(true);
  }
  function atFree(n,x,y,avoid=s.g.nodes) {
    for(let i=0;i<250;i++){
      const ring=Math.ceil((Math.sqrt(i+1)-1)/2),q=i-(2*ring-1)**2;
      const [dx,dy]=i===0?[0,0]:q<2*ring?[ring,q-ring+1]:q<4*ring?[3*ring-1-q,ring]:q<6*ring?[-ring,5*ring-1-q]:[q-7*ring+1,-ring];
      const tx=x+dx*(W+92),ty=y+dy*322;
      if(!avoid.some(a=>tx<a.x+W+30 && tx+W+30>a.x && ty<a.y+height(a)+44 && ty+height(n)+44>a.y))return {x:tx,y:ty};
    }
    return {x,y};
  }
  function add(items,point=null,from=null,into=null) {
    if(!items.length)return;
    const created=[];
    close();hideMenu();
    change(g=>{
      items.forEach((data,i)=>{
        const n=make(data,0,0);
        const x=(point?.x??s.cx)-W/2,y=(point?.y??s.cy)-height(n)/2;
        Object.assign(n,point&&i===0?{x,y}:atFree(n,x,y));
        g.nodes.push(n);created.push(n);
        if(from&&byId(from))g.edges.push({a:from,b:n.id});
        if(into&&byId(into))g.edges.push({a:n.id,b:into});
      });
      selected=new Set(created.map(n=>n.id));
    });
    if(!point||items.length>1) {
      const {l,r,t,b}=bounds(created);
      if((l-s.cx)*s.z<-view.clientWidth/2 || (r-s.cx)*s.z>view.clientWidth/2 || (t-s.cy)*s.z<-view.clientHeight/2 || (b-s.cy)*s.z>view.clientHeight/2)
        fit([...created,...(into?[byId(into)]:[])]);
    }
    return created;
  }
  function connect(a,b) {
    if(!a||!b||a===b||s.g.edges.some(e=>e.a===a&&e.b===b))return;
    if(byId(b)?.kind==='trial'&&References.isStyle(byId(a)?.rel))return toast('美术参考只用于画风，请连接独立的剧情关键帧');
    change(g=>g.edges.push({a,b}));
  }
  const incoming=n=>s.g.edges.filter(e=>e.b===n.id).map(e=>byId(e.a)).filter(Boolean);
  function linkInputs(n) {
    const links=incoming(n);
    const frames=links.filter(m=>m.kind==='image'&&m.rel&&!References.isStyle(m.rel));
    const texts=links.filter(m=>['script','text'].includes(m.kind));
    const clip=links.find(m=>m.kind==='video'&&m.rel);
    return {frames,texts,clip};
  }
  function mediaURL(rel){return '/media/'+PROJECT.rel_dir+'/'+rel.split('/').map(encodeURIComponent).join('/');}
  function renderTrial(n) {
    const {frames,texts,clip}=linkInputs(n);
    const slot=(i,label)=>`<button class="bn-frame" data-input="image" ${i&&!frames.length?'disabled':''} title="${esc(frames[i]?.title||'添加'+label)}">
      ${frames[i]?`<img draggable="false" src="${mediaURL(frames[i].rel)}" alt="${label}">`:'＋'}<small>${label}</small></button>`;
    return `<div class="bn-inputs">
      <button data-input="script" title="${esc(texts.map(t=>t.text).join('\n'))}">${icon('script')}<span>${esc(texts.map(t=>t.title).join(' + ')||'连接剧本或文本')}</span></button>
      <div class="bn-pair">${slot(0,'首帧')}<button data-swap title="互换首尾帧" ${frames.length<2?'disabled':''}>⇄</button>${slot(1,'尾帧 · 可选')}</div>
      <button data-input="video" title="${esc(clip?.title||'可选中段视频')}">${icon('video')}<span>${esc(clip?.title||'＋ 中段视频 · 可选')}</span></button>
      <textarea data-field="text" maxlength="1600" placeholder="写镜头要求，或接入剧本…">${esc(n.text)}</textarea>
      <div class="bn-run"><select data-field="seconds" aria-label="试剪时长">${[3,4,5,6,8,10].map(t=>`<option value="${t}" ${n.seconds===t?'selected':''}>${t} 秒</option>`).join('')}</select>
      <select data-field="pacing" aria-label="节奏">${[['normal','自然'],['quick','快切'],['linger','停留']].map(([v,l])=>`<option value="${v}" ${n.pacing===v?'selected':''}>${l}</option>`).join('')}</select>
      <button data-run ${s.busy.has(n.id)?'disabled':''}>${s.busy.has(n.id)?'试剪中…':'本地试剪'}</button></div>
      <button data-sequence>打开段落试拍 · 可灵 4.5 ↗</button>
      </div>`;
  }
  function content(n) {
    const src=n.rel?mediaURL(n.rel):'';
    if(n.kind==='trial')return renderTrial(n);
    if(n.kind==='text'||n.kind==='script')return `<textarea class="bn-writing" maxlength="${n.kind==='script'?4000:12000}" data-field="text" placeholder="${n.kind==='script'?'场景、动作、对白…':'写下灵感、批注或镜头要求…'}">${esc(n.text)}</textarea>`;
    if(n.kind==='palette')return esc((s.g.assets[n.asset]?.colors||[]).join(' '));
    if (!src)return `<button class="bn-placeholder" data-replace>＋ 选择${types[n.kind]}</button>`;
    if(n.kind==='image')return `<img src="${src}" alt="${esc(n.title)}" draggable="false">`;
    return `<${n.kind} controls playsinline preload="metadata" src="${src}"></${n.kind}>`;
  }
  function renderCard(n) {
    const r=PROJECT.screen_tests.takes.find(t=>t.id===n.take);
    const frame=n.kind==='image'&&Storyboards.link(n.rel);
    const label=n.kind==='script'?'写回剧本草稿':n.kind==='text'?'用于试拍':r?(r.selected?'已选用 ✓':'选用此版'):n.kind==='image'?'用于试拍':'替换素材';
    const sub=n.kind==='script'?n.scene||'独立镜头':n.kind==='text'?'随手记':r?'V'+r.version+' · '+r.seconds+' 秒':s.g.assets[n.asset]?.category||types[n.kind];
    return `<article class="bn bn-${n.kind}" data-node="${n.id}" style="height:${height(n)}px;transform:translate(${n.x}px,${n.y}px)">
      <header>${icon(n.kind)}<input data-field="title" maxlength="250" value="${esc(n.title)}" aria-label="节点标题" title="双击重命名" readonly>
      <button data-info aria-label="查看节点详情" title="节点详情 · 来源与生成记录">详情</button>
      <button data-more title="节点选项">${icon('more')}</button></header>
      <div class="bn-content">${content(n)}${n.kind==='image'?References.badge(n.rel):''}</div>
      ${n.kind==='trial'||n.kind==='palette'?'':`<footer>${frame?`<button data-story-link title="查看对应剧情">${esc(frame.scene.length<10?frame.scene:'')} · 关键分镜 ↗</button>`:`<span title="${esc(n.text)}">${esc(sub)}</span>`}<button data-action-node>${label} ↗</button></footer>`}
      <button class="socket in" data-port="in" aria-label="输入端" title="拖入连线"></button>
      <button class="socket out" data-port="out" aria-label="输出端" title="拖到其他节点或空白处">+</button></article>`;
  }
  function curve(x1,y1,x2,y2) {
    const d=Math.max(68,Math.abs(x2-x1)*.47);
    if(x2<x1 && Math.abs(y2-y1)>100){
      const mid=(y1+y2)/2, cx=(x1+x2)/2;
      return `M${x1} ${y1} C${x1+100} ${y1} ${x1+100} ${mid} ${cx} ${mid} S${x2-100} ${y2} ${x2} ${y2}`;
    }
    return `M${x1} ${y1} C${x1+d} ${y1} ${x2-d} ${y2} ${x2} ${y2}`;
  }
  function wires() {
    const map=new Map(s.g.nodes.map(n=>[n.id,n]));
    const visible=s.g.edges.map(({a,b},i)=>{
      const p=map.get(a),q=map.get(b);
      const d=curve(p.x+W,p.y+height(p)/2,q.x,q.y+height(q)/2);
      return `<path class="edge ${hoverEdge===i?'picked':selected.has(a)||selected.has(b)?'lit':''}" d="${d}"/><path class="edge-hit" data-edge="${i}" d="${d}"/>`;
    });
    if (connecting) {
      const p=byId(connecting.id),{x,y}=connecting;
      const d=connecting.reverse?curve(x,y,p.x,p.y+height(p)/2):curve(p.x+W,p.y+height(p)/2,x,y);
      visible.push(`<path class="edge lit" stroke-dasharray="6 5" d="${d}"/>`);
    }
    $('edges').innerHTML=visible.join('');
  }
  function groups() {
    const list=new Map();
    for (const n of s.g.nodes) {
      if (!n.group)continue;
      if(!list.has(n.group))list.set(n.group,[]);
      list.get(n.group).push(n);
    }
    const jump=$('board-groups');
    jump.hidden=!list.size;
    jump.innerHTML='<option value="">定位分组</option>'+
      [...new Set([...list.keys()].map(k=>k.match(/^art(\d\d)-/)?.[1]).filter(Boolean))].sort().map(id=>
        `<option value="round-${id}">美术 ${id} · ${id==='01'?'初选':'扩抽'}</option>`).join('')+
      [...list].map(([id,arr])=>`<option value="${esc(id)}">${esc(arr[0].groupName||'分组')} · ${arr.length}</option>`).join('');
    $('groups').innerHTML=[...list].map(([id,arr])=>{
      const {l,r,t,b}=bounds(arr);
      return `<div class="bn-group" data-group="${esc(id)}" style="left:${l-33}px;top:${t-56}px;width:${r-l+66}px;height:${b-t+83}px">
        <strong title="拖动整组 · 双击重命名">⠿　${esc(arr[0].groupName||'分组')}　·　${arr.length}</strong></div>`;
    }).join('');
  }
  function locateGroup(id) {
    if(!id)return;
    const list=s.g.nodes.filter(n=>n.group===id||(/^round-\d\d$/.test(id)&&n.group?.startsWith('art'+id.slice(-2)+'-')));
    if(!list.length)return;
    close();Library.close();choose();s.initial=false;fit(list);
  }
  $('board-groups').onchange=e=>{locateGroup(e.target.value);e.target.value='';};
  // Preview the saved layout without switching sessions, editing it or changing the camera.
  async function artArchive(threeRounds=false) {
    const session=s;
    const src=name=>mediaURL('art_explorations/'+(threeRounds&&name==='with'?'canvas_three_rounds.json':'canvas_'+name+'_art.json'));
    try {
      const [old,full]=await Promise.all(['before','with'].map(name=>api(src(name))));
      if(s!==session)return;
      const missing=old.nodes.filter(n=>!byId(n.id));
      const wires=old.edges.filter(l=>!s.g.edges.some(e=>e.a===l.a&&e.b===l.b));
      const sections=[['完整画布',full.nodes],['原节点',old.nodes],
        ...[...new Set(full.nodes.map(n=>n.group.match(/^art(\d\d)-/)?.[1]).filter(Boolean))].sort()
          .map(id=>['美术 '+id,full.nodes.filter(n=>n.group.startsWith('art'+id+'-'))])].filter(([,list])=>list.length);
      const dialog=document.createElement('dialog');
      dialog.className='art-archive';dialog.setAttribute('aria-label','美术画布快照');
      dialog.innerHTML=`<header><strong>画布快照　·　只读预览</strong>
        <a href="${src('with')}" download>下载完整画布</a><button class="icon-btn" aria-label="关闭">✕</button></header>
        <nav>${sections.map(([name,list],i)=>`<button class="btn btn-subtle" data-view="${i}">${name} · ${list.length}</button>`).join('')}</nav>
        <svg role="img" aria-label="节点位置与连线"></svg>
        <footer><span>${missing.length||wires.length?'按原位置补回，保留已有节点和编辑。可撤销。':'原节点与连线均已保留。'}</span>
        <button class="btn btn-primary" ${!missing.length&&!wires.length?'disabled':''}>补回 ${missing.length} 个原节点和 ${wires.length} 条连线</button></footer>`;
      const svg=dialog.querySelector('svg');
      function show(index) {
        const list=sections[index][1],map=new Map(list.map(n=>[n.id,n])),{l,t,r,b}=bounds(list);
        dialog.querySelectorAll('nav button').forEach((button,i)=>button.setAttribute('aria-pressed',i===index));
        svg.setAttribute('viewBox',`${l-42} ${t-42} ${r-l+84} ${b-t+84}`);
        svg.innerHTML=full.edges.filter(e=>map.has(e.a)&&map.has(e.b)).map(e=>{
          const p=map.get(e.a),q=map.get(e.b);
          return `<path d="${curve(p.x+W,p.y+height(p)/2,q.x,q.y+height(q)/2)}" fill="none" stroke="#81cfff" stroke-width="5"/>`;
        }).join('')+list.map(n=>`<g transform="translate(${n.x},${n.y})">
          <title>${esc(n.title)}　${esc(n.text)}</title><rect width="${W}" height="${height(n)}" rx="13" fill="#192536" stroke="#40536b" stroke-width="2"/>
          <text fill="#f4f6fd" font-size="21" x="13" y="34">${esc(n.title.slice(0,14))}</text>
          ${n.kind==='image'?`<image href="${esc(mediaURL(n.rel))}" x="9" y="48" width="308" height="196"/>`:
            `<text fill="#8ed9ff" font-size="24" x="163" y="${height(n)/2+15}" text-anchor="middle">${esc(types[n.kind])}</text>`}
          </g>`).join('');
      }
      dialog.querySelectorAll('nav button').forEach((button,i)=>button.onclick=()=>show(i));
      dialog.querySelector('header button').onclick=()=>dialog.close();
      dialog.onclose=()=>dialog.remove();
      dialog.querySelector('footer button').onclick=async e=>{
        const button=e.currentTarget;button.disabled=true;
        try {
          const latest=(await api('/api/v5/projects/'+session.slug)).project.canvas.graph;
          if(!dialog.open||session!==s)return;
          if(s.dirty||s.saving||s.g.revision!==(latest?.revision||0))throw new Error('画布已有新修改，请先保存并刷新后再补回。');
          dialog.close();
          change(g=>{g.nodes.push(...missing);g.edges.push(...wires);});
          fit(old.nodes.map(n=>byId(n.id)));
        } catch(error){dialog.querySelector('footer span').textContent=error.message;button.disabled=false;}
      };
      show(0);document.body.append(dialog);dialog.showModal();
    } catch(error){toast('读取画布快照失败 · '+error.message,true);}
  }
  function ui() {
    const n=selection(),st=activeStage(),count=relevant().length;
    const allGrouped=n.length&&n.every(x=>x.group&&x.group===n[0].group);
    for (const it of s.g.nodes) {
      const c=card(it.id);if (!c)continue;
      c.classList.toggle('selected',selected.has(it.id));
      c.classList.toggle('associated',it.tags.includes(SELECTED_STEP)||(SELECTED_STEP==='key_storyboard'&&!!Storyboards.link(it.rel)));
    }
    $('flow-progress').innerHTML=st?`<button title="清除阶段高亮">${esc(SHORT_STEP_NAMES[st.id])}　×</button>`:'';
    $('flow-locate').hidden=!st;
    $('flow-locate').textContent=`定位关联 · ${count}`;
    $('flow-locate').disabled=!count;
    $('stage-details').hidden=!st;
    $('stage-details').textContent=st?.id==='project_charter'?'美术参考 ↗':st?.id==='script_beats'?'打开剧本 ↗':'阶段详情 ↗';
    $('flow-resume').hidden=!!st;
    $('blank-board').hidden=!!s.g.nodes.length;
    bar.hidden=(!n.length&&hoverEdge===null)||!shelf.hidden;
    bar.innerHTML=hoverEdge!==null?'<button data-disconnect>断开连线</button>':
      `<span>已选 ${n.length} 项</span>${(n.some(node=>node.kind==='image'&&node.rel)?tool('reference','确认美术参考','确认美术参考'):'')+tool('tag','关联阶段','关联阶段')+tool('copy','复制所选节点')+
      (allGrouped?tool('group','取消编组','解组'):n.length>1?tool('group','编组','编组'):'')+tool('trash','移入回收站')}`;
    wires();indicator();
  }
  function draw() {
    cards.innerHTML=s.g.nodes.map(renderCard).join('');
    groups();ui();Library.refresh();
  }
  function choose(ids=[]) {selected=new Set(ids);hoverEdge=null;ui();}
  function remove() {
    if (!selected.size&&hoverEdge===null)return;
    const count=hoverEdge===null?selected.size:0;
    change(g=>{
      if(hoverEdge!==null)g.edges.splice(hoverEdge,1);
      else {
        g.nodes=g.nodes.filter(n=>!selected.has(n.id));
        g.edges=g.edges.filter(e=>!selected.has(e.a)&&!selected.has(e.b));
      }
      selected.clear();hoverEdge=null;
    });
    if(count){flush();toast('已将 '+count+' 个节点移入回收站');}
  }
  function group() {
    const all=selection();if(!all.length)return;
    const same=all.every(n=>n.group&&n.group===all[0].group);
    if(!same&&all.length<2)return;
    const id=same?'':uid();
    change(()=>all.forEach(n=>{n.group=id;n.groupName=same?'':'新分组';}));
  }
  function copy() {
    const nodes=selection();if(!nodes.length)return;
    const ids=new Map(nodes.map(n=>[n.id,uid()])),grps=new Map();
    change(g=>{
      for(const n of nodes) {
        if(n.group&&!grps.has(n.group))grps.set(n.group,uid());
        g.nodes.push({...clone(n),id:ids.get(n.id),x:n.x+46,y:n.y+53,group:grps.get(n.group)||''});
      }
      g.edges.push(...g.edges.filter(e=>ids.has(e.a)&&ids.has(e.b)).map(e=>({a:ids.get(e.a),b:ids.get(e.b)})));
      selected=new Set(ids.values());
    });
  }
  function hideMenu(){menu.hidden=true;menu.innerHTML='';}
  function showMenu(x,y,buttons) {
    const box=$('flow').getBoundingClientRect();
    menu.innerHTML=buttons.map(([label,,svg])=>`<button>${svg?icon(svg):''}${esc(label)}</button>`).join('');
    [...menu.children].forEach((b,i)=>b.onclick=()=>{hideMenu();buttons[i][1]();});
    menu.hidden=false;
    menu.style.left=Math.max(6,Math.min(box.width-menu.offsetWidth-8,x-box.left))+'px';
    menu.style.top=Math.max(6,Math.min(box.height-menu.offsetHeight-6,y-box.top))+'px';
  }
  function stageMenu(x,y) {
    const nodes=selection();
    showMenu(x,y,PROJECT.stages.map(st=>{
      const has=nodes.every(n=>n.tags.includes(st.id));
      return [(has?'✓　':'＋　')+SHORT_STEP_NAMES[st.id],()=>{
        change(()=>{for(const n of nodes)n.tags=has?n.tags.filter(k=>k!==st.id):[...new Set([...n.tags,st.id])];});
        stageMenu(x,y);
      }];
    }));
  }
  function nodeMenu(n,x,y) {
    if(!selected.has(n.id))choose([n.id]);
    const list=[['节点详情与来源',()=>Sources.node(n),'text']];
    if(n.kind==='image'&&n.rel)list.push(['确认美术参考',()=>References.confirmCanvas(selection()),'reference']);
    if(n.kind==='image'&&n.rel)list.push(['重新生成…',()=>Sources.node(n,'remix'),'image']);
    list.push(['关联阶段…',()=>stageMenu(x,y),'tag'],['复制',copy,'copy']);
    if(n.group||selected.size>1)list.push([n.group?'解组':'编组',group,'group']);
    if(n.kind==='trial')list.push(['打开段落试拍',()=>sendTrial(n),'trial']);
    if(n.asset&&n.kind!=='palette')list.push(['编辑项目资产',()=>Library.edit(Library.find(n.asset)),'image']);
    if(['image','video','audio'].includes(n.kind))list.push(['替换素材',()=>replace(n),n.kind]);
    if(n.kind==='image'&&!References.isStyle(n.rel))list.push(['用作当前镜头首帧',()=>Shots.use(n.rel,'first')],['用作当前镜头尾帧',()=>Shots.use(n.rel,'last')]);
    list.push(['移入回收站',remove,'trash']);
    showMenu(x,y,list);
  }
  function pickScript(x,y,point,from=null,into=null) {
    showMenu(x,y,[['打开剧本全文 ↗',openManuscript,'script'],['空白剧本',()=>add([{kind:'script',title:'新镜头'}],point,from,into),'script'],
      ...Shots.nodes().map(n=>[n.id+' · '+n.short_title,()=>add([script(n)],point,from,into)])]);
  }
  function createMenu(x,y,point,from=null,into=null) {
    showMenu(x,y,[...['text','script','image','video','audio','trial'].map(k=>[types[k],()=>{
      if(k==='script')pickScript(x,y,point,from,into);
      else if(['image','audio','video'].includes(k)) Library.open(k,point,entry=>add([Library.node(entry)],point,from,into));
      else add([{kind:k}],point,from,into);
    },k]),['项目资产库',()=>Library.open('',point,entry=>add([Library.node(entry)],point,from,into)),'group'],
    ['导入本地素材',()=>Library.browse(point),'upload']]);
  }
  function replace(n) {
    Library.open(n.kind,null,entry=>change(()=>{
      const {tags,...fields}=Library.node(entry);
      Object.assign(n,fields);
    }));
  }
  function sendTrial(n) {
    const {frames,texts}=linkInputs(n);
    const scene=texts.find(t=>t.scene);
    Sequences.fromCanvas(scene?.scene||Storyboards.link(frames[0]?.rel)?.scene,frames);
  }
  async function run(n) {
    const {frames,texts,clip}=linkInputs(n);
    if(!frames.length)return toast('请接入独立的剧情关键帧作为首帧',true);
    const text=texts.map(t=>t.text).filter(Boolean).join('\n')||n.text;
    if(!text.trim())return toast('请接入剧本或填写镜头要求',true);
    if(s.busy.has(n.id))return;
    const scene=Shots.nodes().find(sc=>texts.some(t=>t.scene===sc.id));
    const data={first:frames[0].rel,last:frames[1]?.rel||'',clip:clip?.rel||'',summary:text.slice(0,4000),
      dialogue_ja:scene?.dialogue_ja||'',dialogue_zh:scene?.dialogue_zh||'',timecode:scene?.timecode||'',
      title:texts[0]?.title||n.title,direction:References.current().direction||PROJECT.charter.style_route||'',
      shot_id:scene?.id||n.id,seconds:n.seconds,pacing:n.pacing,mode:'local',token:uid(),
      source:'canvas',instruction:text===n.text?'':n.text};
    const here=s;here.busy.add(n.id);
    const btn=card(n.id).querySelector('[data-run]');btn.disabled=true;btn.textContent='试剪中…';
    try {
      const res=await api('/api/v5/projects/'+here.slug+'/takes','POST',data);
      if(here!==s)return;
      PROJECT.screen_tests=res.screen_tests;Shots.refresh();
      const r=res.screen_tests.takes.find(t=>t.id===data.token);
      if(r.status!=='ready')throw Error(r.error||'试剪未完成');
      if(!byId(n.id))return;
      const result=Library.node(Library.find(r.rel_proj));
      const p=atFree(result,n.x+W+109,n.y+53);
      const [output]=add([result],{x:p.x+W/2,y:p.y+height(result)/2},n.id);
      fit([byId(n.id),output]);
      toast('试剪 V'+r.version+' 已放到画布，可继续连接');
    } catch(e){toast(e.message,true);}
    finally {here.busy.delete(n.id);if(here===s)draw();}
  }
  async function act(n) {
    if(n.take){
      const here=s;
      try {
        const res=await api('/api/v5/projects/'+here.slug+'/takes/'+n.take+'/select','POST',{});
        if(here!==s)return;
        PROJECT.screen_tests=res.screen_tests;Shots.refresh();draw();
        toast('已选作历史试剪版本');
      }catch(e){toast(e.message,true);}
    }else if(n.kind==='script') {
      const key=Shots.fromCanvas(n);if(key&&n.scene!==key)change(()=>n.scene=key);
    }else if(n.kind==='image'||n.kind==='text') {
      const pos=atFree({kind:'trial'},n.x+W+98,n.y);
      const [dest]=add([{kind:'trial'}],{x:pos.x+W/2,y:pos.y+183},n.id);
      fit([n,dest]);
    }else replace(n);
  }
  function command(k,button) {
    const box=button?.getBoundingClientRect()||rect();
    const x=box.left,y=box.top;
    hideMenu();
    if(k==='hand'||k==='select'){
      mode=k;view.dataset.mode=k;
      $('board-tools').querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.tool===k));
    }
    if(k==='plus')createMenu(x,y,null);
    if(k==='undo'||k==='redo')history(k==='undo');
    if(k==='trash')remove();
    if(k==='group')group();
    if(k==='copy')copy();
    if(k==='tag')stageMenu(x,y+32);
    if(k==='reference')References.confirmCanvas(selection());
    if(k==='upload')Library.browse();
    if(k==='image')Library.open();
    if(k==='text'||k==='trial')add([{kind:k}]);
    if(k==='script')pickScript(x,y,null);
  }
  $('history-tools').innerHTML=tool('undo','撤销')+tool('redo','重做');
  $('board-tools').innerHTML=tool('plus','添加节点')+tool('select','框选 (V)')+tool('hand','平移 (H)')+'<i></i>'+
    tool('text','文本','文本')+tool('script','剧本','剧本')+tool('image','资产库','资产')+tool('trial','新增试拍','试拍')+tool('upload','导入素材');
  command('hand');
  document.addEventListener('pointerdown',e=>{if(!e.target.closest('#board-menu'))hideMenu();},true);
  document.addEventListener('click',e=>{
    const b=e.target.closest('button');if(!b||!PROJECT)return;
    if(b.dataset.tool)return command(b.dataset.tool,b);
    if(b.hasAttribute('data-disconnect'))return remove();
    if(b.dataset.place) {
      const entry=Library.find(b.dataset.place);
      if(entry)add([Library.node(entry)]);
      else toast('素材不可用',true);
    }
    if(b.dataset.placeScene) add([script(Shots.nodes().find(n=>n.id===b.dataset.placeScene))]);
  });
  cards.onclick=e=>{
    const b=e.target.closest('button');if(!b||b.dataset.port)return;
    const n=byId(b.closest('[data-node]').dataset.node);
    if(b.hasAttribute('data-art-badge'))return References.confirmCanvas([n]);
    if(b.hasAttribute('data-info'))return Sources.node(n);
    if(b.hasAttribute('data-more'))return nodeMenu(n,e.clientX,e.clientY);
    if(b.hasAttribute('data-sequence'))return sendTrial(n);
    if(b.hasAttribute('data-run'))return run(n);
    if(b.hasAttribute('data-replace'))return replace(n);
    if(b.hasAttribute('data-story-link'))return Storyboards.open(Storyboards.link(n.rel).scene,n.rel);
    if(b.hasAttribute('data-action-node'))return act(n);
    if(b.hasAttribute('data-swap')) {
      const indexes=s.g.edges.map((ed,i)=>ed.b===n.id&&byId(ed.a).kind==='image'&&!References.isStyle(byId(ed.a).rel)?i:-1).filter(i=>i>=0);
      if(indexes.length>1)change(g=>{const [i,j]=indexes;[g.edges[i],g.edges[j]]=[g.edges[j],g.edges[i]];});
    }
    if(b.dataset.input) {
      if (b.dataset.input==='script')return pickScript(e.clientX,e.clientY,null,null,n.id);
      const index=b.classList.contains('bn-frame')?[...b.parentNode.querySelectorAll('.bn-frame')].indexOf(b):0;
      const existing=incoming(n).filter(p=>p.kind===b.dataset.input&&!References.isStyle(p.rel))[index];
      Library.open(b.dataset.input,null,entry=>{
        if (existing) {
          const fresh=make(Library.node(entry),0,0);
          Object.assign(fresh,atFree(fresh,n.x-W-102,n.y));
          change(g=>{g.nodes.push(fresh);g.edges.find(l=>l.a===existing.id&&l.b===n.id).a=fresh.id;});
        } else {
          const pos=atFree(entry,n.x-W-100,n.y+index*289);
          add([Library.node(entry)],{x:pos.x+W/2,y:pos.y+height(entry)/2},null,n.id);
        }
      },[],true);
    }
  };
  cards.addEventListener('focusin',e=>{if(e.target.dataset.field){e.target.beforeEdit=clone(s.g);e.target.edited=false;}});
  cards.addEventListener('focusout',e=>{if(e.target.dataset.field==='title')e.target.readOnly=true;});
  cards.oninput=e=>{
    const field=e.target.dataset.field;
    if(!field)return;
    const n=byId(e.target.closest('[data-node]').dataset.node);
    const before=e.target.beforeEdit||clone(s.g);
    n[field]=field==='seconds'?Number(e.target.value):e.target.value;
    if(!e.target.edited){changed(before,false);e.target.edited=true;}else queue(false);
    for(const edge of s.g.edges.filter(l=>l.a===n.id&&byId(l.b).kind==='trial')){
      card(edge.b).querySelector('.bn-content').innerHTML=renderTrial(byId(edge.b));
    }
  };
  const movable=e=>!e.target.closest('button,textarea,input:not([readonly]),select,video,audio');
  const pointers=new Map();
  function pair(){
    const [a,b]=[...pointers.values()];
    return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.max(1,Math.hypot(b.x-a.x,b.y-a.y))};
  }
  view.onpointerdown=e=>{
    if(!s||e.button===2)return;
    cancelAnimationFrame(flyId);
    const port=e.target.closest('[data-port]'),item=e.target.closest('[data-node]'),groupEl=e.target.closest('[data-group]');
    const id=item?.dataset.node,pan=space||e.button===1;
    if(!pan&&!port&&!movable(e)) {
      if (id&&!selected.has(id))choose([id]);
      return;
    }
    const xy=screen(e);
    if(e.target.dataset.edge!==undefined&&!pan) {
      selected.clear();hoverEdge=+e.target.dataset.edge;ui();return;
    }
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if (pointers.size>1){
      view.setPointerCapture(e.pointerId);
      drag={kind:'pinch',last:pair()};connecting=null;marquee.hidden=true;return;
    }
    const move={x:e.clientX,y:e.clientY,cx:s.cx,cy:s.cy};
    const shift=e.shiftKey||e.metaKey||e.ctrlKey;
    if(port&&!pan) {
      connecting={id,reverse:port.dataset.port==='in',...xy};drag={...move,kind:'link'};
      view.setPointerCapture(e.pointerId);
    }else if(!pan&&(id||groupEl)){
      const ids=groupEl?s.g.nodes.filter(n=>n.group===groupEl.dataset.group).map(n=>n.id):[id];
      if(shift) {for(const key of ids){if(selected.has(key))selected.delete(key);else selected.add(key);}hoverEdge=null;ui();}
      else if(!selected.has(id)||groupEl)choose(ids);
      const inspect=!shift&&id&&e.target.closest('.bn-content,footer')?id:null;
      drag={...move,kind:'move',inspect,before:clone(s.g),positions:selection().map(n=>[n,n.x,n.y])};
    } else if(!pan&&(shift||mode==='select')){
      drag={...move,kind:'select',start:xy,keep:shift?[...selected]:[]};
      if(!shift)choose();
    }else{
      if(!pan)choose();
      drag={...move,kind:'pan'};
    }
  };
  view.onpointermove=e=>{
    if(!drag||!pointers.has(e.pointerId))return;
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if (drag.kind==='pinch'){
      if (pointers.size<2)return;
      const last=drag.last,now=pair();
      s.cx+=(last.x-now.x)/s.z;s.cy+=(last.y-now.y)/s.z;
      zoom(s.z*now.d/last.d,pt(now.x,now.y));drag.last=now;return;
    }
    const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
    if(!drag.moved&&Math.hypot(dx,dy)<3)return;
    if(!drag.moved){view.setPointerCapture(e.pointerId);drag.moved=true;}
    if(drag.kind==='pan'){
      s.cx=drag.cx-dx/s.z;s.cy=drag.cy-dy/s.z;paint();
    }else if(drag.kind==='move'){
      drag.positions.forEach(([n,x,y])=>{
        n.x=x+dx/s.z;n.y=y+dy/s.z;
        card(n.id).style.transform=`translate(${n.x}px,${n.y}px)`;
      });
      wires();groups();
    }else if(drag.kind==='link'){
      Object.assign(connecting,screen(e));
      wires();
    }else if(drag.kind==='select'){
      marquee.hidden=false;
      Object.assign(marquee.style,{left:Math.min(drag.x,e.clientX)-rect().left+'px',top:Math.min(drag.y,e.clientY)-rect().top+'px',
        width:Math.abs(dx)+'px',height:Math.abs(dy)+'px'});
      const p=screen(e),q=drag.start;
      choose([...drag.keep,...s.g.nodes.filter(n=>n.x+W>=Math.min(q.x,p.x)&&n.x<=Math.max(q.x,p.x)&&
        n.y+height(n)>=Math.min(q.y,p.y)&&n.y<=Math.max(q.y,p.y)).map(n=>n.id)]);
    }
  };
  function end(e) {
    pointers.delete(e.pointerId);
    if(!drag)return;
    const d=drag;drag=null;
    if(d.kind==='link'){
      const {id,reverse}=connecting;connecting=null;wires();
      if(e.type!=='pointerup')return;
      const target=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-node]')?.dataset.node;
      if(target&&target!==id)reverse?connect(target,id):connect(id,target);
      else if(!target||!d.moved)createMenu(e.clientX,e.clientY,d.moved?screen(e):null,reverse?null:id,reverse?id:null);
    }else if(d.kind==='move'&&d.moved)changed(d.before,false);
    else if(d.kind==='move'&&s.z<.48&&selected.size===1&&e.type==='pointerup')fit(selection());
    else if(d.kind==='move'&&d.inspect&&selected.size===1&&e.type==='pointerup')Sources.node(byId(d.inspect));
    else if(d.kind==='pan'&&d.moved)paint(true);
    marquee.hidden=true;
  }
  view.onpointerup=view.onpointercancel=end;
  view.addEventListener('pointerleave',e=>{if(!view.hasPointerCapture(e.pointerId)&&pointers.has(e.pointerId))end(e);});
  view.ondblclick=e=>{
    const n=e.target.closest('[data-node]'),gr=e.target.closest('[data-group]');
    if (n) {
      const input=e.target.closest('header')?.querySelector('input');
      if(input){input.readOnly=false;input.focus();input.select();}
      else if (e.target.tagName==='IMG')fit([byId(n.dataset.node)]);
      return;
    }
    if(gr) {
      const text=prompt('分组名称',selection()[0]?.groupName||'新分组');
      if(text?.trim())change(g=>g.nodes.filter(n=>n.group===gr.dataset.group).forEach(n=>n.groupName=text.slice(0,100)));
      return;
    }
    if(e.target.dataset.edge!==undefined)return remove();
    createMenu(e.clientX,e.clientY,screen(e));
  };
  view.oncontextmenu=e=>{
    if(!movable(e))return;
    e.preventDefault();
    const n=e.target.closest('[data-node]');
    if(n)nodeMenu(byId(n.dataset.node),e.clientX,e.clientY);
    else createMenu(e.clientX,e.clientY,screen(e));
  };
  view.addEventListener('wheel',e=>{
    if(!e.ctrlKey&&!e.metaKey&&e.target.closest('textarea,select,video,audio'))return;
    e.preventDefault();cancelAnimationFrame(flyId);
    if(e.shiftKey||(!e.ctrlKey&&!e.metaKey&&Math.abs(e.deltaX)>1)){
      s.cx+=(e.deltaX||e.deltaY)/s.z;s.cy+=e.shiftKey?0:e.deltaY/s.z;paint(true);
    }else zoom(s.z*Math.exp(-e.deltaY*(e.ctrlKey?.009:.0019)),screen(e));
  },{passive:false});
  view.ondragover=e=>{e.preventDefault();e.dataTransfer.dropEffect='copy';};
  view.ondrop=e=>{
    e.preventDefault();const a=e.dataTransfer.getData('application/x-asset');
    if(a){add([Library.node(Library.find(a))],screen(e));Library.close();}
    else Library.upload([...e.dataTransfer.files],screen(e));
  };
  document.addEventListener('paste',e=>{
    if(!shelf.hidden||!PROJECT||e.target.closest('textarea,input,[contenteditable]')||document.querySelector('dialog[open],.modal-backdrop:not(.hidden),#ops-drawer:not(.hidden)'))return;
    if(e.clipboardData.files.length){e.preventDefault();Library.upload([...e.clipboardData.files],null);}
    else {
      const text=e.clipboardData.getData('text/plain');
      if(text){e.preventDefault();add([{kind:'text',text:text.slice(0,12000)}]);}
    }
  });
  window.addEventListener('keydown',e=>{
    if(e.defaultPrevented||!PROJECT||document.querySelector('dialog[open],.modal-backdrop:not(.hidden),#ops-drawer:not(.hidden)')||e.target.closest('input,textarea,select,video,audio,[contenteditable]'))return;
    if(e.key==='Escape') {
      if(!menu.hidden)hideMenu();
      else if(!shelf.hidden)close();
      else choose();
      return;
    }
    if(!shelf.hidden||drag)return;
    const k=e.key.toLowerCase();
    if(e.metaKey||e.ctrlKey){
      if(k==='a')choose(s.g.nodes.map(n=>n.id));
      else if(k==='z')history(!e.shiftKey);
      else if(k==='g')group();
      else if(k==='d')copy();
      else return;
    }else if(k==='delete'||k==='backspace')remove();
    else if(k==='h'||k==='v')command(k==='h'?'hand':'select');
    else if(k==='0')fit();
    else if(k==='='||k==='+'||k==='-')zoom(s.z*(k==='-'?1/1.2:1.2));
    else if(k===' '&&!e.target.closest('button'))space=true;
    else return;
    e.preventDefault();
  });
  window.addEventListener('keyup',e=>{if(e.code==='Space')space=false;});
  window.addEventListener('blur',()=>{space=false;if(s)flush(s);});
  function hideStage() {
    shelf.hidden=true;
    shelf.querySelectorAll('video,audio').forEach(v=>v.pause());
    shelf.querySelectorAll('.zone').forEach(z=>z.hidden=true);
  }
  function close() {
    if(!Sequences.canLeave())return;
    hideStage();syncAddress();if(s)ui();
  }
  function mark(id) {
    if(!s)return;
    if(id&&!shelf.hidden&&id!==SELECTED_STEP){openStep(id);return;}
    hideStage();selectStep(SELECTED_STEP===id?null:id);
    hideMenu();ui();
  }
  function focus(id,work=true) {
    const el=shelf.querySelector('[data-area="'+id+'"]');
    if(!el)return;
    Library.close();hideMenu();hideStage();
    cards.querySelectorAll('audio,video').forEach(v=>v.pause());
    const key=ACTIVE_SLUG+'/'+id;
    if(work && stageTabs.has(key)&&stageTabs.get(key)!=='work'){
      stageTabs.set(key,'work');renderStageMain(el.firstElementChild,id);
    }
    el.hidden=false;shelf.hidden=false;ui();syncAddress();
    if(Sequences.handles(id))Sequences.mount(el.firstElementChild,id);
    if(id==='key_storyboard')Storyboards.reveal();
    if(id==='short_shots')ShortShots.reveal();
  }
  function render(initial=false) {
    const wasOpen=initial?!!SELECTED_STEP:!shelf.hidden;
    const prev=initial?[]:[...shelf.querySelectorAll('.zone-body')].map(b=>b.scrollTop);
    if (initial||!s||s.slug!==ACTIVE_SLUG) {
      if(s)flush(s);
      cancelAnimationFrame(flyId);Library.close();hideMenu();hideStage();
      drag=null;connecting=null;pointers.clear();selected.clear();hoverEdge=null;
      const cached=sessions.get(ACTIVE_SLUG);
      if(!cached||(!cached.dirty&&!cached.saving&&cached.g.revision!==(PROJECT.canvas.graph?.revision||0))) {
        sessions.set(ACTIVE_SLUG,{slug:ACTIVE_SLUG,g:PROJECT.canvas.graph||seed(),past:[],future:[],busy:new Set(),cx:0,cy:0,z:1,initial:true});
      }
      s=sessions.get(ACTIVE_SLUG);
      s.narrow=view.clientWidth<720;
      try {
        const saved=JSON.parse(localStorage.getItem(cameraKey()));
        if(Array.isArray(saved)&&saved.length===3&&saved.every(Number.isFinite)&&saved[2]>0){
          [s.cx,s.cy,s.z]=saved;s.initial=false;
        }
      }catch{}
    }
    const stage=PROJECT.stages.find(st=>st.id===PROJECT.current_step)||PROJECT.stages[0];
    $('flow-resume').textContent='制作进度　'+String(stage.step_no).padStart(2,'0')+' '+SHORT_STEP_NAMES[stage.id]+' ↗';
    $('flow-resume').onclick=()=>stage.id==='script_beats'?openManuscript():openStep(stage.id);
    $('stage-editors').innerHTML=allStages().filter(st=>PROJECT.stages.includes(st)||['key_storyboard','short_shots','character_bible'].includes(st.id)).map(st=>`<section class="zone" hidden data-area="${st.id}"><div class="zone-editor"></div></section>`).join('');
    shelf.querySelectorAll('.zone').forEach(z=>{
      if(!Sequences.handles(z.dataset.area))renderStageMain(z.firstElementChild,z.dataset.area);
    });
    if(wasOpen&&SELECTED_STEP)focus(SELECTED_STEP,false);else hideStage();
    shelf.querySelectorAll('.zone-body').forEach((b,i)=>b.scrollTop=prev[i]||0);
    draw();
    if (s.initial)fit(s.g.nodes,false);else paint();
  }
  $('flow-locate').onclick=()=>{close();Library.close();fit(relevant());};
  $('flow-progress').onclick=()=>mark(SELECTED_STEP);
  $('stage-details').onclick=()=>SELECTED_STEP==='script_beats'?openManuscript():
    SELECTED_STEP==='character_bible'?Shots.openTrial():openStep(SELECTED_STEP);
  $('board-save').onclick=()=>{
    if(s.error){
      const link=document.createElement('a');link.download=ACTIVE_SLUG+'-画布备份.json';
      link.href=URL.createObjectURL(new Blob([JSON.stringify(s.g)],{type:'application/json'}));link.click();URL.revokeObjectURL(link.href);
    }
    if (!s.g.revision&&!s.saving)s.dirty=true;
    flush();
  };
  $('close-shelf').onclick=close;
  $('flow-scale').onclick=()=>zoom(1);
  $('flow-fit').onclick=()=>{close();fit();};
  $('flow-in').onclick=()=>zoom(s.z*1.2);
  $('flow-out').onclick=()=>zoom(s.z/1.2);
  new ResizeObserver(()=>{
    if(!s||!view.clientWidth)return;
    shelf.classList.toggle('compact',view.clientWidth<740);
    if(s.narrow!==(view.clientWidth<720)) {
      s.narrow=view.clientWidth<720;s.initial=true;
      try {
        const saved=JSON.parse(localStorage.getItem(cameraKey()));
        if(Array.isArray(saved)&&saved.length===3&&saved.every(Number.isFinite)&&saved[2]>0) {
          [s.cx,s.cy,s.z]=saved;s.initial=false;
        }
      }catch{}
    }
    if(s.initial)fit(s.g.nodes,false);else paint();
  }).observe(view);
  function updatePreview() {if(s)Library.refresh();}
  return {render,focus,fit,mark,close,get,settle,forget,restoreNodes,add,change,hideMenu,updatePreview,locateGroup,locateReference,artArchive,
    dirty:()=>[...sessions.values()].some(x=>x.dirty||x.saving)};
})();
