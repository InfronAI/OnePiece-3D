"""Checks on the portable viewer, the shared cut and the local replacement path."""
import csv
from dataclasses import replace
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import cadence
import conform
import edit
import nle
import produce
import release

OUT=produce.OUT


def variable(name,prefix):
    script=(OUT/name).read_text(encoding='utf-8').strip()
    if not script.startswith(prefix) or not script.endswith(';'):
        raise ValueError('Invalid viewer index')
    return json.loads(script[len(prefix):-1])


class ReviewRoom(unittest.TestCase):
    def test_fractional_source_positions(self):
        index=variable('timeline.js','window.FILMS = ')
        long=index['strait']
        samples=cadence.sample_map(edit.timeline('strait'))
        actual={int(i):value for i,value in long['positions'].items()}
        self.assertEqual(actual,{i:round(a+p,4) for i,(a,b,p) in enumerate(samples) if a!=b})
        self.assertTrue(all(0<=i<4314 and v>=0 for i,v in actual.items()))
        self.assertFalse(set(actual).intersection(edit.HITS))
        self.assertNotIn('positions',index['clash'])
        layers={str(i):['art09a',86] for i in range(2208,2211)}
        layers.update({str(i):['art01a',75] for i in range(25)})
        layers.update({str(i):['art10a',88] for i in range(2338,2344)})
        layers.update({str(i):['art15a',73] for i in (3473,3474)})
        layers['3515']=['art15a',94]
        layers.update({str(i):['art16a',75] for i in range(3754,3848)})
        layers.update({str(i):['art19a',2] for i in range(4032,4100)})
        self.assertEqual(long['backgrounds'],layers)
        self.assertNotIn('backgrounds',index['clash'])

    def test_shot_roles(self):
        index=variable('timeline.js','window.FILMS = ')
        self.assertEqual(index['strait']['staging'],[list(v) for v in edit.STAGING])
        self.assertNotIn('staging',index['clash'])
        stop=0
        for a,b,kind,module,description in edit.STAGING:
            self.assertLessEqual(stop,a)
            self.assertTrue(a<b<=4314)
            self.assertTrue(description and kind in ('overlay','tint','backdrop','ink'))
            self.assertTrue((ROOT/'engine'/(module+'.metal')).is_file() or
                            (ROOT/'engine'/(module+'.hpp')).is_file())
            stop=b
        for name in ('strait','clash'):
            with (OUT/(name+'-edit.csv')).open(encoding='utf-8') as stream:
                rows=[(v['source_role'],v['module']) for v in csv.DictReader(stream)]
            self.assertEqual(rows,[edit.source_role(name,row) for row in edit.timeline(name)])
            if name=='clash':
                self.assertEqual(rows[113:150],[('geometry','')]*37)
                self.assertEqual({role for role,module in rows},{'drawing','geometry'})
                continue
            self.assertEqual(rows.count(('black','')),237)
            self.assertEqual(sum(role=='tint' for role,module in rows),3459)
            self.assertEqual([i for i,r in enumerate(rows) if r==('ink','finish')],
                             [*range(2080,2090),*range(2485,2501)])
            for a,b in [(25,150),(201,520),(568,1768),(1908,2080),(2092,2208),
                        (2221,2338),(2360,2485),(2501,3412),(3582,3635),
                        (3696,3742),(3971,4032),(4100,4314)]:
                self.assertTrue(all(role=='tint' for role,module in rows[a:b]))
                self.assertNotEqual(rows[a-1][0],'tint')
                self.assertNotEqual(rows[b][0],'tint')

    def test_clean_plates_and_partial_seeks(self):
        rows=edit.timeline('strait')
        guard=edit.Reel('art09a',86,87,0)
        face=edit.Reel('art10a',88,89,0)
        jaw=edit.Reel('art15a',73,74,0)
        flame=edit.Reel('art15a',94,95,0)
        wing=edit.Reel('art16a',75,76,0)
        background=edit.Reel('art01a',75,76,0)
        shelf=edit.Reel('art19a',2,3,0)
        self.assertEqual(edit.underpaintings(rows),[background,guard,face,jaw,flame,wing,shelf])
        self.assertEqual(edit.underpaintings(rows[4032:4100]),[shelf])
        self.assertEqual(edit.underpaintings(rows[4100:]),[])
        self.assertEqual(edit.underpaintings(rows[:25]),[background])
        self.assertEqual(edit.underpaintings(rows[25:101]),[])
        for i in range(3754,3848):
            self.assertEqual(edit.underpaintings(rows[i:i+1]),[wing])
            self.assertEqual(edit.underpaintings([replace(rows[i],take='custom')]),[])
        self.assertEqual(edit.underpaintings(rows[25:2208]+rows[2211:2338]+rows[2344:3473]+rows[3475:3515]+rows[3516:3754]+rows[3848:4032]+rows[4100:]),[])
        for span,plate,take,source in [(range(2208,2211),guard,'art09a',88),
                                       (range(2338,2344),face,'art28b',67),
                                       (range(3473,3475),jaw,'art15a',72),
                                       (range(3515,3516),flame,'art15a',95)]:
            for i in span:
                self.assertEqual(edit.underpaintings(rows[i:i+1]),[plate])
                self.assertEqual((rows[i].take,rows[i].position),(take,source))
                self.assertEqual(edit.underpaintings([replace(rows[i],take='custom')]),[])
                self.assertEqual(edit.underpaintings([replace(rows[i],position=source+1)]),[])
        self.assertEqual(edit.underpaintings([rows[2208],rows[654]]),[guard])
        for name in ('strait','clash'):
            with (OUT/(name+'-edit.csv')).open(encoding='utf-8') as stream:
                actual=[(r['background'],int(r['background_frame_24'])) for r in csv.DictReader(stream)]
            self.assertEqual(actual,[edit.background(row) for row in edit.timeline(name)])

    def test_sparse_plate_order(self):
        rows=edit.timeline('strait')
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'cue.tsv'
            for ids,wanted in [([642,657,2209,2341],[0,0,1,2]),([2341],[1]),
                               ([2341,2209,657],[2,1,0]),([657],[0]),
                               ([3827,3832,2208,646,2341,3848],[3,3,1,0,2,0]),([3812],[1]),
                               ([0,3812,642,2341,25],[1,3,0,2,0]),
                               ([3515,3474,3473,3514],[2,1,1,0]),
                               ([3812,4044,3473,0,2208,3515,2341],[6,7,4,1,2,5,3]),
                               ([4044,0,3812,642,2341,25],[4,1,3,0,2,0])]:
                part=[rows[n] for n in ids]
                edit.write_map('strait',part,list(range(len(ids))),path)
                layers=[int(float(l.split()[-1])) for l in path.read_text().splitlines()]
                self.assertEqual(layers,wanted)

    def test_review_numbers(self):
        data=variable('levels.js','window.LIGHT_CURVES = ')
        for key in ['reference','render','anime']:
            self.assertEqual(len(data[key]),4551)
            self.assertTrue(all(isinstance(n,int) and 0<=n<=255 for n in data[key]))
            changes=data['changes'][key]
            self.assertEqual((len(changes),changes[0]),(4551,0))
            self.assertTrue(all(isinstance(n,int) and 0<=n<=255000 for n in changes))
        if 'review' not in data:
            self.assertFalse((OUT/'comparison.json').is_file())
            return
        with (OUT/'frame-comparison.csv').open(encoding='utf-8') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual([int(r['frame']) for r in rows],list(range(4551)))
        with (OUT/'shot-comparison.csv').open(encoding='utf-8') as f:
            summaries={r['scene']:r for r in csv.DictReader(f)}
        for key in ('reference','anime','render'):
            self.assertEqual(data['changes'][key],[round(float(r[key+'_change'])*1000) for r in rows])
        for key in ['anime','render']:
            audit=data['review'][key]
            ssim=[round(float(r[key+'_ssim_yuv'])*1000000) for r in rows]
            delta=[round(abs(float(r[key+'_y'])-float(r['reference_y']))*1000) for r in rows]
            self.assertEqual(audit,dict(ssim=ssim,luma=delta))
            for shot in produce.schedule('strait'):
                start,stop=shot['first'],shot['end']
                self.assertTrue(all(r['scene']==shot['scene'] for r in rows[start:stop]))
                summary=summaries[shot['scene']]
                y_peak=max(range(start,stop),key=delta.__getitem__)
                change=data['changes']
                motion_peak=max(range(start+1,stop),key=lambda i:abs(change['reference'][i]-change[key][i]))
                self.assertEqual(y_peak,int(summary[key+'_peak_error_frame']))
                self.assertEqual(motion_peak,int(summary[key+'_peak_change_error_frame']))

    def test_timeline_exports(self):
        exports=list(nle.projects())
        self.assertEqual(len(exports),5)
        for file,title,variant in exports:
            seq=json.loads(file.read_text(encoding='utf-8'))
            self.assertEqual(seq,nle.project(title,variant))
            video,audio=seq['tracks']['children']
            count=seq['metadata']['strait']['frames']
            rate=seq['metadata']['strait']['frame_rate']
            if title=='strait':
                events={int(m['marked_range']['start_time']['value']) for clip in video['children']
                        for m in clip['markers']}
                if variant=='render':
                    self.assertIn(557,events)
                    self.assertNotIn(549,events)
                else:
                    self.assertTrue({23,31,38,101,120,127,150,154,160,162,177,201,217,222,289,338,361,438,445,
                                     461,467,478,488,492,504,549,558,622,657,662,727,942,949,
                                     955,978,985,993,1043,1112,1160,1200,1215,1248,
                                     1346,1389,1417,1437,1497,1520,1527,1537,1660,1767,1913,1967,2019,2062,2070,
                                     2092,2134,2174,2177,2208,2281,2301,2338,2357,2362,2371,2381,2428,2455,2496,
                                     2523,2726,2762,2841,2875,2969,3003,3382,3415,
                                     3463,3473,3515,3576,3585,3611,3646,3693,3710,3714,3809,3810,3933,3987,4003,4014,4159,4168,4306}<=events)
                    self.assertNotIn(557,events)
            if variant=='jp':
                self.assertEqual(len(audio['children'][0]['markers']),17)
            for track in (video,audio):
                cursor=0
                for clip in track['children']:
                    link=clip['media_references']['DEFAULT_MEDIA']['target_url']
                    self.assertEqual(Path(link).name,link)
                    self.assertTrue((file.parent/link).is_file())
                    span=clip['source_range']
                    self.assertEqual(span['start_time']['value'],cursor)
                    cursor+=span['duration']['value']
                    for marker in clip['markers']:
                        item=marker['marked_range']
                        lo=item['start_time']['value']
                        self.assertGreaterEqual(lo,span['start_time']['value'])
                        self.assertLessEqual(lo+item['duration']['value'],cursor)
                self.assertEqual(cursor*rate,count*span['duration']['rate'])

    def test_release_redaction_guard(self):
        fake=b'Z'*22
        for marker in [b'sk-'+fake,b'Bearer '+fake,b'X-Goog-'+b'Signature='+fake,b'X-Amz-'+b'Signature='+fake]:
            self.assertIsNotNone(release.SECRET.search(marker))
        self.assertIsNone(release.SECRET.search(b'frame 2197 art09a'))

    def test_portable_selection(self):
        entries=[p.relative_to(ROOT).as_posix() for p in release.files()]
        self.assertEqual(len(set(entries)),len(entries))
        self.assertEqual(sum(k.startswith('film/takes/') for k in entries),33)
        self.assertFalse(any(k.startswith(('reference/','build/','release/','.env')) for k in entries))
        self.assertFalse(any('..' in Path(k).parts for k in entries))
        player=produce.serialize(produce.registry(local=False))
        self.assertNotIn('reference/',player)
        self.assertNotIn(str(ROOT),player)


class ReplacementChecks(unittest.TestCase):
    def test_duration_is_exact(self):
        # yuv420p, two 4 x 2 frames
        data=bytes(range(24))
        sink=io.BytesIO()
        conform.transfer(io.BytesIO(data),sink,2,4,2)
        self.assertEqual(sink.getvalue(),data)
        for invalid in [data[:-1],data[:12],data+b'!',b'']:
            with self.assertRaises(RuntimeError):
                conform.transfer(io.BytesIO(invalid),io.BytesIO(),2,4,2)

    def test_interrupted_replacement_leaves_no_artifacts(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            source=root/'10-grip.mp4'
            out=root/'edited.mp4'
            source.touch()
            def interrupted(parts,w,h,tmp):
                tmp.write_bytes(b'partial')
                raise RuntimeError('test cancellation')
            with patch.object(conform,'assemble',interrupted),self.assertRaises(RuntimeError):
                conform.render(root,out)
            self.assertEqual(list(root.iterdir()),[source])
            out.write_bytes(b'keep')
            with self.assertRaises(ValueError):
                conform.render(root,out)
            self.assertEqual(out.read_bytes(),b'keep')
