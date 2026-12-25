/* Exercise player logic without launching a browser or playing either soundtrack. */
const {JSDOM,VirtualConsole}=require('jsdom');
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'..');
const read=file=>fs.readFileSync(path.join(root,file),'utf8');
const fixture=(query,wide=true)=>{
 const errors=[],vc=new VirtualConsole();
 vc.on('jsdomError',e=>errors.push(e.message));
 const dom=new JSDOM(read('index.html'),{virtualConsole:vc,runScripts:'outside-only',
   pretendToBeVisual:true,url:pathToFileURL(root+'/index.html').href+'?'+query});
 const w=dom.window;
 w.matchMedia=text=>({matches:text.includes('min-width')?wide:!wide,addEventListener(){}});
 w.HTMLCanvasElement.prototype.getContext=()=>new Proxy({},{get:()=>()=>{}});
 w.HTMLElement.prototype.scrollIntoView=()=>{};
 w.HTMLMediaElement.prototype.pause=w.HTMLMediaElement.prototype.load=()=>{};
 w.HTMLMediaElement.prototype.play=async()=>{};
 for(const file of ['out/timeline.js','out/levels.js','viewer/player.js'])w.eval(read(file));
 const $=id=>w.document.getElementById(id);
 const src=()=>$('film').getAttribute('src');
 const choose=x=>{$('language').value=x;$('language').onchange();};
 const close=()=>{assert.deepEqual(errors,[]);dom.window.close();};
 return {$,src,choose,w,close};
};
for(const wide of [true,false]){
 const {$,src,choose,w,close}=fixture('frame=622&sub=zh&compare=prev&view=pair',wide);
 assert.equal(src(),'out/Strait_JP_v3.mp4');
 assert.equal($('other').getAttribute('src'),'out/Strait_JP_v2.mp4');
 assert.equal($('frame').value,'622');
 assert.equal($('language').value,'zh');
 assert.equal($('list').querySelectorAll('.item').length,58);
 $('review').click();
 assert.equal($('scope').hidden,false);
 assert.equal(Number($('yFilm').textContent),w.FILMS.strait.motionReadings.light[622]);
 choose('v2-ja');
 assert.equal(src(),'out/Strait_JP_v2.mp4');
 assert.equal($('other').getAttribute('src'),'out/Strait_JP_v3.mp4');
 assert.equal($('frame').value,'622');
 choose('old-zh');assert.equal(src(),'out/Strait_JP.mp4');
 choose('score');assert.equal(src(),'out/Strait_ME_v3.mp4');
 assert.ok($('compact').href.endsWith('/out/Strait_ME_v3_HEVC.mp4'));
 choose('voice');assert.ok($('compact').href.endsWith('/out/Strait_JP_v3_HEVC.mp4'));
 close();
}
for(const [q,v] of [['audio=v2&sub=zh','Strait_JP_v2'],['audio=v1','Strait_JP'],
   ['sub=zh&frame=118','Strait_JP_v3'],['film=clash','Clash_8s_anime'],['version=render','Strait']]){
 const {$,src,close}=fixture(q);
 assert.equal(src(),'out/'+v+'.mp4');
 if(q.includes('118'))assert.equal($('subtitle').textContent,'燃成灰吧！');
 close();
}
console.log('Player passed both layouts, five direct links, four language editions, A/B and scopes.');
