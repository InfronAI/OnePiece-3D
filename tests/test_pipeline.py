"""Offline regression tests. No original reference video or network is needed."""
from decimal import Decimal
import csv
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import cadence
import edit
import infron
import music
import produce
import screening

FILM=ROOT/'film'
OUT=ROOT/'out'


class EditTests(unittest.TestCase):
    def test_retime_and_corrupt_specs(self):
        self.assertEqual([i for _,i in edit.retime(5,['take',4,7])],[4,5,5,6,6])
        self.assertEqual([i for _,i in edit.retime(5,['take',0,13,[[3,6]]])],[0,2,4,6,12])
        for spec in (['../t',0,4],['a',2,1],['a',0,2,[[4,1]]],['x',1,8,[[1,5],[2,4]]],
                     ['x',1,8,[[1,5],[1,6]]],['x',1,8,[[2,7.3]]]):
            with self.subTest(spec=spec),self.assertRaises(ValueError):edit.retime(5,spec)

    def test_source_map_and_coverage(self):
        book=json.loads((FILM/'takes.json').read_text())
        registry=produce.registry(local=False)
        self.assertNotIn('reference',registry['strait'])
        for title in produce.CONFIG:
            timeline=edit.timeline(title)
            reels,indices=edit.flatten(timeline)
            raw=[]
            for r in reels:
                self.assertEqual(r.base,len(raw))
                raw.extend((r.take,i) for i in range(r.first,r.stop))
            self.assertEqual([row.number for row in timeline],list(range(len(timeline))))
            playback=[]
            for first,tag,sequence in registry[title]['runs']:
                self.assertEqual(first,len(playback))
                playback.extend((tag,i) for i in sequence)
            with (OUT/f'{title}-edit.csv').open(encoding='utf-8') as f:
                decisions=list(csv.DictReader(f))
            self.assertEqual(len(decisions),len(timeline))
            for row,i,viewer,d in zip(timeline,indices,playback,decisions,strict=True):
                where=row.take,row.local
                self.assertEqual(where,viewer)
                self.assertEqual(where,raw[i] if i>=0 else ('-',-1))
                self.assertEqual(where,(d['source'],int(d['source_frame_24'])))
                self.assertEqual((row.number,row.scene,row.offset),
                                 (int(d['master_frame']),d['scene'],int(d['shot_frame'])))
                if row.take in book:
                    self.assertTrue(0<=row.local<book[row.take]['frames'])
            self.assertTrue(all(shot['end']-shot['first']>1 for shot in registry[title]['shots']))

    def test_timing_and_black(self):
        rows=edit.timeline('strait')
        self.assertEqual(len(edit.HITS),52)
        self.assertEqual([r.number for r in rows if r.take=='-'],list(range(4314,4551)))
        for n,scene,take,index in [(549,'block','art03a',52),(557,'block','art03a',52),(622,'kick','art27b',69),
                                    (2485,'blast','art11a',90),(2498,'wake','art32b',5)]:
            self.assertEqual((rows[n].scene,rows[n].take,rows[n].local),(scene,take,index))
        short=edit.timeline('clash')
        self.assertEqual([r.number for r in short if r.take=='geometry'],list(range(113,150)))
        self.assertEqual((short[144].scene,short[144].local),('impact',144))
        self.assertEqual((len(rows),len(short)),(4551,192))

    def test_motion_boundaries_and_trimming(self):
        rows=edit.timeline('strait')
        holds=cadence.read_holds()
        counts=json.loads((FILM/'takes.json').read_text())
        for selection in (rows,rows[5:135],rows[4301:],rows[::4],rows[4314:]):
            reels,samples=cadence.samples(selection,holds)
            original=[r for r in selection if r.take!='-']
            self.assertEqual(len(samples),len(original))
            source=[]
            for reel in reels:
                self.assertEqual(len(source),reel.base)
                self.assertLessEqual(reel.stop,counts[reel.take]['frames'])
                source.extend((reel.take,i) for i in range(reel.first,reel.stop))
            self.assertEqual([s.index for s in samples],sorted(s.index for s in samples))
            if samples:self.assertEqual(samples[-1].index+int(samples[-1].phase>0),len(source)-1)
            for row,s in zip(original,samples,strict=True):
                self.assertTrue(0<=s.phase<=1)
                self.assertEqual((row.take,s.source),source[s.index])
                if 0<s.phase<1:
                    self.assertNotIn(row.number,edit.HITS)
                    self.assertNotIn((row.take,s.source+1),holds)
                    self.assertEqual((row.take,s.source+1),source[s.index+1])
                    self.assertAlmostEqual(s.source+s.phase,row.position,places=6)
                else:
                    self.assertEqual(row.local,s.source+s.phase)

    def test_coverage_after_camera_roll(self):
        lens=json.loads((FILM/'lens.json').read_text())
        for title,(fps,w,h,*_) in produce.CONFIG.items():
            short=title=='clash'
            for row in edit.timeline(title):
                params=edit.cue(row,{} if short else lens,{},short)
                self.assertEqual(len(params),20)
                self.assertTrue(all(map(math.isfinite,params)))
                x,y,k,angle=params[4:8]
                c,s=abs(math.cos(angle)),abs(math.sin(angle))
                # Rectangular footprint, measured in the plate's normalized UV.
                hw=abs(k)*(w/h*c+s)*9/32
                hh=abs(k)*(w/h*s+c)/2
                self.assertGreaterEqual(min(x-hw,y-hh,1-x-hw,1-y-hh),-1e-7,row)

    def test_light_knots(self):
        for variant in ('anime','render'):
            for name in ('light','trim'):
                with (FILM/f'{name}-{variant}.csv').open() as f:keys=list(csv.DictReader(f))
                frames=[int(k['frame']) for k in keys]
                self.assertEqual(frames,sorted(set(frames)))
                self.assertEqual(frames[-1],4313)
                for s in produce.schedule('strait')[:-1]:
                    samples=[int(k['frame']) for k in keys if k['scene']==s['scene']]
                    self.assertEqual((samples[0],samples[-1]),(s['first'],s['end']-1))


class BudgetAndAudioTests(unittest.TestCase):
    def test_native_video_audio_defaults_on_and_respects_explicit_opt_out(self):
        for option, expected in [({}, True), ({'generate_audio':False}, False),
                                 ({'generate_audio':'false'}, False), ({'generate_audio':True}, True)]:
            with self.subTest(option=option), tempfile.TemporaryDirectory() as folder, \
                    patch.object(infron, 'WORK', Path(folder)), \
                    patch.object(infron, 'ledger', return_value=(0,0,[])), \
                    patch.object(infron, 'api', return_value={'task_id':'trial', 'status':'queued'}) as call:
                for name in ['receipts','jobs','input']:
                    (Path(folder)/name).mkdir()
                (Path(folder)/'input'/'ref.png').write_bytes(b'reference')
                job = dict(model='reference25', prompt='test', seed=42, duration=4,
                           images=['ref.png'], inline=True, **option)
                infron.save(Path(folder)/'jobs'/'trial.json', job)
                infron.submit('trial', '', 100)
                call.assert_called_once()
                self.assertIs(call.call_args.kwargs['json']['generate_audio'], expected)
                self.assertEqual("原声音轨" in call.call_args.kwargs['json']['prompt'], expected)

    def test_offline_ledger_and_cap(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(infron,'WORK',Path(folder)):
            work=Path(folder)
            (work/'receipts').mkdir()
            (work/'jobs').mkdir()
            spent,pending,rows=infron.ledger()
            self.assertEqual((spent,pending),(Decimal('92.608908'),0))
            self.assertEqual(len(rows),41)
            self.assertEqual(sum(r['status']=='completed' for r in rows),39)
            self.assertEqual(sum(r['status']=='rejected' for r in rows),2)
            duplicate=rows[0]
            infron.save(infron.receipt(duplicate['name']),duplicate)
            self.assertEqual(infron.ledger()[:2],(spent,0))
            infron.save(infron.receipt('pending'),dict(name='pending',reserve='4.0',cost=None))
            self.assertEqual(infron.ledger()[:2],(spent,Decimal('4')))
            infron.save(work/'jobs'/'test.json',dict(model='reference25',duration=4,resolution='720p'))
            with patch.object(infron,'api',side_effect=AssertionError('Network call')):
                for name,cap in (('test',100),('pending',100),(duplicate['name'],100),('test',101),
                                 ('test','NaN'),('test',0)):
                    with self.assertRaises(ValueError):infron.submit(name,'',cap)

    def test_audio_alignment_and_midi(self):
        for path in (OUT/'strait.wav',OUT/'audio/Strait_score.wav',OUT/'audio/Strait_foley.wav'):
            with wave.open(str(path)) as w:
                self.assertEqual((w.getframerate(),w.getnchannels(),w.getsampwidth()),(48000,2,2))
                self.assertEqual(w.getnframes(),4551*800)
        notes=music.score()
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'score.mid'
            music.write_midi(notes,path)
            self.assertEqual(path.read_bytes(),(OUT/'audio/Strait.mid').read_bytes())

    def test_hevc_clock(self):
        pts=[round(i*screening.TRACK_TIMESCALE/60) for i in range(screening.N_VIDEO+1)]
        self.assertEqual(set(b-a for a,b in zip(pts,pts[1:])),{266,267})
        self.assertEqual(pts[-1],1213600)
        stamp=[i*1024+(i+250)//500 for i in range(screening.N_AUDIO+1)]
        self.assertEqual(stamp[-1],3346439)
        self.assertEqual(sum(b-a==1025 for a,b in zip(stamp,stamp[1:])),7)
