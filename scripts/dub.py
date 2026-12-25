"""Mux the alternate dub and both optional subtitle streams without recoding picture."""
import argparse
import hashlib
from pathlib import Path
import subprocess as sp
import tempfile

import cast
import screening
from produce import OUT, inspect
from remix import video_hash

FF=screening.FF
PRINTS={'Strait_JP.mp4':'Strait_anime.mp4','Strait_JP_HEVC.mp4':'Strait_HEVC.mp4'}
WAVE='Strait_JP.wav'
STEM='audio/Strait_voice.wav'
CAPTIONS={'zh':'Strait.zh.srt','ja':'Strait.ja.srt'}
FILES=[*PRINTS,WAVE,STEM,*CAPTIONS.values()]


def stamp(frame):
    s,ms=divmod(round(frame*1000/60),1000)
    minute,sec=divmod(s,60)
    return f'{minute//60:02d}:{minute%60:02d}:{sec:02d},{ms:03d}'


def captions(rows,lang):
    return ''.join(f"{i}\n{stamp(r['first'])} --> {stamp(r['end'])}\n{r[lang]}\n\n"
                   for i,r in enumerate(rows,1))


def optional_subtitles(movie):
    """Keep soft subs off at open. movenc may enable the first subtitle despite -disposition 0."""
    streams=inspect(movie)
    expected={int(t['id'],0) for t in streams if t['codec_name']=='mov_text'}
    if len(expected)!=len(CAPTIONS):raise ValueError('Unexpected subtitle track IDs')
    with movie.open('r+b') as fp:
        def boxes(start,end,path):
            while start<end:
                fp.seek(start)
                size=int.from_bytes(fp.read(4),'big')
                kind=fp.read(4)
                if size==1:size=int.from_bytes(fp.read(8),'big')
                if not size:size=end-start
                if end-start<8 or not fp.tell()<=start+size<=end:raise ValueError('Invalid MP4 box')
                if kind==path[0]:
                    if len(path)==1:yield fp.tell(),start+size
                    else:yield from boxes(fp.tell(),start+size,path[1:])
                start+=size
        for start,end in boxes(0,movie.stat().st_size,[b'moov',b'trak',b'tkhd']):
            fp.seek(start)
            version,*flags=fp.read(4)
            track=start+(20 if version==1 else 12)
            if version>1 or end<track+4:raise ValueError('Bad track header')
            fp.seek(track)
            number=int.from_bytes(fp.read(4),'big')
            if number in expected:
                # Clear only track_enabled. Keep in_movie, alternate group and all sample tables.
                fp.seek(start+3)
                fp.write(bytes([flags[-1]&0xfe]))
                expected.remove(number)
        if expected:raise ValueError('Subtitle track header missing')


def audit(movie,base):
    video,audio,zh,ja=inspect(movie)
    if video['codec_name']!=inspect(base)[0]['codec_name'] or video_hash(base)!=video_hash(movie):
        raise ValueError('Unexpected change to the picture packets in '+movie.name)
    if video['time_base']!='1/16000' or video['duration_ts']!=1213600:
        raise ValueError('Incorrect picture clock')
    times=screening.packets(movie,'v')
    if times!=screening.packets(base,'v') or len(times)!=screening.N_VIDEO:
        raise ValueError('Incorrect video packet times or keyframe positions')
    stamps=[i for i,_ in screening.packets(movie,'a')]
    expected=[i*1024+(i+250)//500 for i in range(screening.N_AUDIO)]
    if stamps!=expected or audio['duration_ts']!=screening.N_SAMPLES+7 or audio['time_base']!='1/44100':
        raise ValueError('Invalid AAC timestamps')
    if (audio['codec_name'],audio['channels'],audio['tags']['language'])!=('aac',2,'jpn'):
        raise ValueError('Incorrect audio language or format')
    rows=cast.sheet()
    for i,(track,lang,code) in enumerate([(zh,'zh','zho'),(ja,'ja','jpn')]):
        if (track['codec_name']!='mov_text' or track['tags']['language']!=code
                or track['disposition']['default'] or track['disposition']['forced']):
            raise ValueError('Missing optional captions for '+code)
        text=sp.check_output([*FF,'-i',str(movie),'-map','0:s:'+str(i),
                              '-c:s','srt','-f','srt','pipe:1']).decode('utf-8')
        if text.replace('\r','').strip()!=captions(rows,lang).strip():
            raise ValueError('Embedded captions changed in '+code)
    with movie.open('rb') as stream:h=hashlib.file_digest(stream,'sha256').hexdigest()
    return dict(file=movie.name,sha256=h,unmodified_video_from=base.name,
                frames=len(times),video_clock=video['time_base'],keyframes=sum(k for _,k in times),
                audio_clock=audio['time_base'],audio_packets=len(stamps),audio_seconds=float(audio['duration']),
                subtitle_cues={k:len(rows) for k in CAPTIONS})


def picture_duration():
    # A reordered last GOP can put the last presentation timestamp on
    # a 266-tick decode interval. The shot still ends at 75.85 seconds.
    # Preserve every PTS and DTS, assigning that picture the exact tail.
    count=screening.N_VIDEO
    base=screening.TRACK_TIMESCALE
    last=round((count-1)*base/60)
    length=round(count*base/60)-last
    return rf'setts=pts=PTS:dts=DTS:duration=if(eq(PTS\,{last})\,{length}\,DURATION)'


def mux(source,folder,name):
    opts=['-tag:v','hvc1'] if source.name.endswith('_HEVC.mp4') else []
    sp.run([*FF,'-i',str(source),'-ss','0','-i',str(folder/'track.m4a'),
            '-i',str(folder/CAPTIONS['zh']),'-i',str(folder/CAPTIONS['ja']),
            '-map','0:v:0','-map','1:a:0','-map','2:s:0','-map','3:s:0',
            '-c:v','copy',*opts,'-bsf:v',picture_duration(),'-c:a','copy','-bsf:a',screening.AUDIO_BSF,
            '-c:s','mov_text','-disposition:s:0','0','-disposition:s:1','0',
            '-metadata','title=裂海 · 日语配音','-metadata:s:a:0','language=jpn',
            '-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=简体中文',
            '-metadata:s:s:1','language=jpn','-metadata:s:s:1','handler_name=日本語',
            '-video_track_timescale',str(screening.TRACK_TIMESCALE),
            '-movie_timescale',str(screening.MOVIE_TIMESCALE),
            '-movflags','+faststart',str(folder/name)],check=True)
    optional_subtitles(folder/name)
    print(audit(folder/name,source),flush=True)


def render(destination=OUT,voice_db=0.,effort_db=0.):
    destination.mkdir(exist_ok=True,parents=True)
    rows=cast.sheet()
    with tempfile.TemporaryDirectory(dir=destination,prefix='dub-') as temporary:
        folder=Path(temporary)
        cast.bounce(folder,voice_db,effort_db)
        for lang,name in CAPTIONS.items():
            (folder/name).write_text(captions(rows,lang),encoding='utf-8')
        screening.encode_audio(folder/WAVE,folder/'track.m4a','224k')
        for name,source in PRINTS.items():
            mux(OUT/source,folder,name)
        for file in FILES:
            (destination/file).parent.mkdir(parents=True,exist_ok=True)
            (folder/file).replace(destination/file)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--destination',type=Path,default=OUT)
    p.add_argument('--voice-db',type=float,default=0.)
    p.add_argument('--effort-db',type=float,default=0.)
    render(**vars(p.parse_args()))
