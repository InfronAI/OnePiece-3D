"""Regression coverage for the long-form workflow. All edits and clips are local fixtures."""
from pathlib import Path
import json
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from scripts.trial_audio import SOUND_DIRECTION, audio_issue
from studio import project_engine as pe, screenplay, segments, sequence_cut


class SequenceTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(pe, "ROOT", root))
        self.enterContext(patch.object(pe, "PROJECTS_DIR", root/"projects"))
        pe.create_project("film", "风暴")
        self.p = root/"projects"/"film"
        self.art = "01_charter/style.png"
        self.first = "03_segments/start.png"
        for rel in [self.art, self.first]:
            Image.new("RGB", (640, 360), "navy").save(self.p/rel)
        pe.update_step("film", "project_charter", dict(status="approved", advance=True,
            art_direction=dict(revision=0, references=[dict(rel_proj=self.art,focus="人物造型",note="眼睛")],
                               direction="蓝",confirmed=True)))
        self.doc = dict(title="海上", scenes=[
            dict(id="D01",title="起锚",body="【+0秒】摇晃。\n甲「起锚！」\n【+15秒】离岸。",seconds=16),
            dict(id="D02",title="转向",body="【+0秒】掌舵。\n【+14秒】目视前方。\n乙「右转。」",seconds=22),
            dict(id="D03",title="到达",body="抛锚。",seconds=17)])
        pe._atomic_write(self.p/"02_script/dialogue_ja.json",{"乙「右转。」":"右へ。"})
        self.publish()

    def publish(self, action="confirm"):
        sp = screenplay.view(self.p)
        return screenplay.save("film",dict(action=action,document=self.doc,revision=sp["revision"],
                                            production_key=sp["production_key"]))

    def view(self):
        return segments.view(self.p)

    def post(self, action, index=0, **data):
        token = data.pop("token", self.view()["info"]["token"])
        res = segments.update("film",dict(action=action,index=index,token=token,**data))
        return res["payload"] if action=="export" else res["sequence"]

    def test_migration_keeps_only_active_progress_and_preserves_archives(self):
        st = pe.load_project_state("film")
        st.update(schema_version=2, current_step="short_shots")
        for sid in ["key_storyboard","voice_premix","animatic_layout","audio_mastering"]:
            st["steps"][sid].update(status="approved",note="历史记录")
        for k in segments.STEPS[:-1]:
            st["steps"].pop(k)
        pe._atomic_write(self.p/"project_state.json",st)
        p = pe.get_project_detail("film")
        self.assertEqual(p["current_step"],"segments")
        self.assertEqual(pe.list_projects()[0]["done_steps"],2)
        self.assertEqual(pe.list_projects()[0]["total_steps"],6)
        self.assertEqual(pe.load_project_state("film")["steps"]["key_storyboard"]["note"],"历史记录")
        before = (self.p/"project_state.json").read_bytes()
        pe.get_project_detail("film")
        self.assertEqual((self.p/"project_state.json").read_bytes(),before)
        with self.assertRaises(ValueError):
            pe.update_step("film","segments",dict(status="approved",advance=True))
        self.assertEqual(self.post("confirm",step="segments")["info"]["approved"],["segments"])
        self.assertEqual(pe.get_project_detail("film")["current_step"],"segment_trials")
        self.assertFalse((self.p/"02_short_shots/plan.json").exists())

    def test_range_rebases_original_cues_and_dialogue_only_once(self):
        data=self.post("save",changes={"end":30,"goal":"同一只手"})
        a,b=data["rows"]
        self.assertEqual([a["seconds"],b["seconds"]],[30,25])
        self.assertIn("【16 秒】掌舵。",a["prompt"])
        self.assertNotIn("右へ",a["prompt"])
        self.assertIn("【0 秒】目视前方。",b["prompt"])
        self.assertIn("乙「右へ。」",b["prompt"])
        self.assertIn("【8 秒】抛锚。",b["prompt"])
        self.assertEqual(b["sections"][0]["offset"],14)
        self.assertEqual(b["sections"][0]["start"],30)
        self.assertTrue((self.p/"03_segments/versions/00000.json").is_file())

    def test_action_references_follow_absolute_time_across_cuts(self):
        plan=segments.read_plan(self.p,segments.source(self.p))
        first=dict(at=12,file=self.first,title="浪头")
        last=dict(at=32,file=self.first,title="靠岸")
        plan["rows"][0]["concept_frames"]=[first,last]
        segments.write(self.p/segments.PLAN,plan)
        self.assertNotIn("concept_frames",self.view()["rows"][0]["settings"])
        rows=self.post("save",changes={"end":30})["rows"]
        self.assertEqual([r["concept_frames"] for r in rows],[[first],[last]])
        rows=self.post("split",at=12)["rows"]
        self.assertNotIn("concept_frames",rows[0])
        self.assertEqual(rows[1]["concept_frames"],[first])
        rows=self.post("merge",index=1)["rows"]
        self.assertEqual(rows[1]["concept_frames"],[first,last])

    def test_motion_direction_in_auto_prompt_preserves_director_text(self):
        for row in self.view()["rows"]:
            self.assertIn("固定参照", row["generated"])
            self.assertIn("支点", row["generated"])
            self.assertIn("惯性", row["generated"])
        custom = "船身向右，岸桩不动。"
        row = self.post("save", changes={"override": custom})["rows"][0]
        self.assertEqual(row["override"], custom)
        self.assertEqual(row["prompt"], custom+"\n"+SOUND_DIRECTION)
        saved=self.post("save",changes={"override":row["prompt"]})["rows"][0]
        self.assertEqual(saved["prompt"], row["prompt"])
        self.assertIn("固定参照", row["generated"])

    def test_longest_kling_windows_and_short_remainder(self):
        scenes = [dict(seconds=n) for n in (16, 22, 17, 18, 15, 22, 22, 24, 20, 19, 18, 16, 18, 24, 18, 11)]
        self.assertEqual(list(segments.boundaries(scenes)), [45,90,135,180,225,270,300])
        self.assertEqual(list(segments.boundaries([dict(seconds=91)])), [45,88,91])
        self.assertEqual(list(segments.boundaries([dict(seconds=45)])), [45])
        a,b = self.view()["rows"]
        self.assertEqual(a["settings"]["duration"],45)
        self.assertEqual(b["settings"]["duration"],10)
        self.assertIn("乙「右へ。」",a["prompt"])
        self.assertNotIn("乙「右へ。」",b["prompt"])

    def test_new_trials_default_to_480p_and_keep_manual_override_local(self):
        self.assertEqual([r["settings"]["resolution"] for r in self.view()["rows"]], ["480p", "480p"])
        self.post("save", changes={"resolution":"1080p", "opening":self.first})
        rows=self.post("split", at=16)["rows"]
        self.assertEqual([r["settings"]["resolution"] for r in rows], ["1080p","480p","480p"])
        for row in rows:
            self.assertEqual(row["prompt"].count(SOUND_DIRECTION), 1)
        self.post("save", 1, changes={"opening":self.first})
        self.post("confirm",step="segments")
        self.assertEqual(self.post("export", 0)["resolution"], "1080p")
        self.assertEqual(self.post("export", 1)["resolution"], "480p")

    def test_single_prompt_and_settings_equal_the_export(self):
        self.post("save", changes=dict(opening=self.first, closing=self.first, resolution="480p",
                                        override="伸手。\n跟随手腕慢慢抬镜。\n甲「出発！」"))
        self.post("confirm",step="segments")
        row = self.view()["rows"][0]
        req = self.post("export")
        self.assertEqual(row["prompt"],req.pop("prompt"))
        self.assertEqual(req.keys(),row["settings"].keys())
        for k,v in row["settings"].items():
            if k.endswith("_image_url"):
                self.assertEqual(v,self.first)
                self.assertTrue(req[k].startswith("data:image/png;base64,"))
            else:
                self.assertEqual(v,req[k])

    def test_duration_changes_are_atomic_and_recheck_revisions(self):
        for seconds in range(3,602):
            ends=list(segments.boundaries([dict(seconds=seconds)]))
            self.assertEqual(ends[-1],seconds)
            self.assertTrue(all(3<=end-start<=45 for start,end in zip([0]+ends,ends)))
        token=self.view()["info"]["token"]
        split=self.post("split",at=8)
        self.assertEqual(len(split["rows"]),3)
        with self.assertRaises(ValueError):
            self.post("merge",token=token)
        self.assertEqual(len(self.post("merge")["rows"]),2)
        for action,params in [("merge",{}), ("split",dict(at=1)), ("save",dict(changes={"end":46})),
                              ("save",dict(changes={"end":2})), ("save",dict(changes={"selected":"x"}))]:
            before=(self.p/segments.PLAN).read_bytes()
            with self.assertRaises(ValueError):
                self.post(action,**params)
            self.assertEqual(before,(self.p/segments.PLAN).read_bytes())

    def test_offline_request_and_visual_references_are_distinct(self):
        with self.assertRaises(ValueError):
            self.post("export")
        (self.p/"03_segments/link.png").symlink_to(self.p/self.first)
        for rel in ("../film/"+self.first, self.art, "/etc/passwd", "03_segments/link.png", "canvas_media/missing.png"):
            with self.assertRaises(ValueError):
                self.post("save",changes={"opening":rel})
        self.post("save",changes=dict(refs=[self.art],opening=self.first,resolution="480p"))
        self.post("confirm",step="segments")
        req=self.post("export")
        self.assertEqual(set(req),{"model","duration","prompt","start_image_url","resolution","watermark"})
        self.assertEqual(req["model"],segments.MODEL)
        self.assertEqual(req["resolution"],"480p")
        self.assertTrue(req["start_image_url"].startswith("data:image/png;base64,"))
        self.post("save",changes=dict(closing=self.first, override="连续推近"))
        self.assertIn("end_image_url",self.post("export"))
        self.assertEqual(self.post("export")["prompt"],"连续推近\n"+SOUND_DIRECTION)
        self.assertEqual(pe.get_project_detail("film")["screen_tests"]["takes"],[])

    def test_stale_script_and_art_keep_previous_cut_until_rebased(self):
        self.post("save",changes={"title":"记住这个切点","end":30})
        self.post("confirm",step="segments")
        self.doc["scenes"][0]["body"]="起雾了。"
        self.publish("draft")
        with self.assertRaises(ValueError):
            self.post("confirm",step="segment_trials")
        self.publish()
        self.assertTrue(self.view()["info"]["stale"])
        self.assertEqual(self.view()["info"]["approved"],[])
        with self.assertRaises(ValueError):
            self.post("save",changes={"end":29})
        rows=self.post("rebase")["rows"]
        self.assertEqual((rows[0]["title"],rows[0]["end"]),("记住这个切点",30))
        self.assertIn("起雾了。",rows[0]["prompt"])
        brief=pe.art_direction.load(self.p)
        pe.update_step("film","project_charter",dict(art_direction=dict(brief,direction="雨")))
        self.assertTrue(self.view()["info"]["stale"])
        self.doc["scenes"][0]["seconds"]=32
        self.publish()
        rows=self.post("rebase")["rows"]
        self.assertEqual(sum(x["seconds"] for x in rows),71)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"Requires FFmpeg")
    def test_selection_trim_render_and_delivery_are_bound_to_edit(self):
        with self.assertRaises(ValueError):
            self.post("confirm",step="edit")
        self.post("confirm",step="segments")
        with self.assertRaises(ValueError):
            self.post("confirm",step="segment_trials")
        for i in (0,1):
            rel=f"04_segment_trials/test_{i}.mp4"
            command=["ffmpeg","-loglevel","error","-f","lavfi","-i","color=navy:s=320x180:r=24"]
            if i:
                command.extend(["-f","lavfi","-i","sine=frequency=330"])
            subprocess.run([*command,"-t","2","-c:v","libx264",str(self.p/rel)],check=True)
            imported=self.post("take",i,rel=rel)
            self.assertEqual(imported["rows"][i]["takes"][0]["audio"],bool(i))
            self.post("select",i,rel=rel)
        self.post("confirm",step="segment_trials")
        with self.assertRaises(ValueError):
            self.post("trim",start=0,end=4)
        self.post("trim",start=.25,end=1.25)
        latest=self.post("confirm",step="edit")
        self.assertEqual(screenplay.read(self.p/segments.CUT)["duration"],3)
        with self.assertRaisesRegex(ValueError,"第 1 段缺少音轨"):
            sequence_cut.render("film",latest["info"]["token"])
        # A silent AAC stream must not qualify even if its container duration matches.
        muted="04_segment_trials/silent.mp4"
        subprocess.run(["ffmpeg","-loglevel","error","-f","lavfi","-i","color=navy:s=320x180:r=24",
                        "-f","lavfi","-i","anullsrc=cl=stereo:r=48000","-t","3",
                        "-c:v","libx264","-c:a","aac",str(self.p/muted)],check=True)
        with self.assertRaisesRegex(ValueError,"全程静音"):
            self.post("confirm",step="final_delivery_qa",rel=muted)
        self.post("take",rel=muted)
        self.post("select",rel=muted)
        self.post("confirm",step="segment_trials")
        latest=self.post("confirm",step="edit")
        with self.assertRaisesRegex(ValueError,"第 1 段.*全程静音"):
            sequence_cut.render("film",latest["info"]["token"])
        self.assertFalse(list((self.p/"10_deliverables").glob("cut_*.mp4")))
        self.post("take",rel=rel)
        self.post("select",rel=rel)
        self.post("confirm",step="segment_trials")
        self.post("trim",start=.25,end=1.25)
        latest=self.post("confirm",step="edit")
        result=sequence_cut.render("film",latest["info"]["token"])
        self.assertAlmostEqual(result["duration"],3,delta=.08)
        self.assertEqual(audio_issue(self.p/result["rel"]), "")
        self.assertIn(result["rel"],self.view()["renders"])
        self.post("confirm",step="final_delivery_qa",rel=result["rel"])
        self.assertEqual(pe.list_projects()[0]["done_steps"],6)
        self.post("save",changes=dict(direction="船尾跟拍"))
        self.assertEqual(pe.list_projects()[0]["done_steps"],2)
        self.assertEqual(self.view()["info"]["selected"],1)
        self.assertTrue((self.p/result["rel"]).is_file())
        self.assertEqual(len(self.view()["rows"][0]["takes"]),3)
