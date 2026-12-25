"""Build the two films, motion guides and the local screening room."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess as sp

from sound import compose

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
BUILD = ROOT / "build"
CONFIG = {
    "strait": (60, 1902, 1080, "Strait", "Strait_motion", "裂海"),
    "clash": (24, 1920, 1080, "Clash_8s", "Motion_8s", "冰火对冲"),
}


def schedule(name):
    with (ROOT / "film" / f"{name}.csv").open(encoding="utf-8") as file:
        shots = list(csv.DictReader(file))
    cursor, used = 0, set()
    for row in shots:
        row["first"], row["end"] = int(row["first"]), int(row["end"])
        if cursor != row["first"] or row["end"] <= cursor or row["scene"] in used:
            raise ValueError(f"Invalid cut at {cursor}")
        if not row.get('title') or not row.get('action') or None in row:
            raise ValueError(f"Invalid shot description at {cursor}")
        cursor = row["end"]
        used.add(row["scene"])
    return shots


def inspect(path):
    return json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams",
                                      "-of", "json", str(path)]))["streams"]


def check(path, w, h, fps, count, sound):
    info = inspect(path)
    v = next(x for x in info if x["codec_type"] == "video")
    actual = (v["width"], v["height"], v["r_frame_rate"], int(v["nb_frames"]))
    if actual != (w, h, f"{fps}/1", count):
        raise RuntimeError(f"{path} stream mismatch {actual}")
    a = next((x for x in info if x["codec_type"] == "audio"), None)
    if bool(a) != sound or (a and abs(float(a["duration"])-count/fps) > 1/fps):
        raise RuntimeError(f"Audio duration or stream mismatch {path}")
    print(f"{path.name}  {w}×{h}  {count} frames  {count/fps:.4f} s", flush=True)


def encode(name, clay=False, small=False, only=None, reuse_audio=False):
    fps, w, h, full, motion, title = CONFIG[name]
    shots = schedule(name)
    start, stop = 0, shots[-1]["end"]
    audio = OUT / f"{name}.wav"
    if not clay and not (audio.is_file() and (reuse_audio or small or only)):
        compose(name, stop/fps, audio)
    stem = motion if clay else full
    if only:
        cut = next((x for x in shots if x["scene"] == only), None)
        if not cut:
            raise ValueError(f"Unknown shot {only}")
        start, stop = cut["first"], cut["end"]
        stem += "_" + only
    if small or clay:
        w,h = (952,540) if name=="strait" else (960,540)
    if small:
        stem += "_preview"
    path = OUT / (stem+".mp4")
    temp = BUILD / (stem+".pending.mp4")
    # Keep raw frames in the pipe, never on disk.
    engine = ["build/film", f"film/{name}.csv", str(fps), str(w), str(h),
              str(start), str(stop), "1", str(int(clay))]
    cmd = ["ffmpeg", "-v","error","-y","-f","rawvideo","-pix_fmt","bgra",
           "-s",f"{w}x{h}","-framerate",str(fps),"-i","pipe:0"]
    if not clay:
        cmd += ["-ss",f"{start/fps:.9f}", "-t",f"{(stop-start)/fps:.9f}", "-i",str(audio),
                "-map","0:v", "-map","1:a","-c:a","aac","-b:a","224k","-ar","48000"]
    if fps==60 and not small and not only:
        cmd+=["-video_track_timescale","16000"]
    cmd += ["-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-c:v","libx264","-threads","6","-profile:v","high","-preset","veryfast",
            "-crf","18" if not (clay or small) else "20","-g",str(fps),"-colorspace","bt709",
            "-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",
            "-metadata",f"title={title} · {'动作参考' if clay else '原创三维预演'}",str(temp)]
    with sp.Popen(engine,stdout=sp.PIPE) as renderer:
        try:
            sp.run(cmd,stdin=renderer.stdout,check=True)
        finally:
            renderer.stdout.close()
        if renderer.wait():
            raise RuntimeError("Renderer failed")
    check(temp,w,h,fps,stop-start,not clay)
    temp.replace(path)


def registry(local=True):
    from edit import timeline, background, STAGING
    from cadence import sample_map
    films = {}
    with (ROOT / 'film/descriptions.csv').open(encoding='utf-8') as f:
        actions={(s['name'],s['scene']):s['action'] for s in csv.DictReader(f)}
    for name, (fps,w,h,full,motion,title) in CONFIG.items():
        shots = schedule(name)
        notes={s['scene']:actions[name,s['scene']] for s in shots}
        # Store the used 24 Hz indices as short runs. The viewer can identify
        # the exact drawing on screen without loading or uploading any plates.
        runs=[]
        rows=timeline(name)
        for row in rows:
            if not runs or runs[-1][1]!=row.take:
                runs.append([row.number,row.take,[]])
            runs[-1][2].append(row.local)
        films[name] = dict(fps=fps,width=w,height=h,title=title,shots=shots,notes=notes,
                           file=full+'.mp4',motion=motion+'.mp4',anime=full+'_anime.mp4',
                           runs=runs,frames=shots[-1]['end'])
        if name=='strait':
            films[name]['staging']=STAGING
            films[name]['backgrounds']={row.number:background(row) for row in rows if background(row)[1]>=0}
            films[name]['positions']={i:round(a+phase,4)
                                      for i,(a,b,phase) in enumerate(sample_map(rows)) if a!=b}
            ref=Path('reference/BV1MBmdzrEgv.mp4')
            if local and (ROOT/ref).is_file():
                films[name]['reference']=str(ref)
            if (OUT / 'Strait_HEVC.mp4').is_file():
                films[name]['print']='Strait_HEVC.mp4'
            if all((OUT/file).is_file() for file in ['Strait_JP.mp4','Strait_JP_HEVC.mp4']):
                from cast import sheet
                films[name]['jp']='Strait_JP.mp4'
                films[name]['jpPrint']='Strait_JP_HEVC.mp4'
                # Keep a V1-only archive independent of the local dubbing session.
                revised=['Strait_JP_v2.mp4','Strait_JP_v2_HEVC.mp4']
                if local and all((OUT/file).is_file() for file in revised):
                    films[name]['jpV2'],films[name]['jpV2Print']=revised
                action=['Strait_JP_v3.mp4','Strait_JP_v3_HEVC.mp4',
                        'Strait_ME_v3.mp4','Strait_ME_v3_HEVC.mp4']
                if local and all((OUT/file).is_file() for file in action):
                    for field,file in zip(('jpV3','jpV3Print','meV3','meV3Print'),action):
                        films[name][field]=file
                    path=OUT/'Strait_v3-curves.json'
                    if path.is_file():
                        curves=json.loads(path.read_text())
                        if all(len(curves[key])==len(rows) for key in ('light','change')):
                            films[name]['motionReadings']=curves
                admiral=['Strait_OP_JP.mp4','Strait_OP_JP_HEVC.mp4']
                if local and (OUT/admiral[0]).is_file():
                    films[name]['jpOP']=admiral[0]
                    if (OUT/admiral[1]).is_file():
                        films[name]['jpOPPrint']=admiral[1]
                    if (OUT/'strait-op-board.jpg').is_file():
                        films[name]['opBoard']=True
                    op_csv=ROOT/'action'/'official-session.csv'
                    if op_csv.is_file():
                        with op_csv.open(encoding='utf-8') as fh:
                            films[name]['dialogueOP']=[
                                {'first':int(r['first']),'end':int(r['end']),'zh':r['zh'],'ja':r['ja'],'role':r['role']}
                                for r in csv.DictReader(fh) if r.get('ja')
                            ]
                films[name]['dialogue']=[{k:r[k] for k in ('first','end','zh','ja','role')} for r in sheet()]
    return films


def serialize(films):
    return "window.FILMS = "+json.dumps(films,ensure_ascii=False,separators=(',',':'))+";\n"


def catalog():
    films=registry()
    OUT.mkdir(exist_ok=True)
    (OUT/"timeline.js").write_text(serialize(films),encoding="utf-8")
    return films


def stills(name, anime=False, *, action=False):
    fps,w,h,full,motion,title = CONFIG[name]
    shots = schedule(name)
    file=OUT/(full+('_anime' if anime else '')+'.mp4')
    label=name+('-anime' if anime else '')
    if action:
        if name!='strait':raise ValueError('Only Strait has an action edition')
        file=OUT/'Strait_JP_v3.mp4'
        label='strait-action'
    landmarks=[(s["first"]+s["end"]-1)//2 for s in shots]
    if name=='strait':
        choices={'opening':11,'seal':65,'kick':622,'meteor':805,'under':1208,'blast':2478,
                 'beak':3726,'pressure':4011,'shadow':4060,'canyon':4286}
        landmarks=[choices.get(s['scene'],n) for s,n in zip(shots,landmarks)]
    filters='select='+'+'.join(f'eq(n\\,{f})' for f in landmarks)
    rows=(len(shots)+4)//5
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','4','-i',str(file),
            '-vf',filters+f',scale=352:200:flags=lanczos,tile=5x{rows}',
            '-frames:v','1','-q:v','2',str(OUT/(label+'-board.jpg'))],check=True)
    # Before playback the transport reads frame zero. The poster must match it.
    sp.run(['ffmpeg','-nostdin','-y','-v','error','-i',str(file),
            '-frames:v','1','-q:v','2',str(OUT/(label+'-poster.jpg'))],check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target",choices=["all","preview","strait","clash","catalog"])
    parser.add_argument("--scene",help="Only render one shot from the selected timeline")
    parser.add_argument("--mode",choices=["both","motion","color"],default="both")
    parser.add_argument("--reuse-audio",action="store_true",help="Keep the existing local WAV mix")
    parser.add_argument("--index-only",action="store_true",help="Update timeline.js and skip the poster renders")
    args = parser.parse_args()
    os.chdir(ROOT)
    for directory in [OUT,BUILD]:
        directory.mkdir(exist_ok=True)
    catalog()
    if args.target=="catalog":
        if args.index_only:return
        for name in CONFIG:
            if args.mode in ('color','both'):
                stills(name)
            if args.mode=='both' and (OUT/(CONFIG[name][3]+'_anime.mp4')).exists():
                stills(name,anime=True)
        return
    if args.target in ("preview","all") and args.scene:
        parser.error("--scene needs a single film")
    sp.run(["make","build/film"],check=True)
    for name in (["clash","strait"] if args.target in ("preview","all") else [args.target]):
        if args.mode!="motion":
            encode(name,small=args.target=="preview",only=args.scene,reuse_audio=args.reuse_audio)
            if not args.scene and args.target!="preview":
                stills(name)
        if args.mode!="color" and args.target!="preview":
            encode(name,clay=True,only=args.scene)


if __name__=="__main__":
    main()
