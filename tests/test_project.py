import json
import sys
import subprocess
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
import wave

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
from produce import schedule, CONFIG, OUT
from sound import compose
from guides import groups
from conform import plan


class FilmTests(unittest.TestCase):
    def test_timeline_and_index(self):
        text=(OUT/'timeline.js').read_text().removeprefix("window.FILMS = ").strip().removesuffix(";")
        index=json.loads(text)
        for name in CONFIG:
            cuts=schedule(name)
            self.assertEqual(cuts,index[name]["shots"])
            self.assertEqual(cuts[-1]["end"],4551 if name=="strait" else 192)
        self.assertEqual(schedule("strait")[-1]["first"],4314)
        self.assertEqual(schedule("clash")[-1]["first"],144)

    def test_guides(self):
        all_groups=list(groups())
        self.assertEqual(len(all_groups),16)
        self.assertEqual([s for slug,cuts in all_groups for s in cuts],schedule("strait")[:-1])

    def test_substitution(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"10-grip.mp4"
            path.touch()
            self.assertEqual([(a,b,r) for _,a,b,r in plan(Path(tmp))],
                             [(0,2221,False),(2221,2498,True),(2498,4551,False)])

    def test_sound(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'clash.wav'
            compose("clash",8,path)
            with wave.open(str(path)) as file:
                self.assertEqual(file.getnframes(),48000*8)
                self.assertEqual(file.getnchannels(),2)
            other=Path(tmp)/"second.wav"
            compose("clash",8,other)
            self.assertEqual(other.read_bytes(),path.read_bytes())

    def test_frame_seek(self):
        def render(start,count):
            return subprocess.check_output(["build/film","film/clash.csv","24","320","180",
                str(start),str(start+count),"1","0"],cwd=ROOT)
        seq=render(142,6)
        self.assertEqual(len(seq),6*320*180*4)
        self.assertEqual(seq[2*320*180*4:3*320*180*4],render(144,1))
