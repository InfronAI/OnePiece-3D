"""Rebalance the saved stereo stems and replace AAC without transcoding a single frame."""
import argparse
from pathlib import Path
import subprocess as sp
import tempfile

import mix
from produce import BUILD, OUT, check, inspect
from screening import packets

FF=['ffmpeg','-nostdin','-v','error','-xerror']
MASTERS={'anime':('Strait_anime.mp4','256k'),'render':('Strait.mp4','224k')}


def video_hash(path):
    return sp.check_output([*FF,'-i',str(path),'-map','0:v:0','-c:v','copy','-an',
                            '-f','hash','-hash','sha256','pipe:1']).strip()


def remux(source,wav,dest,rate):
    if source.resolve()==dest.resolve():raise ValueError('Use a separate output directory')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        fresh=Path(tmp)/'cut.mp4'
        sp.run([*FF,'-i',str(source),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-map_metadata','0',
                '-c:v','copy','-video_track_timescale','16000','-c:a','aac','-b:a',rate,'-ar','48000',
                # Use the same edit-list timebase as the H.264 encoder. 75.85 s is
                # exactly 75850 ticks here. The video and audio clocks are independent.
                '-movie_timescale','1000','-movflags','+faststart',str(fresh)],check=True)
        check(fresh,1902,1080,60,4551,True)
        v,a=inspect(fresh)
        if (v['time_base'],v['duration_ts'],a['time_base'],a['duration_ts'])!=(
                '1/16000',1213600,'1/48000',3640800):
            raise ValueError('Remux changed the video or audio duration')
        if video_hash(source)!=video_hash(fresh) or packets(source,'v')!=packets(fresh,'v'):
            raise ValueError('Unexpected change of picture packets or timestamps')
        fresh.replace(dest)
    print('Verified original H.264 packets and timing:',dest.name,flush=True)


def render(destination,score_db=0.,foley_db=0.,pictures=None):
    if destination.resolve()==OUT.resolve():raise ValueError('Render a separate mix before replacing any master')
    if not(-40<=score_db<=12 and -40<=foley_db<=12):raise ValueError('Gain must be in [-40,+12] dB')
    destination.mkdir(exist_ok=True,parents=True)
    mix_path=destination/'strait.wav'
    mix.write(mix_path,mix.remix(OUT/'audio',score_db,foley_db))
    if pictures:
        for variant in MASTERS if pictures=='both' else [pictures]:
            movie,rate=MASTERS[variant]
            remux(OUT/movie,mix_path,destination/movie,rate)
    return mix_path


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination',type=Path,default=BUILD/'remix')
    parser.add_argument('--score-db',type=float,default=0.)
    parser.add_argument('--foley-db',type=float,default=0.)
    parser.add_argument('--pictures',choices=['anime','render','both'])
    print(render(**vars(parser.parse_args())))
