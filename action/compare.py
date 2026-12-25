"""A 30 fps inspection reel. Read each of the 60 fps cuts once, never blend video frames."""
import subprocess as sp
from pathlib import Path
import argparse,json
R=Path(__file__).resolve().parents[1]
OUT=R/'out';B=R/'build/v3';C=B/'inspection'
FF=['ffmpeg','-hide_banner','-nostdin','-xerror','-loglevel','error','-y']
SHOTS=[
    (25,101,'封冻','指尖扣紧袖子，掌根再向前压'),
    (101,150,'挣脱','观察手腕上的冰壳和飞离的碎片'),
    (586,619,'蓄势','转肩、提膝，右方从画外逼近'),
    (619,640,'回旋踢','看对手的眼睛、下巴和后撤的手'),
    (640,690,'急刹','两脚先后着地，拳面撑住岩石'),
]
LATER=[
    (1488,1522,'接拳','掌心迎住拳锋，两人先后卸力'),
    (1522,1577,'反踢','支撑脚不动，转髋再伸膝'),
    (2191,2281,'穿过碎冰','收肘、换肩，蹬住身后的浮冰'),
    (2372,2448,'蓄拳','先压膝，再把肩送到拳头后面'),
    (2756,2825,'追击','看六步着地，注意脚下的冰屑'),
    (2825,2904,'投矛','回拉蓄势，矛尖撞上熔岩拳'),
    (2904,2978,'截击','翻身收臂，转肩打碎冰甲'),
]
def info(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams']
def compare(preview=False):
    C.mkdir(exist_ok=True,parents=True)
    sp.run(['swiftc',R/'action/labels.swift','-o',B/'bars'],check=True)
    total=0
    cuts=SHOTS+([] if preview else LATER)
    audio=OUT/'audio/Strait_v3_ME.flac'
    if not audio.is_file():audio=OUT/'strait.wav'
    tracks=[]
    for k,(a,b,title,note) in enumerate(cuts,1):
        for take in ['A','B']:
            sp.run([B/'bars',C/f'{take}.png',take,
                 f'{k:02d}   {title}',note,f'F {a:04d} – {b-1:04d}','0.5 ×   /   60 FPS'],check=True)
        old=OUT/'Strait_JP_v2.mp4'
        path=OUT/'Strait_JP_v3.mp4'
        off=0
        if preview and not path.exists():
            path=B/('sleeve.mp4' if a<150 else 'knee.mp4')
            off=0 if a<150 else 520
        def seek(p,f):
            return ['-ss',f'{max(0,f/60-.00018):.8f}','-threads','3','-i',p]
        def strip(i):
            return f'[{i}:v]trim=end_frame={b-a},settb=1/30,setpts=N,scale=1268:720:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709,setsar=1,format=yuv420p[v{i}]'
        vf=';'.join([strip(0),strip(1),'[2:v][v0][3:v][v1]vstack=inputs=4:shortest=1[output]'])
        sp.run([*FF,*seek(old,a),*seek(path,a-off),
            '-loop','1','-framerate','30','-i',C/'A.png','-loop','1','-framerate','30','-i',C/'B.png',
            '-filter_complex',vf,'-map','[output]','-c:v','libx264','-preset','veryfast','-crf','15',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',
            '-an','-r','30','-fps_mode','cfr','-video_track_timescale','60000','-movie_timescale','60000','-frames:v',str(b-a),C/f'{k}.mp4'],check=True)
        assert int(info(C/f'{k}.mp4')[0]['nb_frames'])==b-a
        n=(b-a)*1600
        src=sp.check_output([*FF,'-ss',f'{a/60:.9f}','-t',f'{(b-a)/60:.9f}','-i',audio,'-map','0:a:0',
            '-af',f'asetrate=24000,aresample=48000,apad=whole_len={n},atrim=end_sample={n},afade=t=in:ss=0:ns=920,afade=t=out:ss={n-1540}:ns=1540',
            '-ar','48000','-ac','2','-f','s16le','-'])
        assert len(src)==4*n; tracks.append(src);total+=b-a
    (C/'field.raw').write_bytes(b''.join(tracks))
    # Avoid a millisecond edit-list rounding error at every concat cut.
    (C/'clips.txt').write_text(''.join(f"file '{i+1}.mp4'\nduration {(b-a)/30:.6f}\n"
                                        for i,(a,b,_,_) in enumerate(cuts)))
    out=OUT/('Strait_Footwork.mp4' if preview else 'Strait_Action_AB.mp4')
    temp=C/'together.mp4'
    sp.run([*FF,'-f','concat','-safe','0','-i',C/'clips.txt','-f','s16le','-ar','48000','-ac','2','-i',C/'field.raw',
       '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','224k','-video_track_timescale','60000','-movie_timescale','60000','-movflags','+faststart',
       '-metadata','title=裂海 · 动作对照 · 二分之一速','-metadata:s:a:0','handler_name=配乐与音效',
       '-metadata:s:a:0','language=zxx',temp],check=True)
    video,sound=info(temp)
    assert int(video['nb_frames'])==total and video['avg_frame_rate']=='30/1'
    rows=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets',
               '-show_entries','packet=pts','-of','csv=p=0',temp])
    assert sorted(int(v)for v in rows.splitlines())==[k*2000 for k in range(total)]
    assert video['width']==1268 and video['height']==1588
    assert abs(float(sound['duration'])-total/30)<.002
    sp.run([*FF,'-i',temp,'-map','0','-f','null','-'],check=True)
    temp.replace(out)
    print(out.name,total,'frames at 30 Hz',total/30,'seconds')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--preview',action='store_true')
    compare(p.parse_args().preview)
