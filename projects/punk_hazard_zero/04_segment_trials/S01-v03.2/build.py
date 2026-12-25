"""Rebuild the local S01 motion edit with FFmpeg and C++17. Run next to motion.cpp."""
from pathlib import Path
import tempfile,subprocess,shutil,json,sys,hashlib
here=Path(__file__).resolve().parent
def sha(path):
 return hashlib.sha256(path.read_bytes()).hexdigest()
def execute(work,*args):
 subprocess.run(list(map(str,args)),cwd=work,check=True)
def plate(work,src,begin,end,name):
 execute(work,'ffmpeg','-nostdin','-y','-v','error','-i',src,'-an','-vf',f'trim=start_frame={begin}:end_frame={end},setpts=PTS-STARTPTS','-pix_fmt','rgb24','-f','rawvideo',name)
def build(work,base,harbor):
 plate(work,base,32,171,'intro.rgb')
 plate(work,base,206,249,'release.rgb')
 plate(work,base,344,448,'boat.rgb')
 plate(work,harbor,390,450,'land.rgb')
 execute(work,'c++','-std=c++17','-O3',here/'motion.cpp','-o','motion')
 for stage in ['intro','unload','boat']:
  execute(work,'./motion',stage)
def assemble(work,base,video):
 fx=[('first.fx',131),('release.fx',43),('next.fx',102)]
 inputs=[]
 for name,frames in fx:
  if (work/name).stat().st_size!=frames*448*800*3:raise RuntimeError(name)
  inputs+=['-f','rawvideo','-pix_fmt','rgb24','-s:v','800x448','-r','24','-i',name]
 sections=[('a',0,31),('1:v',0,131),('b',162,206),('2:v',0,43),('c',249,386),('3:v',42,102),('d',446,1081)]
 graph=['[0:v]split=4[a][b][c][d]']
 for n,(track,start,end) in enumerate(sections):
  convert=',scale=out_color_matrix=bt709:out_range=limited,format=yuv420p' if ':' in track else ''
  graph.append(f'[{track}]trim=start_frame={start}:end_frame={end},settb=1/24,setpts=N{convert},setsar=1[q{n}]')
 graph.append(''.join(f'[q{n}]'for n in range(len(sections)))+'concat=n=7:v=1:a=0,settb=1/24,setpts=N[v]')
 execute(work,'ffmpeg','-v','error','-xerror','-nostdin','-n','-i',base,*inputs,'-filter_complex',';'.join(graph),'-map','[v]','-map','0:a:0','-c:v','libx264','-preset','fast','-tune','animation','-crf','12','-pix_fmt','yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-r','24','-fps_mode','cfr','-c:a','copy','-movflags','+faststart',video)
if __name__=='__main__':
 info=json.loads((here/'edit.json').read_text())
 p=here.parents[1]
 src=[p/asset['rel'] for asset in info['sources']]
 if any(sha(f)!=asset['sha256']for f,asset in zip(src,info['sources'])):raise RuntimeError('Source has changed')
 out=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here/'rebuilt.mp4'
 with tempfile.TemporaryDirectory()as tmp:
  work=Path(tmp)
  build(work,*src)
  assemble(work,src[0],out)
