"""Voice takes, subtitle timing and audio editor regression tests."""
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import cast
import dub
import produce


class DialogueTests(unittest.TestCase):
    def test_player_and_captions_follow_same_lines(self):
        rows=cast.sheet()
        self.assertEqual(len(rows),17)
        self.assertEqual(len(cast.sheet(efforts=True)),7)
        data=produce.registry(local=False)
        self.assertNotIn('jp',data['clash'])
        long=data['strait']
        self.assertEqual([long['jp'],long['jpPrint']],list(dub.PRINTS))
        self.assertEqual(long['dialogue'],[{key:r[key] for key in ('first','end','zh','ja','role')} for r in rows])
        file=(produce.OUT/'timeline.js').read_text(encoding='utf-8')
        actual=json.loads(file.strip().removeprefix('window.FILMS = ').removesuffix(';'))
        self.assertEqual(actual['strait']['dialogue'],long['dialogue'])
        for lang,name in dub.CAPTIONS.items():
            self.assertEqual((produce.OUT/name).read_text(encoding='utf-8'),dub.captions(rows,lang))
        for n in range(4552):
            tc=dub.stamp(n).replace(',',':')
            h,m,s,ms=map(int,tc.split(':'))
            self.assertEqual(n,round((h*3600+m*60+s+ms/1000)*60))

    def test_reject_malformed_cues(self):
        rows=cast.sheet()
        with TemporaryDirectory() as dest:
            file=Path(dest)/'lines.csv'
            for edit in [dict(first=1),dict(end=4551),dict(role='x'),dict(zh=''),dict(ja='')]:
                with file.open('w',encoding='utf-8') as stream:
                    w=csv.DictWriter(stream,fieldnames=rows[0])
                    w.writeheader()
                    w.writerows([rows[0],rows[1]|edit])
                with self.assertRaises(ValueError):cast.sheet(Path(dest))
        for gain in [-73,9.1,float('nan')]:
            with self.assertRaises(ValueError):cast.bounce(None,gain)

    def test_input_boundaries_and_stems(self):
        sources=cast.recordings(cast.SOURCE)
        for effect in [False,True]:
            for row in cast.sheet(efforts=effect):
                role=row['role']+('-effort' if effect else '')
                n=len(sources[role])
                for span in row['in_out_s'].split():
                    a,b=(round(float(x)*24000) for x in span.split('-'))
                    self.assertTrue(0<=a<b<=n)
        for name in [dub.STEM,dub.WAVE]:
            signal=cast.read(produce.OUT/name)
            self.assertEqual(signal.shape,(4551*800,2))
            self.assertLess(float(np.max(abs(signal))),1.)

    def test_embedded_languages_and_clocks(self):
        for file,source in dub.PRINTS.items():
            path=produce.OUT/file
            v,a,*subs=produce.inspect(path)
            self.assertEqual((v['duration_ts'],v['nb_frames']),(1213600,'4551'))
            self.assertEqual(int(a['nb_frames']),3268)
            self.assertEqual(a['duration_ts'],3346439)
            self.assertEqual([s['tags']['language'] for s in subs],['zho','jpn'])
            self.assertTrue(all(s['codec_name']=='mov_text' and not s['disposition']['default'] for s in subs))
