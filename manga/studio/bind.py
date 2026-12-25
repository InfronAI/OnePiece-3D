"""Two editions of the same reader. Opens locally, without a server or remote SDK."""
from vertical import jp_plate, validate
import radiotext as radio
from balloons import BASE, book, art, svg, check
import json,base64,mimetypes,os
WEB=BASE/'press/web'
OUT=BASE.parent/'out'
def compile_reader(single=True):
    pages,words=book()
    def uri(f):
        assert f.is_file(),f
        if not single:return os.path.relpath(f,BASE).replace(os.sep,'/')
        return 'data:'+mimetypes.guess_type(f.name)[0]+';base64,'+base64.b64encode(f.read_bytes()).decode()
    validate()
    for p in pages:
        p['ink']=svg(p)
        p['vertical']=jp_plate(p)
    live,takes=radio.book()
    with radio.plates():
        for p in live:
            p['ink']=svg(p)
            p['vertical']=jp_plate(p)
    pack=dict(words=words,pages=pages,live=live,takes=takes,credits=radio.CREDITS,
      art=[uri(WEB/(art(i).stem+'.jpg')) for i in range(len(pages)+1)],
      photos={k:uri(BASE/'art/cast'/name) for k,name in [('kuzan','kuzan-img.jpg'),('kuzanFace','kuzan-face.jpg'),('Sakazuki','Sakazuki-Sakazuki_main_egghead.png'),('SakazukiFace','Sakazuki-face.jpg')]},
      audio={k:uri(OUT/('HalfStep_'+k+'.mp3')) for k in ('Cast','JP','Field','Action')})
    def source(ext):return (BASE/'press'/('reader.'+ext)).read_text(encoding='utf-8')
    text=(source('html').replace('@@STYLE@@',source('css')).replace('@@SCRIPT@@',source('js'))
          .replace('@@DATA@@',json.dumps(pack,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
    dst=OUT/'HalfStep.html' if single else BASE/'index.html'
    assert '@@STYLE@@' not in text and '<video' not in text
    dst.write_text(text,encoding='utf-8');print(dst,dst.stat().st_size)
if __name__=='__main__':
    check();compile_reader(False);compile_reader(True)
