"""Rebuild the two registered surveys and an independent poster from geometry."""
from pathlib import Path
import argparse, os, subprocess
from types import SimpleNamespace
from shoot import D, TMP, render

def make():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--skip-build',action='store_true')
    cli.add_argument('--samples',type=int,default=32)
    a=cli.parse_args()
    TMP.mkdir(exist_ok=True)
    if not a.skip_build:subprocess.run(['sh','make.sh'],cwd=D,check=True)
    q=SimpleNamespace(fps=24,width=1920,height=1080,quality=2)
    for k,t in [('Before',.125),('After',71.875),('Horizon',69.8)]:
        if k!='Horizon':os.environ['DRIFT_MAP']='1'
        else:os.environ.pop('DRIFT_MAP',None)
        target=D/(k+'.jpg')
        stage=TMP/(k+'-new.jpg')
        with (TMP/(k+'-stills.log')).open('wb') as log:
            render(q,[t],['-frames:v','1','-vf','scale=in_range=pc:out_range=pc:out_color_matrix=bt601',
               '-pix_fmt','yuvj444p','-q:v','2','-threads','1',str(stage)],log,a.samples,0.)
        stage.replace(target)
        print(k,target.stat().st_size,'bytes',flush=True)
if __name__=='__main__':make()
