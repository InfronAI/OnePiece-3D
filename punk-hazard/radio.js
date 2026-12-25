(() => {
  'use strict';
  const $ = s => document.querySelector(s);
  const all = s => [...document.querySelectorAll(s)];
  const {cues, chapters} = JSON.parse($('#libretto').textContent);
  const player = $('#program'), seek = $('#seek'), begin = $('#start');
  const home = $('.wave'), current = $('#now'), mode = $('#sync'), info = $('#warning');
  const scene = all('[data-jump]'), lines = all('[data-line]'), tracks = all('[data-track]');
  const duration = +seek.max;
  let active = -1, showing = -2, looping = false, dragging = false, resume = false;
  let pending = null, frame = 0;
  const time = n => String(Math.floor(n / 60)).padStart(2,'0')+':'+String(Math.floor(n % 60)).padStart(2,'0');
  const clock = () => pending ?? player.currentTime;
  const section = n => chapters.reduce((s,c,i) => c[0]<=n ? i : s,0);
  const highlight = (list,i) => list.forEach((x,k) => {
    if (i===k) x.setAttribute('aria-current','true');
    else x.removeAttribute('aria-current');
  });
  function draw(t) {
    const n = Math.min(Math.max(0,t),duration);
    const text = time(n);
    if (!dragging) seek.value = n;
    home.style.setProperty('--ratio',100*n/duration+'%');
    if (current.textContent!==text || !seek.hasAttribute('aria-valuetext')) {
      current.textContent=text;
      seek.setAttribute('aria-valuetext',text+' / '+time(duration));
    }
    const k=section(n);
    if (k!==active) {active=k;highlight(scene,k)}
    let i=cues.findIndex(([a,b]) => a<=n && n<b);
    if (i<0) i=cues.findIndex(([a,b,id])=>id && a>=n && a-n<.064);
    if (i<0 && n-chapters[k][0]<.8) i=cues.findIndex(([a]) => a>=n && a-n<.86);
    if (showing===i) return;
    const s=cues[i], who=$('#who');
    $('.readout').classList.toggle('empty',!s);
    if (s) {
      const r=s[2][0];
      who.dataset.role=r||'';
      who.textContent=r==='K'?'青雉':r==='S'?'赤犬':'声景';
      $('#zh').textContent=s[3];
      $('#ja').textContent=s[4];
    }
    showing=i;
    highlight(lines,i);
  }
  const stop = () => {player.pause();resume=false};
  function play() {
    info.textContent='';
    player.play().catch(e=>{
      if (e.name!=='AbortError') info.textContent='播放未能开始。请再按一次播放，或在下方下载音频。';
    });
  }
  function jump(t,run) {
    t=Math.min(duration,Math.max(t,0));
    if (player.readyState>0) {
      pending=null;
      player.currentTime=t;
    } else pending=t;
    draw(t);
    if (run) play();
  }
  function tick() {
    if (dragging || pending!==null) return;
    const n=player.currentTime;
    if (looping && active>=0 && n>=(chapters[active+1]?.[0]??duration)-.008 && !player.paused)
      jump(chapters[active][0],true);
    else draw(n);
  }
  function animate() {
    cancelAnimationFrame(frame);
    tick();
    if (!player.paused && !document.hidden) frame=requestAnimationFrame(animate);
  }
  function toggle() {
    if (!player.paused) stop();
    else {
      if (clock()>=duration-.012) jump(0,false);
      play();
    }
  }
  function status() {
    begin.classList.toggle('playing',!player.paused);
    begin.setAttribute('aria-label',player.paused?'播放':'暂停');
    if (!dragging) animate();
  }
  for (const audio of all('audio')) audio.addEventListener('play',()=>{
    for (const other of all('audio')) if (other!==audio && !other.paused) other.pause();
  });
  $('.deck').hidden=false;
  player.controls=false;
  player.addEventListener('play',status);
  player.addEventListener('pause',status);
  player.addEventListener('timeupdate',tick);
  player.addEventListener('loadedmetadata',()=>{if (pending!==null) jump(pending,false)});
  player.addEventListener('error',()=>{info.textContent='找不到这一版音频，请保留解压后的 sound 目录。'});
  player.addEventListener('ended',()=>{if(looping)jump(chapters[active][0],true);else draw(duration)});
  document.addEventListener('visibilitychange',animate);
  begin.addEventListener('click',toggle);
  mode.addEventListener('click',()=>{
    looping=!looping;
    mode.setAttribute('aria-pressed',String(looping));
  });
  $('#next').addEventListener('click',()=>jump(chapters[(active+1)%chapters.length][0],true));
  $('#prev').addEventListener('click',()=>jump(chapters[Math.max(0,active-1)][0],true));
  seek.addEventListener('pointerdown',e=>{
    dragging=true;
    resume=!player.paused;
    player.pause();
    seek.setPointerCapture(e.pointerId);
  });
  seek.addEventListener('input',()=>{if (dragging) draw(+seek.value);else jump(+seek.value,false)});
  function commit() {
    if (!dragging) return;
    dragging=false;
    jump(+seek.value,resume);
    resume=false;
  }
  for (const event of ['change','pointerup','pointercancel','lostpointercapture','blur'])
    seek.addEventListener(event,commit);
  for (const b of all('[data-sec]')) b.addEventListener('click',()=>{
    const n=+b.dataset.sec;
    jump(n,true);
  });
  for (const b of tracks) b.addEventListener('click',()=>{
    if (b.getAttribute('aria-pressed')==='true') return;
    const running=!player.paused, t=clock();
    player.pause();
    pending=t;
    for (const opt of tracks) opt.setAttribute('aria-pressed',String(opt===b));
    player.src='sound/'+b.dataset.track;
    player.load();
    draw(t);
    if (running) play();
  });
  function latest(t){
    if(showing>=0 && cues[showing][2])return cues[showing];
    const spoken=cues.filter(([a,b,k])=>k && a<=t+.03);
    return spoken.at(-1) || cues.find(([a,b,k])=>k);
  }
  $('#replay').addEventListener('click',()=>{
    const line=latest(clock());
    jump(line[0],true);
  });
  $('#voices').addEventListener('click',e=>{
    const v=$('.transcript').classList.toggle('only');
    e.currentTarget.setAttribute('aria-pressed',String(v));
  });
  document.addEventListener('keydown',e=>{
    if (!e.defaultPrevented && !e.altKey && !e.metaKey && !e.ctrlKey && e.code==='KeyV' &&
        !e.target.closest('input,textarea,select,[contenteditable]') && !e.repeat) {
      e.preventDefault();
      tracks[tracks[0].getAttribute('aria-pressed')==='true'?1:0].click();
      return;
    }
    if (e.defaultPrevented || e.altKey || e.metaKey || e.ctrlKey ||
        e.target.closest('input,button,a,audio,summary,textarea,select')) return;
    if (e.code==='Space') {e.preventDefault();toggle()}
    if (e.key==='ArrowRight'||e.key==='ArrowLeft') {
      e.preventDefault();
      jump(clock()+(e.key==='ArrowRight'?5:-5),false);
    }
  });
  function address(initial) {
    const key=location.hash.slice(1).split('/')[0];
    const ch=chapters.find(q=>q[1]===key);
    const cue=key && cues.find(x=>x[2] && x[2]===key.toUpperCase());
    if (ch || cue || initial) jump(ch ? ch[0] : cue ? cue[0] : 0,false);
  }
  window.addEventListener('hashchange',()=>address(false));
  const mix = new URLSearchParams(location.search).get('mix');
  if(mix) {
    const target={first:'FirstCast',cast:'TenDays-Cast',fx:'-FX.mp3'}[mix];
    if (target) tracks.find(b=>b.dataset.track.includes(target))?.click();
  }
  address(true);
})();

// A second, short tape for instant one-line auditions. The native play button
// plays the complete sequence. A line button stops at the end of that reading.
(() => {
  const tape = document.getElementById('pair-tape');
  const choices = document.getElementById('cast-options');
  const tags = Array.from(choices.querySelectorAll('[data-compare]'));
  const marks = JSON.parse(document.getElementById('marks').textContent);
  const note = document.getElementById('focus-line');
  const prompt = note.textContent;
  let target=-1, lit=-1, pending=-1, timer=0, request=0;
  function highlight(i) {
    if (lit===i) return;
    lit=i;
    for (const [j,element] of tags.entries()) {
      if (i===j) element.setAttribute('aria-current','true');
      else element.removeAttribute('aria-current');
    }
    if(i>=0){
      const row=tags[i].closest('li');
      const detail=i%2===1 ? row.dataset.note : row.querySelector('p').textContent;
      note.textContent=row.querySelector('b').textContent+' · '+tags[i].textContent+'　'+detail;
    } else if(tape.ended) note.textContent=prompt;
  }
  function update() {
    clearTimeout(timer);
    if (pending>=0 || tape.seeking || tape.paused) return;
    const t=tape.currentTime;
    if (target>=0) {
      const [, ,start,end]=marks[target];
      if (t<start-.08 || t>end+.45) target=-1;
      else if(t>=end-.008) {
        target=-1;
        tape.pause();
        highlight(-1);
        return;
      } else {
        highlight(target);
        timer=setTimeout(update,Math.max(16,(end-t)*1000/tape.playbackRate));
        return;
      }
    }
    const i=marks.findIndex(([, ,a,b])=>a<=t && t<b);
    highlight(i);
    const next=i<0 ? marks.find(([, ,a])=>a>t)?.[2] : marks[i][3];
    if(next) timer=setTimeout(update,Math.max(16,(next-t)*1000/tape.playbackRate));
  }
  function seek() {
    if (pending===-1 || tape.readyState===0) return;
    target=pending;
    pending=-1;
    tape.currentTime=marks[target][2];
  }
  tags.forEach((button,i)=>button.addEventListener('click',()=>{
    if(!tape.paused && target===i) {tape.pause();return}
    const id=++request;
    pending=i;
    seek();
    highlight(i);
    tape.play().catch(e=>{
      if(id!==request || e.name==='AbortError')return;
      note.textContent='无法播放试听，请直接打开纯人声 MP3。';
    });
  }));
  tape.addEventListener('loadedmetadata',seek);
  for(const event of ['timeupdate','seeked','playing','ratechange']) tape.addEventListener(event,update);
  tape.addEventListener('pause',()=>{
    if(!tape.paused) return;
    target=pending=-1;
    clearTimeout(timer);
    highlight(-1);
  });
  tape.addEventListener('ended',()=>{ note.textContent=prompt });
  choices.hidden=false;
})();

// Independent audition reels. Switching speakers stops the other sources.
for (const room of document.querySelectorAll('.close-mic')) {
  const tape=room.querySelector('audio');
  const rows=JSON.parse(room.querySelector('script').textContent);
  const keys=Array.from(room.querySelectorAll('[data-sample]'));
  const note=room.querySelector('.solo-text');
  let selection=null, wait=null, timer=0, previous=null;
  function show(row) {
    if (!row || previous===row) return;
    previous=row;
    note.querySelector('strong').textContent=row[3];
    note.querySelector('[lang="ja"]').textContent=row[4];
  }
  function update() {
    clearTimeout(timer);
    if(tape.seeking || wait) return;
    const t=tape.currentTime;
    const row = rows.find(([a,b]) => t>=a-.007 && t<b);
    if(selection && (t<selection[0]-.085 || t>selection[1]+.35))selection=null;
    if(selection && t>=selection[1]-.008) {
      selection=null;
      tape.pause();
      return;
    }
    show(row);
    for (const key of keys) {
      if(!tape.paused && row && row[2]===key.dataset.sample)key.setAttribute('aria-current','true');
      else key.removeAttribute('aria-current');
    }
    const next=row?row[1]:rows.find(([a])=>a>t)?.[0];
    if(next && !tape.paused)timer=setTimeout(update,Math.max(12,(next-t)*1000/tape.playbackRate));
  }
  function cue() {
    if (!wait || !tape.readyState) return;
    selection=wait;
    wait=null;
    tape.currentTime=selection[0];
    show(selection);
  }
  for(const key of keys)key.addEventListener('click',()=>{
    const row=rows.find(r=>r[2]===key.dataset.sample);
    if(selection===row && !tape.paused){tape.pause();return}
    wait=row;
    cue();
    tape.play().catch(err=>{
      if(err.name!=='AbortError')note.querySelector('strong').textContent='无法播放，请打开单人试音文件。';
    });
  });
  tape.addEventListener('loadedmetadata',cue);
  tape.addEventListener('pause',()=>{ if(tape.paused){wait=selection=null;update()} });
  for(const e of ['playing','timeupdate','seeked','ratechange'])tape.addEventListener(e,update);
  room.querySelector('.isolates').hidden=false;
}
