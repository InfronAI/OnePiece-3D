"""Add a single still front cover and named audio chapters to the MP3.
The audio frames are unchanged. The cover is the printed book's first JPEG.
"""
from pathlib import Path
from base64 import b64decode
from hashlib import sha256
import re,json,struct,subprocess as sp
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'out'
ART=ROOT/'punk-hazard'
SOURCE=ART/'sound'/'TenDays.mp3'
DEST=OUT/'TenDays_Album.mp3'

def frame(code,data):
    return code.encode('ascii')+struct.pack('>IH',len(data),0)+data
def title(text):
    return frame('TIT2',b'\x01'+text.encode('utf-16')+b'\0\0')
def size(n):
    assert 0<=n<2**28
    return bytes(((n>>shift)&127) for shift in (21,14,7,0))
def pcm_hash(path):
    return sp.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-i',path,'-map','0:a:0',
        '-c:a','pcm_s16le','-f','hash','-hash','sha256','-']).strip()
def assemble():
    # The released soundtrack uses the ID3v2.3 header and uncompressed frames.
    mp3=SOURCE.read_bytes()
    assert mp3[:6]==b'ID3\x03\x00\x00'
    end=10+sum(v<<q for v,q in zip(mp3[6:10],(21,14,7,0)))
    pos=10
    while pos+10<=end and mp3[pos]!=0:
        assert mp3[pos:pos+4] not in {b'APIC',b'CHAP',b'CTOC'}
        pos+=10+int.from_bytes(mp3[pos+4:pos+8],'big')
    assert pos<=end and not any(mp3[pos:end])
    cover=b64decode(re.search(r'<img src="data:image/jpeg;base64,([^"]+)"',(OUT/'TenDays_Soundbook.html').read_text())[1],validate=True)
    records=json.loads((ART/'sound/reader/recordings.json').read_text())
    html=(ART/'index.html').read_text()
    labels=dict(re.findall(r'<section id="([^"]+)" class="chapter [^"]+">.*?<h2>([^<]+)</h2>',html,re.S))
    assert len(labels)==13
    frames=[mp3[10:pos],frame('APIC',b'\x00image/jpeg\x00\x03\x00'+cover)]
    points=[]
    chapter_ids=[]
    for j in range(1,14):
        key=f'ch{j:02}'
        x=records[key]
        element=key.encode()+b'\0'
        chapter_ids.append(element)
        a,b=round(x['start']*1000),round(x['stop']*1000)
        name=f"{j:02}　{labels[x['id']]}"
        points.append((a,b,name))
        frames.append(frame('CHAP',element+struct.pack('>IIII',a,b,0xffffffff,0xffffffff)+title(name)))
    frames.append(frame('CTOC',b'contents\0\x03\x0d'+b''.join(chapter_ids)+title('第十日的汽笛')))
    info=b''.join(frames)+bytes(64)
    tmp=DEST.with_suffix('.pending.mp3')
    tmp.write_bytes(b'ID3\x03\x00\x00'+size(len(info))+info+mp3[end:])
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',tmp]))
    assert [(round(float(v['start_time'])*1000),round(float(v['end_time'])*1000),v['tags']['title']) for v in meta['chapters']]==points
    assert len(meta['streams'])==2
    audio,art=meta['streams']
    assert audio['codec_name']=='mp3' and float(audio['duration'])==211
    assert art['disposition']['attached_pic']==1 and art['codec_name']=='mjpeg'
    assert pcm_hash(tmp)==pcm_hash(SOURCE)
    tmp.replace(DEST)
    print(DEST.name,DEST.stat().st_size,'bytes',len(points),'chapters, single cover',art['width'],art['height'],sha256(DEST.read_bytes()).hexdigest())
if __name__=='__main__':assemble()
