"""Assemble the portable listening set and the independent Strait dubbing kit."""
import argparse,hashlib,json,shutil,sys,zipfile
from pathlib import Path,PurePosixPath
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
RELEASE=ROOT/'release'
sys.path.insert(0,str(ROOT/'punk-hazard'/'studio'))
from publish import SENSITIVE

NOTES="""《第十日的汽笛》与《裂海》　｜　离线试听版

01   TenDays_Soundbook.html
先完整解压，再用 Safari、Chrome 或 Edge 打开。单独拷走此网页也能离线读听。
点封面「看画听音」，可在画稿旁听青雉与赤犬的开场对白。
点「听全剧」连续播放 3 分 31 秒，画面手动翻阅。耳机键听整章，角色旁的三角键只播一句。
想先听交锋，进目录选第九夜《隔岸》。第七日《换班》可听两人隔墙对话。
共 13 章、20 张静态画稿、24 句日语合成试配。原版声优未参与本篇演出。
想听声优本人的公开样音，请在画稿旁点「子安武人」或「立木文彦」联网打开事务所原站。
分别点第 4 条「壮年」和「セリフ1」试听。样音与本篇对白不同。「返回对白」会关闭原站播放器。

02   TenDays_Album.mp3
同一部广播剧的独立音频。内嵌一张静态封面和 13 个音频章节，是否显示取决于播放器。附中日双语字幕。
这篇非官方同人创作补写了庞克哈萨德的十天。招式的衔接、具体对白、锚链与船的细节都是创作设想。

03   Strait_JP_v2_HEVC.mp4
注意快速闪光和反色，集中在约 9.28、34.67、41.42 和 62.35 秒。
《裂海》是另一部使用原创人物冰卫和熔卫的动画，75.85 秒。保留既有画面，本次更新日语配音。
音轨 1 为新版合成日语，音轨 2 为初版合成日语，音轨 3 为无对白的配乐与音效。内嵌简中及日文字幕。
需要支持 HEVC 的播放器。项目 out 文件夹中另有 H.264 高清版 Strait_JP_v2.mp4。

04   Strait_Dub_AB.mp3
《裂海》22 秒人声对照。每组先初版、后新版，音量匹配，附中日双语字幕。

05   TenDays_Six_AB.mp3
《第十日的汽笛》人声对照。六句均先放早期合成试音，再放入选的合成版本。
"""

def digest(value):
    if isinstance(value,bytes):return hashlib.sha256(value).hexdigest()
    with value.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def manifest(items):
    return ''.join(digest(value)+'  '+name+'\n' for name,value in sorted(items.items())).encode('utf-8')
def archive(title,folder,sources):
    RELEASE.mkdir(exist_ok=True)
    path=RELEASE/(title+'.zip')
    stage=path.with_suffix('.pending.zip')
    items={**sources,'SHA256SUMS':manifest(sources)}
    with zipfile.ZipFile(stage,'w',allowZip64=True) as z:
        for name,val in sorted(items.items()):
            assert not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts
            assert not isinstance(val,Path) or (val.is_file() and val.resolve()==val)
            compressed=Path(name).suffix not in {'.mp3','.mp4','.flac'}
            dest=zipfile.ZipInfo(folder+'/'+name,(2026,12,19,8,0,0))
            dest.create_system=3
            dest.external_attr=0o100644<<16
            dest.compress_type=zipfile.ZIP_DEFLATED if compressed else zipfile.ZIP_STORED
            if isinstance(val,bytes) or Path(name).suffix not in {'.wav','.mp3','.mp4','.flac'}:
                b=val if isinstance(val,bytes) else val.read_bytes()
                # Only inspect text, not the random base64 alphabet of embedded media.
                if name.endswith('.html'):
                    import re
                    b_scan=re.sub(br'data:[-+a-z/]+;base64,[a-zA-Z0-9+/=]+',b'',b)
                else:b_scan=b
                if SENSITIVE.search(b_scan):raise ValueError('Private content in '+name)
                z.writestr(dest,b)
            else:
                with val.open('rb') as part,z.open(dest,'w') as chunk:shutil.copyfileobj(part,chunk,1<<20)
    with zipfile.ZipFile(stage) as z:
        assert z.namelist()==[folder+'/'+key for key in sorted(items)]
        for name,val in items.items():
            with z.open(folder+'/'+name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest(val)
    stage.replace(path)
    path.with_suffix('.zip.sha256').write_bytes(manifest({path.name:path}))
    print(path.name,len(items),'files',path.stat().st_size,'bytes',digest(path),flush=True)

def listening():
    src={
        '00-Readme.txt':NOTES.encode('utf-8-sig'),
        '01-TenDays_Soundbook.html':ROOT/'out/TenDays_Soundbook.html',
        '02-TenDays_Album.mp3':ROOT/'out/TenDays_Album.mp3',
        '02-TenDays_Album.srt':ROOT/'punk-hazard/sound/TenDays.both.srt',
        '03-Strait_JP_v2_HEVC.mp4':ROOT/'out/Strait_JP_v2_HEVC.mp4',
        '04-Strait_Dub_AB.mp3':ROOT/'out/Strait_Dub_AB.mp3',
        '04-Strait_Dub_AB.srt':ROOT/'out/Strait_Dub_AB.srt',
        '05-TenDays_Six_AB.mp3':ROOT/'punk-hazard/sound/samples/Six-AB.mp3',
        '05-TenDays_Six_AB.srt':ROOT/'punk-hazard/sound/samples/Six-AB.srt'
    }
    archive('Voiced-Edition','Voiced-Edition',src)

def session():
    src={}
    def add(base,names):
        for name in names.split():
            rel=(PurePosixPath(base)/name).as_posix()
            assert rel not in src
            src[rel]=ROOT/rel
    add('redub','README.md requirements.txt compare.py performance.py finish.py session.csv takes.json')
    for take,rec in json.loads((BASE/'takes.json').read_text())['recordings'].items():
        name=take+'.wav'
        assert digest(BASE/'takes'/name)==rec['sha256']
        add('redub/takes',name)
    add('scripts','cast.py mix.py produce.py sound.py screening.py remix.py dub.py')
    add('punk-hazard/studio','desk.py lines.py master.py coloration.py')
    add('film/voices','efforts.csv lines.csv levels.csv')
    add('out','Strait_anime.mp4 Strait_HEVC.mp4 Strait_JP.wav strait.wav Strait.zh.srt Strait.ja.srt audio/Strait_voice.wav')
    expected={f'out/{name}':ROOT/'out'/name for name in ('Strait_JP_v2.mp4','Strait_JP_v2_HEVC.mp4',
       'Strait_JP_v2.wav','Strait_Dub_AB.mp3','Strait_Dub_AB.srt','audio/Strait_v2_Ice.flac',
       'audio/Strait_v2_Fire.flac','audio/Strait_v2_Cast.flac','Strait_v2-audit.json')}
    src['redub/expected.sha256']=manifest(expected)
    archive('Strait-Dub-source','Strait-Dub',src)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--only',choices=['listening','session'])
    args=ap.parse_args()
    if args.only!='session':listening()
    if args.only!='listening':session()
