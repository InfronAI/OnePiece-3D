(() => {
  const $ = s => document.querySelector(s);
  const film=$('#drift');
  const {locations,shots,max}=JSON.parse($('#cueData').textContent);
  const select=$('#cut');
  const subtitles=$('#days');
  const clips=[...document.querySelectorAll('[data-cue]')];
  const loop=$('#repeat'),feedback=$('.screen-error');
  const survey=$('#survey');
  let shot=-1,repeat=false,pending=null,animation=0;
  function highlight(t) {
    const s=shots.reduce((n,[start],i)=>t>=start-.00002?i:n,0);
    if (s===shot)return;
    shot=s;
    $('#label').textContent=shots[s][1].split('　').at(-1);
    $('#n').textContent=String(s+1).padStart(2,'0');
    select.value=String(s);
    clips.forEach((b,k)=>{
      if(k===s)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current');
    });
  }
  const link=()=>{
    const i=Number(location.hash.slice(1));
    if(Number.isInteger(i)&&i>=1&&i<=shots.length) jump(i-1,false);
  };
  function update() {
    if(pending!==null || film.seeking)return;
    const t=film.currentTime;
    if(!film.paused && repeat && shot>=0 && t>=(shots[shot+1]?.[0]??max)-.009) jump(shot,true);
    else highlight(t);
  }
  function tick() {
    cancelAnimationFrame(animation);
    update();
    if(!film.paused&&!document.hidden)animation=requestAnimationFrame(tick);
  }
  function jump(i,play) {
    const k=(i+shots.length)%shots.length;
    highlight(shots[k][0]);
    if(film.readyState===0) pending=k;
    else {
      pending=null;
      film.currentTime=shots[k][0];
    }
    if(play) {
      feedback.textContent='';
      film.play().catch(e=>{
        if(e.name!=='AbortError')feedback.textContent='请按播放器上的播放键继续，或下载影片。';
      });
    }
  }
  select.addEventListener('change',()=>jump(Number(select.value),!film.paused));
  $('#left').onclick=()=>jump(shot-1,!film.paused);
  $('#right').onclick=()=>jump(shot+1,!film.paused);
  loop.onclick=()=>{
    repeat=!repeat;
    loop.setAttribute('aria-pressed',String(repeat));
  };
  clips.forEach(b=>b.onclick=()=>{
    jump(Number(b.dataset.cue),true);
    film.scrollIntoView({block:'center'});
  });
  film.addEventListener('play',tick);
  film.addEventListener('timeupdate',update);
  film.addEventListener('seeked',()=>highlight(film.currentTime));
  film.addEventListener('loadedmetadata',()=>{if(pending!==null)jump(pending,false)});
  film.addEventListener('ended',()=>{if(repeat)jump(shot,true)});
  film.addEventListener('error',()=>feedback.textContent='无法载入影片。请保留 world 目录，或直接打开 MP4。');
  if ('VTTCue' in window) {
    const cc=film.addTextTrack('subtitles','日次','zh');
    function apply() {
      const index=Number(subtitles.value);
      cc.mode='hidden';
      while(cc.cues?.length)cc.removeCue(cc.cues[0]);
      for (const [a,...text] of locations) if(index>=0){
         let cue=new VTTCue(a+.28,a+3.56,text[index]);
         cue.position=7;
         cue.align='start';
         cue.line=8;
         cue.snapToLines=false;
         cc.addCue(cue);
      }
      cc.mode=index>=0?'showing':'disabled';
    }
    function activate(){
      // Safari can expose both embedded mov_text streams. Use one set of titles.
      for (const track of Array.from(film.textTracks))
        if(track!==cc && (track.kind==='captions'||track.kind==='subtitles'))track.mode='disabled';
      apply();
    }
    subtitles.onchange=activate;
    film.addEventListener('loadedmetadata',activate);
    film.textTracks.addEventListener('addtrack',e=>{if(e.track!==cc)activate()});
    activate();
  } else $('.captions').hidden=true;
  survey.oninput=()=>{
    const ratio=survey.value+'%';
    const chart=survey.closest('.chart');
    chart.style.setProperty('--edge-line',ratio);
    const tags=chart.querySelectorAll('b');
    const threshold=tags[0].offsetWidth+29;
    const boundary=chart.clientWidth*Number(survey.value)/100;
    tags[0].style.visibility=boundary<threshold?'hidden':'visible';
    tags[1].style.visibility=chart.clientWidth-boundary<threshold?'hidden':'visible';
    survey.setAttribute('aria-valuetext','第一日占 '+ratio);
  };
  survey.oninput();
  window.addEventListener('resize',survey.oninput);
  highlight(0);link();
  window.addEventListener('hashchange',link);
  document.addEventListener('visibilitychange',tick);
})();
