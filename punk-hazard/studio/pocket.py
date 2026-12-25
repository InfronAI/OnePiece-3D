"""A small offline sample for review. Reuse the album, audio-only masters and place film."""
from pathlib import Path
import subprocess as sp
import hashlib,zipfile,sys
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent
DEST=SOURCE.parent/'release'
DEST.mkdir(exist_ok=True,parents=True)
CACHE=SOURCE/'.work'/'screening'
CACHE.mkdir(exist_ok=True,parents=True)
film=CACHE/'Drift-720p.mp4'
aux=film.with_suffix('.pending.mp4')
sys.path.insert(0,str(SOURCE/'world'))
from audit import verify
from press import compose
from soundbook import portable
from verify import book
booklet=CACHE/'TenDays-Screen.pdf'
compose(booklet,long=True,screen=True)
book(True,booklet)
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
source_id=digest(SOURCE/'world/Drift.mp4')+' '+digest(Path(__file__))
fingerprint=CACHE/'clip.sha256'
if not film.is_file() or not fingerprint.exists() or fingerprint.read_text()!=source_id:
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-y','-threads','3','-i',SOURCE/'world/Drift.mp4',
            '-map','0:v:0','-map','0:a:0','-map','0:s','-map_metadata','0','-map_chapters','0',
            '-vf','scale=1280:720:flags=lanczos+accurate_rnd,setsar=1',
            '-c:v','libx264','-preset','fast','-crf','19','-maxrate:v','5350k','-bufsize:v','7320k',
            '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-g','48','-threads','4','-force_key_frames','chapters','-video_track_timescale','24000',
            '-c:a','copy','-c:s','copy','-disposition:s:0','default','-disposition:s:1','0','-movflags','+faststart',aux],check=True)
    aux.replace(film)
    fingerprint.write_text(source_id)
    print('Film size',film.stat().st_size,flush=True)
info=verify(film,False)
assert (info['width'],info['height'],info['frames'])==(1280,720,1728)
single=CACHE/'TenDays_Soundbook.html'
portable(single)
clips={
 '10-TenDays_Soundbook.html':single,
 '01-TenDays.pdf':booklet,
 '02-Six-AB.mp3':SOURCE/'sound/samples/Six-AB.mp3',
 '02-Six-AB.srt':SOURCE/'sound/samples/Six-AB.srt',
 '03-TenDays.mp3':SOURCE/'sound/TenDays.mp3',
 '03-TenDays.srt':SOURCE/'sound/TenDays.both.srt',
 '04-Drift.mp4':film,
 '04-Drift.zh.srt':SOURCE/'world/Drift.zh.srt',
 '04-Drift.ja.srt':SOURCE/'world/Drift.ja.srt',
 '05-Watch.mp3':SOURCE/'sound/Watch.mp3',
 '05-Watch.srt':SOURCE/'sound/Watch.both.srt',
 '06-Brim.mp3':SOURCE/'sound/Brim.mp3',
 '06-Brim.srt':SOURCE/'sound/Brim.both.srt',
 '07-TenDays-Cast.mp3':SOURCE/'sound/samples/TenDays-Cast.mp3',
 '07-TenDays-Cast.srt':SOURCE/'sound/TenDays.both.srt',
 '08-Ice.mp3':SOURCE/'sound/samples/Ice.mp3',
 '08-Ice.srt':SOURCE/'sound/samples/Ice.both.srt',
 '09-Cinder.mp3':SOURCE/'sound/samples/Cinder.mp3',
 '09-Cinder.srt':SOURCE/'sound/samples/Cinder.both.srt'
}
about="""庞克哈萨德　｜　第十日的汽笛
非官方同人作品　离线预览

想边看画稿边听配音，先用浏览器打开 10-TenDays_Soundbook.html。

01　《第十日的汽笛》十日合订本　24 页
十幅彩画、十页漫画与双语对白。第 7 至 9 页写海水涌进岛心，第 16 至 21 页写断桥之后的最后一拳。

02　六句人声对照　35.8 秒
每组先放初版，再放新版，均为原创合成试配。没有原剧录音。
00:00 赤犬开口　00:06 追问　00:11 流星火山
00:17 暴雉嘴　00:24 犬啮红莲　00:31 青雉问最后一拳

03　《第十日的汽笛》日语广播剧　3 分 31 秒
独立声音作品，另附中日双语字幕。耳机收听可辨两岸的回声。听听 01:31 以后赤犬隔墙喊的那声「库赞」，再听 03:10 他怎么叫第二声。

04　《海峡初生》独立三维环境短片　1 分 12 秒
720p，24 帧，含 20 个章节和中日文日期字幕。画面只描绘岛屿的变化，无人物和对白。
从 00:44 看冰火沿管桥相撞，00:55.5 切到水下，最后一节烧红的铁环逼近冰层。

05　《换班》　28 秒
第七日，屋顶在漏水。两个人隔墙说了几句值夜班时的话。

06　《差了半尺》　14 秒
第八日，赤犬举起冒火的拳头，冰墙里冻着他的帽子。

07　十日篇双人声　3 分 31 秒
单独听两人的语气与距离，移除了配乐和拟音。保留每句之间的沉默，可配合同名字幕。

08　青雉单人试音　48 秒
09　赤犬单人试音　31 秒
各十二句连听，按剧情先后排列，去掉场地回声、拟音和配乐，听清不同场景里的语气。

10　《第十日的汽笛》有声画册　单文件网页
点画稿可放大并听对应对白。点「听全剧」播放 3 分 31 秒的完整音频，手动翻阅 13 章。单击台词可单听一句。目录里的第九夜《隔岸》可听两人隔海交手。

点画稿旁的「子安武人」或「立木文彦」可联网打开原站播放器。分别点第 4 条「壮年」和「セリフ1」。点「返回对白」可收起试听。
角色只见于静态画册。两位声优的公开样音与本篇剧本不同。日语对白为合成试配，原版声优未参与本篇演出。
具体交手经过、对白和港口地形为创作设想。原作出处见画册末页。
完整工程包包含网页、1080p 影片、无损分轨、配音表与制作源码。
"""
stage=DEST/'Punk-Hazard-Preview.pending.zip'
target=DEST/'Punk-Hazard-Preview.zip'
with zipfile.ZipFile(stage,'w') as z:
    def dest(k):
        v=zipfile.ZipInfo('Punk-Hazard/'+k,(2026,12,19,6,0,0))
        v.external_attr=0o100644<<16
        return v
    z.writestr(dest('00-README.txt'),about.encode('utf-8-sig'))
    for name,p in clips.items():z.writestr(dest(name),p.read_bytes())
with zipfile.ZipFile(stage) as z:
    assert len(z.namelist())==len(clips)+1 and z.testzip() is None
    for file,p in clips.items():
        with z.open('Punk-Hazard/'+file) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest(p)
stage.replace(target)
target.with_suffix('.zip.sha256').write_text(digest(target)+'  '+target.name+'\n')
print('Preview',target.stat().st_size,'bytes',digest(target))
