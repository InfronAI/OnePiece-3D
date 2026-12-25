"""Regression tests for OnePiece Studio industrial pipeline, QA gates, reversible trash & REST server."""
from __future__ import annotations

import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from studio import dual_track, pipeline_spec, project_engine, qa_engine, server, state_store


class StudioPipelineTests(unittest.TestCase):
    def test_stage_dag_integrity(self):
        ids = [s["id"] for s in pipeline_spec.STAGES]
        self.assertEqual(len(ids), 7)
        self.assertEqual(len(set(ids)), 7)
        for s in pipeline_spec.STAGES:
            for dep in s["depends_on"]:
                self.assertIn(dep, ids)
        self.assertEqual(len(pipeline_spec.MANGA_PANEL_SPECS), 17)
        self.assertEqual(len(pipeline_spec.BIBLE_REFS), 6)
        self.assertEqual(len(dual_track.TRACK_A_FROM_SCRATCH), 6)
        self.assertEqual(len(dual_track.TRACK_B_REFERENCE_EXPAND), 10)
        for step in dual_track.TRACK_B_REFERENCE_EXPAND:
            self.assertIn(step["live_stage"], ids)

    def test_track_a_project_scaffolder(self):
        import tempfile
        presets = dual_track.load_style_presets()
        preset_ids = {p["id"] for p in presets}
        self.assertIn("dark_3d_cg_24fps", preset_ids)
        self.assertIn("jump_manga_60fps", preset_ids)
        self.assertIn("toei_cel_2d_sakuga", preset_ids)

        with tempfile.TemporaryDirectory() as td:
            with mock.patch.object(dual_track, "PROJECTS_DIR", Path(td)):
                proj = dual_track.scaffold_scratch_project(
                    "god_valley_demo", "神之谷前传", style_route="dark_3d_cg_24fps", target_duration_s=240, budget_cap_usd=25.0
                )
                self.assertEqual(proj["slug"], "god_valley_demo")
                self.assertEqual(proj["preset_id"], "dark_3d_cg_24fps")
                self.assertEqual(proj["fps"], 24)
                self.assertTrue(proj["human_scale_normalization"])
                self.assertEqual(proj["stages_count"], 6)

                root_p = Path(td) / "god_valley_demo"
                std = json.loads((root_p / "standards.json").read_text(encoding="utf-8"))
                self.assertEqual(std["video"]["fps"], 24)
                self.assertFalse(std["video"]["optical_flow_60fps_interpolation"])
                self.assertTrue(std["route_rules"]["human_scale_normalization"])
                self.assertTrue((root_p / "03_bible" / "prompt_templates.json").is_file())
                self.assertIn("native_jp_dialogue", (root_p / "05_animatic" / "shot_list.csv").read_text(encoding="utf-8"))
                self.assertEqual(len(dual_track.list_scratch_projects()), 1)

                # Verify interactive Track A step progression & inline artifact save
                ws = dual_track.update_project_step(
                    "god_valley_demo", "project_charter",
                    {"status": "approved", "checked": [True, True, True], "note": "step 1 locked", "advance": True, "charter": {"target_duration_s": 300}},
                )
                self.assertEqual(ws["current_step"], "script_beats")
                self.assertEqual(ws["steps"]["project_charter"]["status"], "approved")
                self.assertEqual(ws["charter"]["target_duration_s"], 300)
                self.assertEqual(ws["preset"]["id"], "dark_3d_cg_24fps")

    def test_qa_gates_on_real_deliverables(self):
        # Verify automated QA engine passes on real locked assets & final master
        res_overlay = qa_engine.audit_stage("overlay_script")
        self.assertTrue(res_overlay["passed"], res_overlay)
        res_audio = qa_engine.audit_stage("audio_master")
        self.assertTrue(res_audio["passed"], res_audio)
        res_final = qa_engine.audit_stage("final_master")
        self.assertTrue(res_final["passed"], res_final)

    def test_state_lock_and_reversible_trash(self):
        # Run isolated state/trash test in temporary directory without touching live studio/state
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            dummy_rel = f"studio/state/_unit_test_dummy_{id(self)}.tmp"
            dummy_abs = pipeline_spec.ROOT / dummy_rel
            dummy_abs.parent.mkdir(parents=True, exist_ok=True)
            dummy_abs.write_bytes(b"anime-panel-bytes")
            try:
                with mock.patch.object(state_store, "STATE_DIR", td_path / "state"), \
                     mock.patch.object(state_store, "TRASH_DIR", td_path / "trash"), \
                     mock.patch.object(state_store, "STATE_FILE", td_path / "state" / "pipeline_state.json"), \
                     mock.patch.object(state_store, "LEDGER_FILE", td_path / "state" / "audit_log.jsonl"):
                    st = state_store.load_state()
                    # Core restore must default locked
                    self.assertTrue(st["stages"]["core_restore"]["locked"])
                    # Inject a dummy item to verify discard -> restore round-trip
                    st["items"]["panel:_test_dummy"] = {
                        "stage_id": "manga_panels",
                        "item_id": "_test_dummy",
                        "file": dummy_rel,
                        "status": "approved",
                        "revision": 1,
                        "note": "",
                        "updated_at": state_store._now_iso(),
                    }
                    state_store._atomic_write(state_store.STATE_FILE, st)

                    # Discard moves file to trash
                    out = state_store.discard_item_file("panel:_test_dummy", reason="unit test")
                    self.assertFalse(dummy_abs.is_file())
                    tid = out["trash"]["trash_id"]
                    tp = Path(out["trash"]["trash_rel"])
                    self.assertTrue((tp if tp.is_absolute() else (pipeline_spec.ROOT / tp)).is_file())

                    # Restore brings exact file back
                    state_store.restore_trash(tid)
                    self.assertTrue(dummy_abs.is_file())
                    self.assertEqual(dummy_abs.read_bytes(), b"anime-panel-bytes")
            finally:
                if dummy_abs.is_file():
                    dummy_abs.unlink()

    def test_http_api_and_byte_range_streaming(self):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.StudioHandler)
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(f"http://127.0.0.1:{port}/api/overview", timeout=5) as r:
                self.assertEqual(r.status, 200)
                data = json.loads(r.read().decode("utf-8"))
                self.assertEqual(len(data["stages"]), 7)
                self.assertEqual(len(data["manga_panels"]), 17)
                self.assertIn("standards", data)
                self.assertGreaterEqual(len(data["pipeline_tree"]), 7)

            # Verify brand logo & favicon endpoints
            for asset_path in ("/assets/logo.png", "/assets/favicon.png", "/favicon.ico"):
                with opener.open(f"http://127.0.0.1:{port}{asset_path}", timeout=5) as r:
                    self.assertEqual(r.status, 200)
                    self.assertGreater(len(r.read()), 500)

            # Verify HTTP 206 byte-range video streaming works
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/media/out/Strait_OP_Extended_JP.mp4",
                headers={"Range": "bytes=0-1023"},
            )
            with opener.open(req, timeout=5) as r:
                self.assertEqual(r.status, 206)
                chunk = r.read()
                self.assertEqual(len(chunk), 1024)
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_v5_project_first_engine_and_http_api(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            with mock.patch.object(project_engine, "PROJECTS_DIR", td_path / "projects"), \
                 mock.patch.object(project_engine, "ROOT", td_path):
                det = project_engine.create_project(
                    slug="demo_ph",
                    title="庞克哈萨德单元测试",
                    preset_id="dark_3d_cg_24fps",
                    target_duration_s=180,
                    budget_cap_usd=25.0,
                    premise="0->1 暗黑3D测试",
                )
                self.assertEqual(det["slug"], "demo_ph")
                self.assertEqual(det["charter"]["fps"], 24)
                self.assertEqual(len(det["stages"]), 6)
                self.assertEqual(len(project_engine.list_projects()), 1)

                # Create a minimal valid 1x1 PNG bible image and test review -> discard -> restore
                import base64
                tiny_png = base64.b64decode(
                    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
                )
                img_path = td_path / "projects" / "demo_ph" / "03_bible" / "test_char.png"
                img_path.write_bytes(tiny_png)
                det2 = project_engine.review_project_item("demo_ph", "03_bible/test_char.png", "approved", "looks great")
                stage3 = next(s for s in det2["archive_stages"] if s["id"] == "character_bible")
                self.assertEqual(len(stage3["media"]), 1)
                self.assertEqual(stage3["media"][0]["state"]["status"], "approved")

                det3 = project_engine.discard_project_item("demo_ph", "03_bible/test_char.png", "redo pose")
                self.assertFalse(img_path.is_file())
                self.assertEqual(len(det3["trash"]), 1)
                tid = det3["trash"][0]["trash_id"]

                det4 = project_engine.restore_project_trash("demo_ph", tid)
                self.assertTrue(img_path.is_file())
                self.assertEqual(len(det4["trash"]), 0)

                # Verify step update + advance + lock
                det5 = project_engine.update_step(
                    "demo_ph", "project_charter", {"status": "approved", "locked": True, "advance": True}
                )
                self.assertEqual(det5["current_step"], "script_beats")
                st1 = next(s for s in det5["stages"] if s["id"] == "project_charter")
                self.assertTrue(st1["state"]["locked"])

                # Verify v5 HTTP endpoints against isolated projects dir
                httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.StudioHandler)
                port = httpd.server_address[1]
                t = threading.Thread(target=httpd.serve_forever, daemon=True)
                t.start()
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                try:
                    with opener.open(f"http://127.0.0.1:{port}/api/v5/projects", timeout=5) as r:
                        self.assertEqual(r.status, 200)
                        body = json.loads(r.read().decode("utf-8"))
                        self.assertEqual(len(body["projects"]), 1)
                        self.assertEqual(body["projects"][0]["slug"], "demo_ph")

                    with opener.open(f"http://127.0.0.1:{port}/api/v5/projects/demo_ph", timeout=5) as r:
                        self.assertEqual(r.status, 200)
                        body = json.loads(r.read().decode("utf-8"))
                        self.assertEqual(body["project"]["slug"], "demo_ph")
                        self.assertEqual(body["project"]["current_step"], "script_beats")
                finally:
                    httpd.shutdown()
                    httpd.server_close()

                # Verify safe archive delete
                arc = project_engine.delete_project("demo_ph")
                self.assertIn(".deleted", arc["archived_to"])
                self.assertEqual(len(project_engine.list_projects()), 0)

    def test_v7_action_fx_engine_primitives(self):
        import numpy as np
        from studio import action_fx_engine as afx

        # Synthetic 12-frame 160x90 test sequence with moving bright bar
        frames = np.zeros((12, 90, 160, 3), dtype=np.uint8)
        for i in range(12):
            frames[i, 20:70, i * 10 : i * 10 + 30] = [40, 180, 250]

        ramped = afx.apply_speed_ramp(frames, 16, curve="burst")
        self.assertEqual(ramped.shape, (16, 90, 160, 3))

        hit = afx.apply_hit_stop_and_impact(ramped, impact_idx=7, hold_frames=3, flash_frames=1, flash_mode="bw_invert")
        # 16 frames + 1 flash + 3 hit-stop - 1 replaced base = 19 frames
        self.assertEqual(len(hit), 19)
        # Flash frame should be drastically brighter than normal frame
        self.assertGreater(float(hit[7].mean()), float(ramped[7].mean()) + 60.0)

        bridge = afx.make_whip_pan_bridge(frames[0], frames[-1], n_frames=2, direction="right")
        self.assertEqual(bridge.shape, (2, 90, 160, 3))

        # Verify hardcore combat audio synthesis produces stereo 48kHz signal with strong sub-bass
        audio = afx.synth_hardcore_battle_audio(total_s=2.0, impact_times=[0.8, 1.5], whip_times=[0.4], voice_cues=[], bpm=152.0)
        self.assertEqual(audio.shape, (96000, 2))
        self.assertGreater(float(np.max(np.abs(audio))), 0.25)

        # Verify Dark Gothic Cinema LUT darkens bright ambient sky while preserving bright impact flash & elemental glow
        bright_day = np.full((3, 90, 160, 3), 180, dtype=np.uint8)
        bright_day[1] = 240  # intentional impact flash frame (>0.72 luma)
        graded = afx.apply_dark_cinema_lut(bright_day, target_midtone=0.24)
        self.assertLess(float(graded[0].mean()), float(bright_day[0].mean()) - 35.0)
        self.assertGreater(float(graded[1].mean()), 220.0)  # impact flash preserved!


if __name__ == "__main__":
    unittest.main()
