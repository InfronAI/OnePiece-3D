"""Validate real receipts and prepare local M01 review media. No network operations."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction
from decimal import Decimal
import subprocess as sp, json, shutil, sys
h=Path(__file__).resolve().parent
p=h.parents[1]
repo=p.parents[1]
old=h.parent/'opening30_ab_v02'
jobs=repo/'build/infron'
def read(f):return json.loads(f.read_text())
def digest(f):
 with f.open('rb') as stream:
  hh=sha256()
  for piece in iter(lambda:stream.read(1024*1024),b''):hh.update(piece)
 return hh.hexdigest()
def write(f,obj):
 tmp=f.with_name(f.name+'.part')
 tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
 tmp.replace(f)
def probe(f):
 r=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,pix_fmt,color_space,color_transfer,width,height,duration,nb_frames,r_frame_rate,avg_frame_rate,channels,sample_rate:format=duration','-of','json',f]))
 v=next(x for x in r['streams']if x['codec_type']=='video')
 a=next((x for x in r['streams']if x['codec_type']=='audio'),None)
 return dict(video=v,audio=a,container_seconds=float(r['format']['duration']),length=float(v['duration']),fps=float(Fraction(v['avg_frame_rate'])),sha256=digest(f))
def ff(args):
 sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-y',*args],check=True)
def frame(raw,t,dest,width):
 ff(['-ss',str(t),'-i',raw,'-map','0:v:0','-an','-vf',f'scale={width}:-2:flags=lanczos','-frames:v','1','-q:v','2',dest])
def raw_and_play(folder,row,source):
 raw=folder/'direct.mp4'
 assert digest(source)==row['sha256']
 if not raw.exists():
  tmp=folder/'copy.tmp'
  shutil.copyfile(source,tmp);tmp.replace(raw)
 assert digest(raw)==row['sha256']
 m=probe(raw)
 assert 5.8<=m['length']<=6.5
 print('Acting take',m['video'],m['audio'],flush=True)
 player=raw
 if m['video']['codec_name']!='h264' or m['video']['pix_fmt']not in ('yuv420p','yuvj420p'):
  player=folder/'play.mp4'
  if not player.exists():
   tmp=folder/'play.partial.mp4'
   ff(['-i',raw,'-map','0:v:0','-map','0:a:0?','-c:v','libx264','-crf','14','-preset','fast','-threads','6','-pix_fmt','yuv420p','-g','24','-fps_mode','passthrough','-c:a','copy','-movflags','+faststart','-map_metadata','-1',tmp])
   tmp.replace(player)
  browser=probe(player)
  assert browser['video']['nb_frames']==m['video']['nb_frames'] and abs(browser['length']-m['length'])<.005
  m['browser_copy']=browser
 m['play']=player.relative_to(h).as_posix();m['raw']=raw.relative_to(h).as_posix()
 frame(raw,0.45,folder/'poster.jpg',800)
 return m
def receipt(folder,expected):
 book=folder/'trials.json'
 trials=read(book);j,=trials['jobs']
 r=read(jobs/'receipts'/(j['name']+'.json'))
 saved=read(jobs/'jobs'/(j['name']+'.json'))
 assert saved['payload_local']==j['payload_local'] and saved['prompt_book_sha256']==digest(book)
 assert digest(old/'direct.mp4')==trials['baseline_sha256']
 assert digest(p/'02_short_shots/plan.json')==trials['plan_sha256']
 assert digest(p/'01_charter/art_direction.json')==trials['art_sha256']
 assert [a['code']for a in j['input_map']]==expected
 c=j['payload_local']
 assert c['model']==r['model'] and int(c['duration'])==r['duration']
 files=c.get('image_urls') or [c[key] for key in ['start_image_url','end_image_url'] if key in c]
 assert files==[a['rel']for a in j['input_map']]
 for asset in j['input_map']:
  assert digest(p/asset['rel'])==asset['sha256']
  if 'source' in asset:assert digest(p/asset['source']['rel'])==asset['source']['sha256']
  if asset['code']=='M01':assert asset['rel'] in {i['rel_proj']for i in read(p/'01_charter/art_direction.json')['references'] if '_M01_' in i['rel_proj']}
 assert (folder/'director.txt').read_text().strip()==c['prompt']
 s=r['status']
 a=dict(status=s,model=r['model'],billed=r['cost'],reserved=r['reserve'] if r['cost']is None else '0',requested_resolution=r['resolution'],seconds=r['duration'],inputs=expected,book=book.relative_to(h).as_posix(),sha256=digest(book))
 if s=='failed':
  a['reason']='版权检查未通过' if 'copyright' in r.get('reason','').lower() else '服务端点达到用量上限，已暂停' if 'usage limit' in r.get('reason','').lower() else '服务未返回视频'
 if s=='completed':
  assert folder==h/'acting' and r['sha256']
  source=jobs/'clips'/(j['name']+'.mp4')
  a['media']=raw_and_play(folder,r,source)
 print(a['seconds'],a['inputs'],s,a.get('reason'),a['billed'])
 return a
def pair(a):
 pair=h/'side-by-side.mp4'
 if not pair.exists():
  header=h/'header.png'
  sp.run(['swift',h.parent/'d01_ab_v01/compare/credits.swift',header,'Seedance 2.5    /    M01 水兵 · 原声','可灵 4.5 Preview    /    14.5 秒起'],check=True)
  raw=h/a['media']['raw']
  chain='setpts=PTS-STARTPTS,fps=24,scale=960:720:flags=lanczos:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=960:720:-1:-1:0x0c1016,setsar=1,format=yuv420p'
  fc=f'[0:v]{chain}[a];[1:v]{chain}[b];[a][b]hstack=shortest=1,drawbox=x=959:y=0:w=2:h=720:c=black:t=fill,pad=1920:800:0:80[two];[two][2:v]overlay=x=0:y=0:format=yuv420[compare]'
  tmp=h/'compare.partial.mp4'
  ff(['-i',raw,'-ss','14.5','-i',old/'direct.mp4','-i',header,'-filter_complex_threads','4','-filter_complex',fc,'-map','[compare]','-map','0:a:0?','-c:v','libx264','-crf','15','-threads','6','-preset','fast','-g','24','-pix_fmt','yuv420p','-c:a','copy','-movflags','faststart','-map_metadata','-1','-t','6',tmp])
  tmp.replace(pair)
 meta=probe(pair)
 assert abs(meta['length']-6)<.05
 meta['play']=pair.name
 return meta
def main():
 c=receipt(h,['F01a1','F02b2']);b=receipt(h/'m01',['F01a1','F02b2','M01'])
 a=receipt(h/'acting',['M01'])
 k=read(old/'result.json')
 assert c['status']=='failed' and b['status']=='failed'
 clips=[a,b,c]
 assert all(r['status'] in ['failed','completed']for r in clips)
 (h/'stills').mkdir(exist_ok=True)
 for key,t in [('呼救',2.53),('松结',13.16),('伸指',15.44),('扶帽',17.55),('敬礼',18.48)]:
  frame(old/'direct.mp4',t,h/'stills'/(key+'.jpg'),640)
 meta=dict(plan_key=k['plan_key'],stage='short_shots',version='03',submitted=len(clips),completed=sum(x['status']=='completed'for x in clips),approved=False,requests=clips,baseline=dict(name='可灵 4.5 Preview',source='../opening30_ab_v02/direct.mp4',sha256=k['original']['sha256'],inputs=['F01a1','F02b2']))
 if 'media'in a:
  meta['compare']=pair(a)
  meta['label']='Seedance 2.5 · 水兵表演 6 秒'
 else:
  meta['label']='M01 水兵造型 · 试拍记录'
 write(h/'result.json',meta)
if __name__=='__main__':main()
