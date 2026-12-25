"""Produce compact reference clips and image/prompt pairs for an optional video model."""
import csv
from pathlib import Path
import subprocess as sp

from produce import OUT, schedule, check

# Align each reel with shot boundaries. The final black tail lives in the edit only.
STARTS = ["opening","rise","dodge","meteor","splash","shelf","lock","beast",
          "maw","grip","wake","run","rift","soar","bite","giant","black"]

STYLE = """横屏，保持视频参考的景别、运镜、切点和受力方向。保留参考图中两位原创守卫的造型。
冰卫是银色高马尾、青色瞳孔、面颊双纹、冰蓝色宽袖和两条飘动的长带。熔卫是深棕发髻、棕红短须、暗红色披风和金色袖口。保留两人的成年体型和服装配色。
场景是风暴海峡，冷蓝冰层与暗红熔岩从两侧侵入海水，远处是深灰积云。以手绘动画的硬边阴影、渐变环境光和有粗细变化的墨线表现材质。冲击前短暂停顿，击中后才产生反向位移和碎片。
保持角色身份、镜头数量和动作一致。不要添加字幕、标志、对白或配乐。保留无声画面供后期混音。
"""


def groups():
    cuts = schedule("strait")
    indices = {r["scene"]: i for i,r in enumerate(cuts)}
    for i,(first,after) in enumerate(zip(STARTS, STARTS[1:]),1):
        shots=cuts[indices[first]:indices[after]]
        yield f"{i:02}-{first}",shots


def guides():
    directory = OUT/"guides"
    directory.mkdir(exist_ok=True)
    with (directory/"segments.csv").open("w",encoding="utf-8") as table:
        rows=csv.writer(table)
        rows.writerow(["reel","title","first","end","seconds","frames"])
        for slug, shots in groups():
            a,b=shots[0]["first"],shots[-1]["end"]
            rows.writerow([slug,shots[0]['title'],a,b,f"{(b-a)/60:.6f}",b-a])
            dest=directory/slug
            dest.mkdir(exist_ok=True)
            prompt=[STYLE, f"本段时长 {(b-a)/60:.3f} 秒，起始帧为 0。"]
            for s in shots:
                prompt.append(f"{(s['first']-a)/60:.3f}–{(s['end']-a)/60:.3f} 秒  {s['action']}。")
            (dest/"direction.txt").write_text("\n".join(prompt)+"\n",encoding="utf-8")
            cmd=["ffmpeg","-v","error","-y","-ss",f"{max(0,a-.15)/60:.8f}","-i",str(OUT/"Strait_motion.mp4"),
                 "-frames:v",str(b-a),"-an","-c:v","libx264","-crf","17","-preset","veryfast",
                 "-movflags","+faststart",str(dest/"motion.mp4")]
            sp.run(cmd,check=True)
            check(dest/"motion.mp4",952,540,60,b-a,False)
            for label, shot in [("A",shots[0]),("B",shots[-1])]:
                still=(shot["first"]+shot["end"]-1)//2
                sp.run(["ffmpeg","-v","error","-y","-ss",f"{max(0,still-.15)/60:.8f}","-i",str(OUT/"Strait.mp4"),
                        "-frames:v","1","-q:v","2",str(dest/(label+".jpg"))],check=True)


if __name__=="__main__":
    guides()
