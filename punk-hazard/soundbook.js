'use strict';
/* Only the transport changes during playback. Reading and enlarging a still are independent. */
(() => {
  const doc = document;
  const el = id => doc.getElementById(id);
  const recordings = el('reader-library');
  const media = recordings ? JSON.parse(recordings.textContent) : null;
  const player = el('reader-player'), audio = el('reader-record');
  const transport = el('reader-toggle'), seek = el('reader-scrub'), clock = el('reader-clock');
  const artist = el('reader-title');
  const buttons = [...doc.querySelectorAll('button[data-sound]')];
  // Leave the single audio element in the document when its controls enter a modal.
  player.before(audio);
  let owner = null;
  let ticket = 0;
  const label = s => String(Math.floor(s/60)).padStart(2,'0') + ':' + String(Math.floor(s%60)).padStart(2,'0');
  function draw() {
    const duration = Number.isFinite(audio.duration) && audio.readyState >= 1 ? audio.duration : 0;
    const time = Number.isFinite(audio.currentTime) ? audio.currentTime : 0;
    seek.disabled = !duration;
    seek.max = duration || 1;
    seek.value = time;
    const elapsed = Math.min(Math.floor(time+.0001),Math.round(duration));
    clock.textContent = label(elapsed) + ' / ' + (duration ? label(Math.round(duration)) : '--:--');
    seek.setAttribute('aria-valuetext',clock.textContent);
  }
  const copies = new Map();
  function syncButton(button) {
    const alt=copies.get(button);
    if (!alt) return;
    for (const key of ['aria-label','aria-pressed']) alt.setAttribute(key,button.getAttribute(key));
  }
  function mark() {
    const playing = !!owner && !audio.paused && !audio.ended;
    transport.setAttribute('aria-pressed',String(playing));
    transport.setAttribute('aria-label',playing ? '暂停' : '播放');
    if (owner) {
      owner.setAttribute('aria-pressed',String(playing));
      owner.setAttribute('aria-label',(playing?'暂停':'播放')+owner.dataset.description);
      syncButton(owner);
    }
  }
  function release() {
    if (owner) {
      owner.setAttribute('aria-pressed','false');
      owner.setAttribute('aria-label','播放'+owner.dataset.description);
      syncButton(owner);
    }
    owner=null;
  }
  function close(returnToButton=false) {
    const current=owner;
    ticket++;
    audio.pause();
    if (audio.readyState) audio.currentTime=0;
    release();
    player.hidden=true;
    doc.body.classList.remove('has-sound');
    if (returnToButton && current) (copies.get(current)||current).focus({preventScroll:true});
    mark();
  }
  function report() {
    if (!owner) return;
    artist.textContent='播放未成功，请重试或用浏览器打开画册';
    mark();
  }
  function play() {
    const id=++ticket;
    if (!owner) return;
    artist.textContent=owner.dataset.description;
    const promise=audio.play();
    if (promise) promise.catch(error=>{
      if (id===ticket && error.name!=='AbortError') report();
    });
    mark();
  }
  function toggle() {
    if (!owner) return;
    if (audio.paused) play();
    else { ticket++; audio.pause(); mark(); }
  }
  function activate(button) {
    if (owner===button) { toggle();return; }
    ticket++;
    audio.pause();
    release();
    owner=button;
    const key=button.dataset.sound;
    audio.src=media ? media[key] : key;
    player.hidden=false;
    doc.body.classList.add('has-sound');
    draw();
    play();
  }
  buttons.forEach(button=>button.addEventListener('click',()=>activate(button)));
  transport.addEventListener('click',toggle);
  el('reader-close').addEventListener('click',e=>close(e.detail===0));
  el('reader-repeat').addEventListener('click',()=>{
    if (audio.readyState) audio.currentTime=0;
    play();
  });
  seek.addEventListener('input',()=>{
    if (!owner || !audio.readyState) return;
    audio.currentTime=Math.min(audio.duration,Number(seek.value));
    draw();
  });
  for (const event of ['durationchange','loadedmetadata','timeupdate','seeked']) audio.addEventListener(event,draw);
  for (const event of ['pause','playing','play']) audio.addEventListener(event,mark);
  audio.addEventListener('ended',()=>{
    if (!audio.ended || !owner) return;
    // A sentence always ends here. There is never a second, unintended line.
    if (owner.classList.contains('says')) close(doc.activeElement===transport);
    else {mark();draw();}
  });
  audio.addEventListener('error',report);
  doc.addEventListener('keydown',event=>{
    if (!owner || event.defaultPrevented || event.altKey || event.metaKey || event.ctrlKey) return;
    if (event.code==='Space' && !event.target.closest('input,button,a,summary,dialog,textarea,select')) {
      event.preventDefault();
      if (!event.repeat) toggle();
    }
  });
  // Opening an illustration is always an explicit reader action. The sidebar mirrors
  // the printed dialogue for that page. Audio never opens, changes or scrolls a plate.
  const plate=el('plate');
  const reference=doc.querySelector('.cast-notes');
  const actors=[
    {key:'K',name:'子安武人',part:'青雉',sample:'第 4 条「壮年」',agency:'T’s Factory',width:356,height:390},
    {key:'S',name:'立木文彦',part:'赤犬',sample:'「セリフ1」',agency:'大沢事務所',width:456,height:250}
  ];
  doc.addEventListener('click',e=>{
    if (owner && e.target.closest('.cast-notes a')) {ticket++;audio.pause();mark();}
  });
  const margin=doc.createElement('aside');
  const hide=doc.createElement('button');
  let agency=null;
  let resize=null;
  let opener=null;
  const button=(cls,text,click)=>{
    const el=doc.createElement('button');
    el.type='button';
    el.className=cls;
    el.textContent=text;
    el.addEventListener('click',click);
    return el;
  };
  // A public demo stays inside the original agency page. The book never requests
  // either site until the reader selects a name. No demo is saved, routed to the
  // local audio element, mixed with a scene or used as a model input.
  function dismissAgency(back=false) {
    if (!agency) return;
    if (resize) {resize.disconnect();resize=null;}
    agency.remove();
    agency=null;
    margin.classList.remove('agency-mode');
    plate.classList.remove('agency-open');
    if (back && opener) opener.focus({preventScroll:true});
    opener=null;
  }
  function studioButtons(selected=null) {
    const row=doc.createElement('div');
    row.className='studio-buttons';
    row.setAttribute('role','group');
    row.setAttribute('aria-label','原版声优公开样音，联网试听');
    if (!selected) {
      const tag=doc.createElement('span');
      tag.textContent='声优样音';
      const small=doc.createElement('small');
      small.textContent='联网试听';
      tag.append(small);
      row.append(tag);
    }
    for (const actor of actors) {
      const name=(selected?actor.part+' · ':'')+actor.name;
      const item=button('role'+actor.key,name,e=>{
        if (actor===selected) return;
        openAgency(actor,selected?opener:e.currentTarget);
      });
      item.setAttribute('aria-label',actor.part+' · '+actor.name+'，在线听事务所样音');
      if(selected) item.setAttribute('aria-pressed',String(selected===actor));
      row.append(item);
    }
    return row;
  }
  function openAgency(actor,returnFocus) {
    dismissAgency();
    if (owner) {ticket++;audio.pause();mark();}
    opener=returnFocus;
    agency=doc.createElement('section');
    agency.className='agency-panel';
    agency.setAttribute('aria-label','原版声优试听');
    const toolbar=doc.createElement('div');
    toolbar.className='agency-back';
    const back=button('back-reader','‹  返回对白',()=>dismissAgency(true));
    const link=reference.querySelector('a.role'+actor.key).cloneNode(false);
    link.textContent='打开原站 ↗';
    toolbar.append(back,link);
    const title=doc.createElement('h3');
    title.textContent='原版声优试听';
    const detail=doc.createElement('p');
    detail.textContent=actor.agency+'　请点'+actor.sample+'的播放键。';
    const meta=doc.createElement('p');
    meta.textContent='下方为事务所公开样音，台词与本篇不同。两位声优未参与本篇配音。';
    const wrap=doc.createElement('div');
    wrap.className='studio-window';
    const web=doc.createElement('iframe');
    web.title=actor.name+' · '+actor.agency+'公开样音';
    web.setAttribute('sandbox','allow-scripts allow-same-origin');
    web.setAttribute('allow',"autoplay 'none'; camera 'none'; microphone 'none'; geolocation 'none'");
    web.referrerPolicy='no-referrer';
    web.src=link.href;
    const tip=doc.createElement('p');
    tip.className='agency-tip';
    tip.textContent='原站需要联网。若控件无法显示，请点「打开原站」。';
    agency.append(toolbar,title,meta,studioButtons(actor),detail,wrap,tip);
    margin.append(agency);
    margin.classList.add('agency-mode');
    plate.classList.add('agency-open');
    wrap.append(web);
    // Some agency pages have a minimum width. Fit the entire player, including its controls.
    const fit=()=>{
      const width=wrap.clientWidth;
      if(!width) return;
      const scale=Math.min(1,width/actor.width);
      web.style.width=Math.max(actor.width,width)+'px';
      web.style.height=actor.height+'px';
      web.style.transform='scale('+scale+')';
      wrap.style.height=Math.ceil(actor.height*scale)+'px';
    };
    fit();
    if ('ResizeObserver' in window) {resize=new ResizeObserver(fit);resize.observe(wrap);}
    margin.scrollTop=0;
    back.focus({preventScroll:true});
  }
  margin.className='plate-text';
  margin.setAttribute('aria-label','本章配音');
  hide.type='button';
  hide.className='plate-mode';
  plate.append(margin,hide);
  function sidebar(enabled) {
    if(!enabled) dismissAgency();
    margin.hidden=!enabled;
    plate.classList.toggle('with-page',enabled);
    hide.textContent=enabled?'只看画稿':'看画听音';
    hide.setAttribute('aria-expanded',String(enabled));
  }
  function makeCopy(original) {
    const c=original.cloneNode(true);
    c.removeAttribute('data-sound');
    c.addEventListener('click',()=>activate(original));
    copies.set(original,c);
    return c;
  }
  hide.addEventListener('click',()=>sidebar(margin.hidden));
  plate.addEventListener('selectplate',e=>{
    const chapter=e.detail.closest('.chapter');
    const section=chapter || el('wharf');
    const header=doc.createElement('div');
    header.className='plate-top';
    const when=section.querySelector('.when').cloneNode(true);
    const heading=section.querySelector('h2').cloneNode(true);
    const source=chapter ? section.querySelector('.read-scene') : doc.querySelector('.listen-here .read-all');
    if (!chapter) {
      when.textContent='青雉　/　赤犬';
      heading.textContent='第十日的汽笛';
    }
    if (source===owner) mark();
    copies.clear();
    header.append(when,heading,makeCopy(source));
    margin.replaceChildren(header);
    const sheet=doc.createElement('div');
    sheet.className='sheet-copy';
    const dialogues=section.querySelectorAll('.says');
    if (dialogues.length) {
      for (const row of dialogues) sheet.append(makeCopy(row));
    } else {
      for (const p of section.querySelectorAll('.prose>p')) sheet.append(p.cloneNode(true));
    }
    const note=doc.createElement('small');
    note.textContent=dialogues.length?'点一句台词听日语合成试配':'本章无对白，可听配乐与音效';
    if (reference) margin.append(studioButtons());
    margin.append(sheet,note);
    plate.append(player);
    sidebar(true);
    margin.scrollTop=0;
    sheet.scrollTop=0;
    if (owner) mark();
  });
  plate.addEventListener('close',()=>{
    dismissAgency();
    copies.clear();
    margin.replaceChildren();
    audio.after(player);
  });

  window.addEventListener('pagehide',()=>{dismissAgency();ticket++;audio.pause()});
})();
