"""Retain the playable takes from an incomplete pair without inventing a result."""
from pathlib import Path
import json,subprocess as sp
from edit import here,compare,root,meta,assemble,run
data=json.loads((here/'results.json').read_text())
for group in data['groups']:
 if group['ready']: continue
 k=group['key']
 for v in group['rows']:
  if not v.get('video'):continue
  dest=compare/(k+'-'+v['arm']+'.mp4')
  if v['arm']=='B':
   assemble([{**v,'video':root/v['video']}],dest)
  else:
   run('ffmpeg','-v','error','-nostdin','-y','-i',root/v['video'],'-map','0:v','-c:v','copy','-an','-movflags','faststart',dest)
