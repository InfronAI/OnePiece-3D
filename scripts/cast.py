"""Second mix with two original, locally designed Japanese performances."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess as sp
import wave

import numpy as np

from mix import RATE, add, eq, envelope, limiter, smooth_gain, space, read, write
from produce import ROOT, OUT

SOURCE=ROOT/'film'/'voices'
N=4551*800
SAMPLES=RATE//60
FF=['ffmpeg','-nostdin','-v','error','-xerror','-y']


def sheet(folder=SOURCE,efforts=False):
    with (folder/('efforts.csv' if efforts else 'lines.csv')).open(encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    last=0
    for row in rows:
        a,b=int(row['first']),int(row['end'])
        if not 0<=last<=a<b<=4314 or (not efforts and (not row['ja'] or not row['zh'])):
            raise ValueError('Invalid spoken cue or overlap at frame '+str(a))
        if row['role'] not in ('fire','ice'):raise ValueError('Missing role')
        row.update(first=a,end=b)
        last=b
    return rows


def recording(path):
    with wave.open(str(path)) as w:
        if (w.getframerate(),w.getnchannels(),w.getsampwidth())!=(24000,1,2):
            raise ValueError('Use 24 kHz mono, 16-bit PCM')
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('float32')/32768.


def fade(x,first,last):
    if len(x)<first+last:raise ValueError('Empty or too short vocal slice')
    x=x.copy()
    x[:first]*=np.sin(np.linspace(0,np.pi/2,first))**2
    x[-last:]*=np.cos(np.linspace(0,np.pi/2,last))**2
    return x


def line(source,row):
    parts=[]
    for span in row['in_out_s'].split():
        a,b=[round(float(t)*24000) for t in span.split('-')]
        if not 0<=a<b<=len(source):raise ValueError('Vocal source out of range')
        parts.append(fade(source[a:b],144,440))
    data=np.concatenate(parts)
    samples=(row['end']-row['first'])*SAMPLES
    speed=round(24000*float(row['pitch']))
    tempo=len(data)*RATE/(samples*speed)
    if not .5<=tempo<=2:raise ValueError('Unsuitable rate for cue '+str(row['first']))
    # Pitch is set for the character first. Overlap-add then times the phrase
    # to the picture without moving the voice to a different register.
    command=[*FF,'-f','f32le','-ar',str(speed),'-ac','1','-i','pipe:0',
             '-af',f'aresample={RATE},atempo={tempo:.8f}','-f','f32le','pipe:1']
    audio=sp.check_output(command,input=data.astype('<f4').tobytes())
    x=np.frombuffer(audio,'<f4')
    if abs(len(x)-samples)>.090*RATE:raise ValueError('Vocal timing error')
    x=fade(np.pad(x[:samples],(0,max(0,samples-len(x)))),208,1050)
    x=x/np.max(np.abs(x)+1.e-6)
    return np.tanh(1.9*x).astype('float32')


def recordings(folder):
    meta=json.loads((folder/'input.json').read_text(encoding='utf-8'))
    sources={}
    for k in ('ice','fire','ice-effort','fire-effort'):
        setting=meta['recordings'][k]
        path=folder/(k+'.wav')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=setting['sha256']:
            raise ValueError('Recording does not match '+path.name)
        sources[k]=recording(path)
        if len(sources[k])!=setting['samples']:raise ValueError('Incorrect source length')
    return sources


def voices(folder=SOURCE,effort_db=0.):
    raw=recordings(folder)
    mix=np.zeros((N,2),np.float32)
    for r in sheet(folder)+sheet(folder,True):
        effect='ja' not in r
        x=line(raw[r['role']+('-effort' if effect else '')],r)
        body=r['role']=='fire'
        points=[(10,-52),(63,-23),(132,-2),(216,2.7 if body else .3),(420,-.9),
                (700,-.8),(1440,.9),(2550,1.7),(4700,2.4 if body else 1.2),
                (7980,.2),(12100,-7),(18000,-23)]
        z=eq(x[:,None],points)[:,0]
        power=envelope(np.column_stack([z,z]),.03)[1]
        active=power[power>.12*power.max()]
        level=float(r['level_db'])+(effort_db if effect else 0.)
        s=10**(level/20)/np.sqrt(np.mean(active**2))
        pan=float(r['pan'])
        # A narrow direct signal, a short rock reflection across the strait,
        # and a diffuse tail. The gap before the reflection keeps consonants clear.
        at=r['first']/60
        add(mix,at,z*s,pan)
        add(mix,at+.064,z*s*.092,-.61*pan)
        add(mix,at+.119,z*s*(-.052),.96*pan)
    wet=space(mix,1.34,.033,9607)
    return limiter(mix+.174*wet,.81)


# Dampen the low mids of the dialogue and preserve the two drums on the
# downbeat. The separate fader sheet rides the entire mix between shots.
EQUALIZER=[[10,-12],[24,0.4],[44,1.64],[58,1.73],[68,0.83],[90,-1.76],[118,-0.36],[152,0.34],[186,0.11],
           [252,-2.3],[315,-1.15],[470,0.02],[662,-0.41],[1120,-1.39],[1580,0.13],
           [2150,-0.06],[3120,-0.76],[4230,0.4],[6120,0.94],[8120,0.32],[11700,0.98],
           [14000,0.07],[15250,-3.1],[16100,-11],[18200,-16],[21000,-32]]


def dub(bed,voice,gain_db=0.,folder=SOURCE):
    if bed.shape!=voice.shape or bed.shape!=(N,2):raise ValueError('Vocal mix length')
    # Open a space mainly in the centre channel, leaving the sub-bass and
    # the stereo spray present even at the loudest phrase.
    step,power=envelope(voice,.01)
    key=np.clip((power-.009)*11,0.,1.)
    hold=np.pad(key,(15,5))
    key=np.maximum.reduce([hold[i:i+len(key)] for i in range(21)])
    key=np.convolve(key,np.hanning(23)/11,mode='same')
    env=smooth_gain(len(bed),step,key)[:,None]
    center=bed.mean(axis=1,keepdims=True)
    relief=eq(center,[(12,0),(73,-.3),(185,-2.4),(325,-4.9),(940,-6.5),
                      (2210,-6.3),(4190,-5.2),(6900,-2.1),(16600,-.3)])
    stem=voice*10**((gain_db-.83)/20)
    combined=bed+env*(relief-1.132*center-.135*(bed-center))+stem
    premix=eq(limiter(combined,.805),EQUALIZER,8192)
    with (folder/'levels.csv').open(encoding='utf-8') as stream:
        keys=[(int(r['frame']),float(r['db'])) for r in csv.DictReader(stream)]
    times,levels=zip(*keys)
    if times[0]!=0 or times[-1]!=4550 or min(np.diff(times))<=0 or max(map(abs,levels))>9.:
        raise ValueError('Invalid mix keyframes')
    curve=np.interp(np.arange(N)/SAMPLES,times,levels).astype('float32')
    return limiter(premix*10**(curve[:,None]/20),.829)


def bounce(folder,voice_db=0.,effort_db=0.):
    if any(not -72<=gain<=9 for gain in (voice_db,effort_db)):
        raise ValueError('Use a gain between -72 and +9 dB')
    v=voices(SOURCE,effort_db)
    write(folder/'audio'/'Strait_voice.wav',v)
    write(folder/'Strait_JP.wav',dub(read(OUT/'strait.wav'),v,voice_db))
