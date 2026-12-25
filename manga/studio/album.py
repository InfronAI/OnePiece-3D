"""Make a chaptered audio file. Keep every MPEG frame and the gapless header intact."""
import struct
import json
import subprocess as sp
from pathlib import Path
from balloons import BASE,book,art

OUT=BASE.parent/'out'
def packet(name,body):
    return name.encode('ascii')+struct.pack('>IH',len(body),0)+body
def string(name,body):
    return packet(name,b'\1\xff\xfe'+body.encode('utf-16-le'))
def body(file):
    b=file.read_bytes()
    if b[:3]!=b'ID3':return b
    assert b[3] in (3,4) and b[5]==0 and all(n<128 for n in b[6:10])
    n=sum(z << (7*(3-i)) for i,z in enumerate(b[6:10]))
    return b[10+n:]
def output(pages,source,dest,cover,stage=False):
    tag=string('TIT2','半步 · 庞克哈萨德的十日')
    tag+=string('TALB','半步')+string('TPE1','日语同人广播剧')
    tag+=string('TCON','Audio Drama')+string('TLEN','236000')
    note=b'Fan audio edit. 23 dialogue excerpts from TV / anime and 8 calls from BV1MBmdzrEgv. No new acting or voice imitation.' if stage else b'Fan audio drama with eight calls from BV1MBmdzrEgv and twenty synthetic spoken lines. Cast of source audio not verified.'
    tag+=packet('COMM',b'\x00eng\x00'+note)
    tag+=packet('APIC',b'\0image/jpeg\0\x03\0'+cover.read_bytes())
    children=[('hs%02d'%p['no']).encode('ascii')+b'\0' for p in pages]
    tag+=packet('CTOC',b'book\0\x03'+bytes([len(children)])+b''.join(children)+string('TIT2','目录'))
    for row,ident in zip(pages,children,strict=True):
        meta=struct.pack('>IIII',round(1000*row['a']),round(1000*row['b']),0xffffffff,0xffffffff)
        title='%02d　%s · %s'%(row['no'],row['day'],row['title'])
        tag+=packet('CHAP',ident+meta+string('TIT2',title))
    ss=bytes((len(tag)>>t)&0x7f for t in (21,14,7,0))
    dest.write_bytes(b'ID3\x03\x00\x00'+ss+tag+body(source))
    assert body(source)==body(dest)
def validate(pages,src,dst):
    assert body(src)==body(dst)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-of','json',dst]))
    assert len(info['chapters'])==len(pages)
    streams=info['streams']
    assert sum(x['codec_type']=='audio' for x in streams)==1
    assert sum(x['disposition']['attached_pic'] for x in streams)==1
    for c,p in zip(info['chapters'],pages,strict=True):
        assert float(c['start_time'])==p['a'] and float(c['end_time'])==p['b']
        assert c['tags']['title'].endswith(p['title'])
    return len(pages)
if __name__=='__main__':
    pages,_=book()
    for audio,label in [('JP','Album'),('Cast','Voices')]:
        src=OUT/f'HalfStep_{audio}.mp3';dst=OUT/f'HalfStep_{label}.mp3'
        output(pages,src,dst,BASE/'press/web'/(art(0).stem+'.jpg'),audio=='Cast')
        print(dst.name,'identical MPEG audio frames, 1 still cover and',validate(pages,src,dst),'chapters')
