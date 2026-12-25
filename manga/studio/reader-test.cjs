/* Offline unit test. Simulate media events without making a network request or producing sound. */
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const {pathToFileURL}=require('node:url');
const {JSDOM,VirtualConsole}=require('jsdom');
const input=path.resolve(__dirname,'../index.html');
const problems=[];
const c=new VirtualConsole();
c.on('jsdomError',e=>problems.push(e.message));
const dom=new JSDOM(fs.readFileSync(input,'utf8'),{
  runScripts:'dangerously',virtualConsole:c,url:pathToFileURL(input).href,
  beforeParse(w){
    w.scrollTo=()=>{};
    const h=w.HTMLMediaElement.prototype;
    Object.defineProperties(h,{
      paused:{get(){return !this._playing}},
      readyState:{get(){return this.src?1:0}},
      currentTime:{get(){return this._time||0},set(x){this._time=x}},
      play:{async:true,value(){this._playing=true;this.dispatchEvent(new w.Event('playing'));return Promise.resolve()}},
      pause:{value(){this._playing=false;this.dispatchEvent(new w.Event('pause'))}}
    });
    w.HTMLDialogElement.prototype.showModal=function(){this.setAttribute('open','')};
    w.HTMLDialogElement.prototype.close=function(){this.removeAttribute('open')};
  }
});
const {window:w}=dom,d=w.document,$=id=>d.getElementById(id),audio=$('sound');
function good(){assert.deepEqual(problems,[])}
function click(id){assert.ok($(id),id);$(id).click();good()}
function key(s){d.body.dispatchEvent(new w.KeyboardEvent('keydown',{key:s,bubbles:true}));good()}
function mix(code){$('mix').value=code;$('mix').dispatchEvent(new w.Event('change'));good()}
function time(t){audio.currentTime=t;audio.dispatchEvent(new w.Event('timeupdate'));good()}
function folio(n){
    if($('pop').open)click('close');
    click('shelf');$('inside').querySelector('[data-go="'+n+'"]').click();good();
    assert.ok($('num').textContent.startsWith(String(n).padStart(2,'0')));
    assert.equal($('pop').open,false);
}
const cache=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../dialogue/cast.json'),'utf8'));
const manuscript=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../dialogue/book.json'),'utf8'));
function plate(book,jp){
 const no=parseInt($('num').textContent,10);
 const p=book.pages[no-1];
 const svg=$('openZoom').querySelector('svg');
 const text=svg.textContent.replace(/\s/g,'');
 assert.equal(svg.classList.contains('japan'),jp);
 for(const name of p.lines)assert.ok(text.includes(book.words[name][jp?'ja':'zh'].replace(/\s/g,'')),name);
 assert.equal($('lines').children.length,p.lines.length);
 assert.equal($('synopsis').textContent,p.note);
}
try{
    good();
    assert.equal(audio.paused,true);
    assert.equal($('mix').value,'Cast');
    click('single');assert.equal(audio.paused,false);time(14.81);assert.equal(audio.paused,true);
    click('start');plate(cache,false);
    click('play');time(156.4);assert.equal(w.location.hash,'#p01');
    mix('JP');assert.equal(audio.currentTime,156.4);plate(manuscript,false);
    mix('Field');assert.equal(audio.currentTime,156.4);mix('Action');assert.equal(audio.currentTime,0);
    time(12.3);mix('Cast');assert.equal(audio.currentTime,156.4);
    click('play');assert.ok(audio.paused);
    let lines=0;
    for (const p of cache.pages){
        folio(p.no);plate(cache,false);
        if(!$('translation').hidden){key('j');plate(cache,true);key('j');plate(cache,false)}
        for(const k of p.lines){
            const word=cache.words[k];
            d.querySelector('[data-line="'+k+'"]').click();good();
            assert.ok(audio.src.endsWith('HalfStep_Cast.mp3'));assert.ok(!audio.paused);
            assert.ok(Math.abs(audio.currentTime-word.start+.025)<.0001);
            time(word.end+.01);assert.ok(audio.paused);
            lines++;
        }
        click('segment');assert.equal(audio.currentTime,p.a);
        time(p.b+.01);assert.ok(audio.paused);assert.equal(w.location.hash,'#p'+String(p.no).padStart(2,'0'));
        mix('JP');plate(manuscript,false);mix('Cast');plate(cache,false);
    }
    assert.equal(lines,31);
    folio(14);click('battle');assert.equal(audio.currentTime,133.7);
    time(151.83);assert.ok(audio.paused);click('openZoom');click('zLang');plate(cache,true);
    assert.ok($('enlarge').querySelector('svg').classList.contains('japan'));
    click('zLetter');assert.ok(d.body.classList.contains('plain'));click('zNext');plate(cache,true);
    click('zLetter');click('zLang');click('close');
    folio(19);click('battle');assert.equal(audio.currentTime,151.82);
    time(210.39);assert.ok(audio.paused);
    mix('JP');click('sources');
    $('inside').querySelector('[data-cast="K7"]').click();good();assert.ok(audio.src.endsWith('HalfStep_Cast.mp3'));
    assert.ok(!audio.paused);
    click('sample');assert.equal($('mix').value,'Action');assert.ok(!audio.paused);
    click('sources');click('livePlay');assert.equal($('mix').value,'Cast');assert.equal(audio.currentTime,0);
    click('play');click('people');assert.equal($('inside').querySelectorAll('img').length,4);
    click('close');click('home');assert.ok(!$('hero').hidden);good();
    console.log('Two scripts, 24 folios each, 31 in-context line auditions, four mixes, cut boundaries, manual zoom, no automatic page changes.');
}finally{w.close()}
