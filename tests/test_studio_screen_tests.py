"""Timeline, frame selection and isolated preview files. Cloud calls are always mocked."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import MagicMock, patch
import urllib.error
import urllib.request
import uuid

from studio import project_engine as pe, screen_tests as takes, server


class ScreenTestCase(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        for module, attr, value in [(server, "ROOT", root), (pe, "ROOT", root), (pe, "PROJECTS_DIR", root/"projects")]:
            self.enterContext(patch.object(module, attr, value))
        self.enterContext(patch.dict(os.environ, FAL_KEY=""))
        pe.create_project("film", "试剪")
        self.project = root / "projects" / "film"
        self.first, self.last = "03_bible/start.png", "06_panels/finish.png"
        for color, path in [("red", self.first), ("blue", self.last)]:
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"color={color}:s=640x360",
                            "-frames:v", "1", str(self.project/path)], check=True)
        self.args = dict(shot_id="N01", title="云层", summary="光线渐暗", dialogue_zh="开始", dialogue_ja="始めよう",
                         instruction="停在窗边", direction="冷灰", first=self.first, last="", clip="",
                         pacing="normal", seconds=3, mode="local", token=uuid.uuid4().hex)

    def test_style_stills_do_not_become_trial_frames(self):
        pe.update_step("film","project_charter",{"art_direction":{
            "references":[{"rel_proj":self.last}],"confirmed":True}})
        for field in ("first","last"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"美术参考"):
                takes.create(self.project,dict(self.args,**{field:self.last}),24)
        self.assertEqual(takes.view(self.project)["takes"],[])

    def test_timeline_revision_and_progress(self):
        node = {"id":"N01", "short_title":"开场", "beat_summary":"空镜", "sample_rel":self.first}
        payload = {"script_timeline":{"nodes":[node]}, "preserve_cursor":True}
        saved = pe.update_step("film", "script_beats", payload)
        self.assertEqual(saved["current_step"], "project_charter")
        self.assertEqual(saved["script_timeline"]["nodes"], [node])
        for bad in [[node, node], [dict(node, id="")], [dict(node, sample_rel="../other/input.png")]]:
            with self.assertRaises(ValueError):
                pe.update_step("film", "script_beats", {"script_timeline":{"nodes":bad}})
        pe.update_step("film", "script_beats", {"locked":True})
        with self.assertRaises(PermissionError):
            pe.update_step("film", "script_beats", payload)
        self.assertEqual(pe.get_project_detail("film")["script_timeline"]["nodes"], [node])

    def test_local_cut_frame_count_ends_and_selection(self):
        state = (self.project/"project_state.json").read_bytes()
        v1 = takes.create(self.project, self.args, 24)["takes"][0]
        self.assertEqual(v1["status"], "ready", v1)
        self.assertFalse(v1["audio"])
        self.assertEqual(v1["frames"], 72)
        self.assertEqual(len(v1["output_frames"]), 2)
        self.assertTrue(all((self.project/path).is_file() for path in v1["output_frames"]))
        self.assertEqual(len(takes.create(self.project, self.args, 24)["takes"]), 1)
        cut = self.project/v1["rel_proj"]
        self.assertEqual(pe._ffprobe_json(cut)["streams"][0]["nb_frames"], "72")
        takes.update(self.project, v1["id"], "select")
        video = "07_motion/insert.mp4"
        (self.project/video).write_bytes(cut.read_bytes())
        v2_args = dict(self.args, last=self.last, clip=video, pacing="quick", token=uuid.uuid4().hex)
        v2 = takes.create(self.project, v2_args, 60)["takes"][0]
        self.assertEqual(v2["version"], 2)
        self.assertEqual(v2["status"], "ready", v2)
        final = self.project / v2["rel_proj"]
        streams = pe._ffprobe_json(final)["streams"]
        self.assertEqual(len(streams), 1)
        self.assertEqual((streams[0]["nb_frames"], streams[0]["duration"]), ("180", "3.000000"))
        rgb = subprocess.check_output(["ffmpeg","-v","error","-i",str(final),"-vf","scale=1:1",
                                       "-pix_fmt","rgb24","-f","rawvideo","-"])
        self.assertGreater(rgb[0], 230)
        self.assertGreater(rgb[-1], 230)
        rows = takes.update(self.project, v2["id"], "select")["takes"]
        self.assertEqual([x["selected"] for x in rows], [True, False])
        self.assertEqual(pe.get_project_detail("film")["screen_tests"]["takes"], rows)
        self.assertFalse(any(x["selected"] for x in takes.update(self.project, v2["id"], "select")["takes"]))
        self.assertEqual(state, (self.project/"project_state.json").read_bytes())
        self.assertFalse(list((self.project/"10_deliverables").glob("*.mp4")))

    def test_reel_trash_restores_records_and_files_without_replacing_newer_takes(self):
        root = takes._root(self.project)
        batch = "trial_01"
        folder = root/batch
        folder.mkdir(parents=True)
        (folder/"preview.mp4").write_bytes(b"review")
        record = dict(id=self.args["token"], status="ready", selected=False, batch=batch,
                      rel_proj="screen_tests/"+self.args["token"]+".mp4", shot_id="D01")
        clip = self.project/record["rel_proj"]
        clip.write_bytes(b"take")
        takes._save(self.project, [record])
        tid = pe.discard_trial_batch("film", batch, "样片", "撤下")
        self.assertFalse(clip.exists() or folder.exists())
        self.assertEqual(takes.view(self.project)["takes"], [])
        extra = dict(id=uuid.uuid4().hex, shot_id="D02", status="queued")
        takes._save(self.project, [extra])
        clip.write_bytes(b"unrelated")
        with self.assertRaises(ValueError):
            pe.restore_project_trash("film",tid)
        self.assertEqual(clip.read_bytes(), b"unrelated")
        clip.unlink()
        pe.restore_project_trash("film",tid)
        self.assertEqual(clip.read_bytes(), b"take")
        self.assertEqual((folder/"preview.mp4").read_bytes(), b"review")
        self.assertEqual(takes._read(self.project), [extra,record])

    def test_prompt_plans_do_not_count_as_generated_versions(self):
        root = takes._root(self.project)
        root.mkdir(exist_ok=True)
        book = {"revision":3, "scenes":{"D01":{"parts":[]}}}
        (root/"prompts.json").write_text(json.dumps(book))
        data = pe.get_project_detail("film")["screen_tests"]
        self.assertEqual(data["book"], book)
        self.assertEqual(data["takes"], [])
        (root/"prompts.json").write_text("{")
        self.assertEqual(takes.view(self.project)["book"], {})

    def test_validate_files_and_confirmation_before_render(self):
        (self.project/"06_panels/link.png").symlink_to(self.project/self.first)
        for args in [dict(first="/outside.png"), dict(last="06_panels/link.png"),
                     dict(clip="03_bible/../07_motion/missing.mp4"), dict(seconds=40), dict(summary=""),
                     dict(first=""), dict(token="invalid"), dict(first=self.last, clip=self.first)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                takes.create(self.project, dict(self.args, **args), 24)
        with self.assertRaises(PermissionError):
            takes.create(self.project, dict(self.args, mode="kling", confirmed_upload=True), 24)
        with patch.dict(os.environ, FAL_KEY="test"), self.assertRaises(PermissionError):
            takes.create(self.project, dict(self.args, mode="kling"), 24)
        self.assertEqual(takes.view(self.project)["takes"], [])

    def test_cloud_submission_and_poll_are_explicit_and_idempotent(self):
        self.enterContext(patch.dict(os.environ, FAL_KEY="unit-test"))
        cloud = MagicMock()
        self.enterContext(patch.dict("sys.modules", requests=cloud))
        cloud.post.return_value.status_code = 200
        cloud.post.return_value.json.return_value = {"request_id":"fake-123"}
        args = dict(self.args, mode="kling", confirmed_upload=True, last=self.last)
        for _ in range(2):
            row = takes.create(self.project, args, 24)["takes"][0]
            self.assertEqual(row["status"], "queued")
        cloud.post.assert_called_once()
        sent = cloud.post.call_args.kwargs["json"]
        self.assertTrue(sent["start_image_url"].startswith("data:image/png;base64,"))
        self.assertTrue(sent["end_image_url"].startswith("data:image/png;base64,"))
        self.assertTrue(sent["generate_audio"])
        self.assertTrue(row["params"]["generate_audio"])
        self.assertIn("原声音轨", sent["prompt"])
        self.assertIn(self.args["instruction"], sent["prompt"])
        self.assertNotIn("unit-test", json.dumps(row))
        cloud.get.return_value.json.return_value = {"status":"IN_PROGRESS"}
        takes.update(self.project, row["id"], "refresh")
        self.assertTrue(cloud.get.call_args.args[0].endswith("/fake-123/status"))
        cloud.get.return_value.json.return_value = {"status":"FAILED"}
        failed = takes.update(self.project, row["id"], "refresh")["takes"][0]
        self.assertEqual(failed["status"], "failed")
        with self.assertRaises(ValueError):
            takes.update(self.project, row["id"], "select")
        cloud.post.assert_called_once()

    def test_http_origin_and_version_selection(self):
        httpd = self.enterContext(server.ThreadingHTTPServer(("127.0.0.1",0),server.StudioHandler))
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.shutdown)
        origin = f"http://127.0.0.1:{httpd.server_port}"
        endpoint = origin+"/api/v5/projects/film/takes"
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def send(url, payload, site=origin):
            req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={
                "Content-Type":"application/json", "Origin":site})
            with opener.open(req, timeout=10) as resp:
                return json.load(resp)["screen_tests"]["takes"][0]

        with self.assertRaises(urllib.error.HTTPError) as exc:
            send(endpoint, self.args, "https://unrelated.invalid")
        self.assertEqual(exc.exception.code, 403)
        row = send(endpoint, dict(self.args, last=self.last))
        self.assertTrue(send(endpoint+"/"+row["id"]+"/select", {})["selected"])
        with opener.open(origin+"/media/projects/film/"+row["rel_proj"],timeout=3) as resp:
            self.assertEqual(resp.headers["Content-Type"], "video/mp4")
            self.assertGreater(len(resp.read()), 1000)


if __name__ == "__main__":
    unittest.main()
