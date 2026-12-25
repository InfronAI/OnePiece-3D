'use strict';
const toggle = document.querySelector('#locale');
function setBilingual(value) {
  document.documentElement.toggleAttribute('data-bilingual', value);
  toggle.setAttribute('aria-pressed', String(value));
}
setBilingual(new URLSearchParams(location.search).get('lang')==='both');
toggle.addEventListener('click', () => {
  const on = toggle.getAttribute('aria-pressed')!=='true';
  // Pin a visible line or plate, even when many earlier chapters change their height.
  const edge = Math.max(0, ribbon.getBoundingClientRect().bottom) + 12;
  const candidates=[...document.querySelectorAll('.story .print,.chapter-head,.story .prose>*')];
  const pinned=candidates.map(el=>[el,el.getBoundingClientRect()])
    .filter(([,r])=>r.bottom>=edge && r.top<innerHeight)
    .sort(([,a],[,b])=>Math.abs(a.top-edge)-Math.abs(b.top-edge))[0];
  setBilingual(on);
  if (pinned) {
    const shift=pinned[0].getBoundingClientRect().top-pinned[1].top;
    if(Math.abs(shift)>.25) scrollBy({top:shift,behavior:'instant'});
  }
  trackReading();
  try {
    const url = new URL(location.href);
    if (on) url.searchParams.set('lang','both'); else url.searchParams.delete('lang');
    history.replaceState(null, '', url);
  } catch {}
});
const toc = document.querySelector('#toc');
document.addEventListener('click', e => {
  if (!toc.contains(e.target) || e.target.closest('#toc a')) toc.open = false;
});
document.addEventListener('keydown', e => {
  if (e.key==='Escape' && toc.open) {
    toc.open=false;
    toc.querySelector('summary').focus();
  }
});
const dialog = document.querySelector('#plate');
const panel = dialog.querySelector('.full-image');
if (typeof dialog.showModal==='function') {
  document.querySelectorAll('[data-art]').forEach(a => a.addEventListener('click', e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    const img = new Image();
    img.alt = a.querySelector('img').alt;
    img.src=a.querySelector('img').src;
    panel.classList.remove('detail');
    panel.replaceChildren(img);
    dialog.showModal();
    dialog.dispatchEvent(new CustomEvent('selectplate',{detail:a}));
    panel.scrollTo(0,0);
  }));
  panel.addEventListener('click', e => {
    if (e.target===panel) { dialog.close(); return; }
    const bb=panel.getBoundingClientRect();
    const pic=e.target.getBoundingClientRect();
    const x=(e.clientX-pic.x)/pic.width, y=(e.clientY-pic.y)/pic.height;
    if (panel.classList.toggle('detail')) {
      panel.scrollTo(x*e.target.offsetWidth-(e.clientX-bb.x),y*e.target.offsetHeight-(e.clientY-bb.y));
    }
  });
  dialog.addEventListener('close',()=>panel.replaceChildren());
}

// Preserve the visible chapter when switching languages or opening an overlong menu.
const ribbon=document.querySelector('.strip');
const overline=ribbon.querySelector('.lede');
const initialTitle=overline.innerHTML;
const initials=[...toc.querySelectorAll('a')];
const parts=initials.map(a=>document.getElementById(a.hash.slice(1)));
const list=toc.querySelector('ol');
let marked=-1;
function fitMenu() {
  const top=toc.querySelector('summary').getBoundingClientRect().bottom+6;
  const room=innerHeight-top-16;
  if(room<130 && top>92) ribbon.scrollIntoView({block:'start'});
  list.style.setProperty('--room',Math.max(80,innerHeight-toc.querySelector('summary').getBoundingClientRect().bottom-22)+'px');
}
function trackReading() {
  if(toc.open) {fitMenu();return}
  const x=ribbon.getBoundingClientRect().top;
  let now=-1;
  if (x<1) {
    const limit=Math.max(ribbon.offsetHeight+16,innerHeight*.35);
    for(let i=0;i<parts.length;i++) {
      if(parts[i].getBoundingClientRect().top>limit) break;
      now=i;
    }
  }
  if(marked===now) return;
  if(marked!==-1) initials[marked].removeAttribute('aria-current');
  marked=now;
  overline.classList.toggle('current',marked!==-1);
  if(marked===-1) {overline.innerHTML=initialTitle;return}
  const anchor=initials[now];
  anchor.setAttribute('aria-current','location');
  const marker=document.createElement('span');
  marker.textContent=anchor.querySelector('em').textContent;
  overline.replaceChildren(marker,'　'+anchor.querySelector('span').textContent+' · '+anchor.querySelector('b').textContent);
}
toc.addEventListener('toggle',()=>{
  if(!toc.open) {trackReading();return}
  fitMenu();
  const link=initials[marked];
  list.scrollTop=link?link.offsetTop-(list.clientHeight-link.offsetHeight)/2:0;
});
window.addEventListener('resize',trackReading);
window.addEventListener('scroll',trackReading,{passive:true});
window.addEventListener('pageshow',trackReading);
trackReading();
