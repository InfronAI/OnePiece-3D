"""Time the 90 drawn cels at the supplied 24 fps edit boundaries."""
from pathlib import Path
import subprocess as sp, json, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
work=here/'work'
# Exposure lengths in frames. Short exposures on snaps and recoil, holds for weight.
timings=[
 [6,5,4,3,3,2,3,3,5],
 [6,5,4,4,4,3,3,4,5],
 [3,3,2,2,2,2,3,3,4],
 [3,2,2,2,2,3,3,3,4],
 [4,3,3,3,3,3,4,5,8],
 [2,2,3,2,2,2,2,3,6],
 [4,3,2,2,2,2,2,3,4],
 [5,4,3,2,2,2,2,3,6],
 [3,3,2,2,2,2,4,5,8],
 [5,4,4,4,3,3,3,5,7],
]
def run(*parts):
    sp.run(['ffmpeg','-nostdin','-xerror','-loglevel','error','-y',*map(str,parts)],check=True)
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
def edges(src):
    info=probe(src)[0]
    b=sp.check_output(['ffmpeg','-loglevel','error','-i',str(src),'-f','rawvideo','-pix_fmt','rgb24','-'])
    h,w=info['height'],info['width']
    rgb=np.frombuffer(b,np.uint8).reshape(h,w,3).astype('int16')
    def seams(img,size):
        # Find the cut in the grid inside a narrow tolerance. Compare the entire edge.
        contrast=np.minimum(np.abs(np.diff(img,axis=0)),100).mean(axis=(1,2))
        ans=[0]
        for k in [1,2]:
            pos=int(round(size*k/3))
            r=round(.031*size)
            near=contrast[pos-r-1:pos+r]
            peak=pos-r+int(np.argmax(near))
            ans.append(peak if max(near)>max(10,1.4*np.median(near)) else pos)
        return [*ans,size]
    return seams(rgb.transpose(1,0,2),w),seams(rgb,h)
def plan():
    src=work/'edit.json'
    if not src.exists():
        doc=json.loads((here.parents[1]/'02_short_shots/versions/V06-01/plan.json').read_text())
        clips=doc['clips'][:10]
        assert [c['id']for c in clips]==[f'D01-{i:02d}' for i in range(1,11)]
        assert clips[0]['in_frame']==0 and clips[-1]['out_frame']==302
        timeline=[]
        for i,(c,lengths) in enumerate(zip(clips,timings)):
            assert sum(lengths)==c['out_frame']-c['in_frame'],(i+1,sum(lengths))
            fields=('id','index','title','in_frame','out_frame','sound','timecode','boards')
            timeline.append({**{k:c[k] for k in fields},'exposures':lengths,'sheet':'art/'+c['id']+'.png'})
        src.write_text(json.dumps(timeline,indent=2,ensure_ascii=False))
    return json.loads(src.read_text())
def build(c):
    i=c['index']; src=here/c['sheet']
    if not src.exists():return
    x,y=edges(src)
    print(c['id'],x,y,flush=True)
    g=['[0:v]format=gbrp,split=9'+''.join('[s%d]'%a for a in range(9))]
    for j,length in enumerate(c['exposures']):
        row,col=divmod(j,3)
        l,t=x[col],y[row]
        width=x[col+1]-l; height=y[row+1]-t
        # Trim a few safety pixels to exclude ink on the grid seams.
        ch=min(height-12,int((width-14)*9/16)); cw=int(ch*16/9)
        # The harbor in shot 2 is anchored on the factory wall. Do not let a slightly
        # wider first column move the building at the start of each exposure row.
        left,top=l+(width-cw)//2,t+(height-ch)//2
        if i==2:
            cw,ch=512,288
            left=[30,566,1124][col];top=t+(height-ch)//2
        if i==7:
            # The protected wrist stays outside the edge of the glove insert.
            cw,ch=351,197
            left,top=l+6,t+[32,39,42,52,65,68,87,99,109][j]
        if i==9:
            # Tight on the reaction as the loose end flies past.
            cw,ch=429,241
            left,top=l+110,t+5
        cut=f'crop={cw}:{ch}:{left}:{top}:exact=1'
        g.append(f'[s{j}]'+cut+f',scale=1280:720:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop={length-1},setpts=N/(24*TB)[c{j}]')
    g.append(''.join(f'[c{n}]' for n in range(9))+'concat=n=9:v=1:a=0,settb=1/24,setpts=N,format=yuv444p[v]')
    path=work/(c['id']+'.mov')
    run('-filter_complex_threads',2,'-framerate',24,'-i',src,'-filter_complex',';'.join(g),'-map','[v]','-c:v','libx264','-qp','0','-threads',3,'-preset','ultrafast','-r',24,path)
    assert int(probe(path)[0]['nb_frames'])==sum(c['exposures'])
if __name__=='__main__':
    selection={int(n)for n in sys.argv[1:]}
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(build,[c for c in plan() if not selection or c['index'] in selection]))
