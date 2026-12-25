"""Rebuild the offline editions. Only the explicit --fetch switch enables sample downloads."""
from pathlib import Path
import argparse, os, sys, shutil, subprocess
ROOT=Path(__file__).resolve().parents[1]
TMP=ROOT/'.work'
def run(*args):
    argv=[str(a) for a in args]
    print('  +',' '.join(str(a) for a in argv),flush=True)
    env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
    for k in ('DRIFT_SURVEY','DRIFT_MAP','DRIFT_SAMPLES','DRIFT_FPS','DRIFT_SHUTTER','PYTHONPATH'):env.pop(k,None)
    subprocess.run(argv,cwd=ROOT,env=env,check=True)
def py(file,*args):
    run(sys.executable,'-u',file+'.py',*args)
def literature():
    py('studio/book')
    if (ROOT/'sound/Whistle.mp3').exists():
        if (ROOT/'world/Drift.mp4').exists():py('studio/landscape')
        else:py('studio/listening')
def radio(options):
    py('studio/lines')
    py('studio/scenes')
    if options.perform:
        py('studio/acoustic',*(['--fetch'] if options.fetch else []))
    else:
        py('studio/overture')
        run('ffmpeg','-nostdin','-v','error','-y','-i','sound/stems/score.flac','-c:a','pcm_f32le',TMP/'score.wav')
    py('studio/master')
    py('studio/master','--no-score')
    py('studio/stems')
    py('studio/booth')
    py('studio/current',*(['--perform'] if options.perform else []))
    py('studio/watch')
    py('studio/extended')
    py('studio/reels')
    py('studio/reader_audio')
def score(options):
    flags=['--perform'] if options.perform else []
    if options.fetch:flags.append('--fetch')
    py('world/passage',*flags)
    py('world/tide')
def view(options):
    py('world/stills')
    py('world/shoot','--cache','--skip-build','--preset',options.preset)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('part',nargs='?',default='pages',choices=['pages','pdf','radio','coast','movie','all','verify'])
    ap.add_argument('--perform',action='store_true',help='Play the score from the local VSCO cache instead of its included FLAC.')
    ap.add_argument('--fetch',action='store_true',help='Download and verify missing VSCO samples from GitHub. Implies --perform.')
    ap.add_argument('--preset',default='fine',choices=['draft','full','fine'])
    q=ap.parse_args()
    if q.fetch:q.perform=True
    if q.perform and q.part not in ('radio','coast','all'):ap.error('--perform and --fetch require radio, coast or all')
    TMP.mkdir(exist_ok=True)
    (ROOT/'sound'/'stems').mkdir(exist_ok=True,parents=True)
    (ROOT/'sound'/'samples').mkdir(exist_ok=True)
    if q.part!='pdf':
        for exe in ['ffmpeg','ffprobe']:
            if not shutil.which(exe):ap.error('Missing '+exe)
    if q.part=='verify':
        py('studio/verify')
        return
    if q.part in ('pdf','all'):py('studio/press')
    if q.part in ('radio','all'):radio(q)
    if q.part in ('coast','all'):score(q)
    if q.part in ('movie','all'):
        if not shutil.which('xcrun'):ap.error('Movie rendering requires macOS, Metal and Xcode command-line tools.')
        view(q)
    if q.part in ('coast','movie') and (q.part=='coast' or q.preset=='draft'):
        print('The included full film is unchanged. Use movie --preset fine to print a new master.',flush=True)
    if q.part!='coast':literature()
    if q.part=='all' and q.preset!='draft':py('studio/verify')
if __name__=='__main__':main()
