"""Scratch reads for timing. Only the local system synthesizer is needed."""
from pathlib import Path
import subprocess as sp, csv
dest=Path(__file__).resolve().parent
rows=list(csv.DictReader((dest.parents[2]/'02_script/dialogue_script.csv').open()))
for idx,actor,rate in [(2,'Reed',175),(3,'Reed',205),(4,'Eddy',187),(5,'Reed',195)]:
 s=rows[idx-1]['ja']
 for j,sentence in enumerate([s] if idx in (2,5) else s.replace('、','。').rstrip('。').split('。')):
  f=dest/f'L0{idx}-{j}.aiff'
  if not f.exists():sp.run(['say','-v',actor+' (Japanese (Japan))','-r',str(rate),'-o',str(f),sentence],check=True)
  print(f.name,sentence,sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)],text=True).strip(),flush=True)
