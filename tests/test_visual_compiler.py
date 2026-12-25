"""Unit tests for One Piece Visual Prompt Compiler, R2V routing, and smart narrative segmentation."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from scripts.trial_audio import SFX_ONLY_DIRECTION, SILENT_DIRECTION, SOUND_DIRECTION, with_sound
from studio import project_engine as pe, screenplay, segments, visual_compiler


class VisualCompilerAndRoutingTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(pe, "ROOT", root))
        self.enterContext(patch.object(pe, "PROJECTS_DIR", root / "projects"))
        pe.create_project("op", "十日")
        self.p = root / "projects" / "op"
        self.kuzan_ref = "01_charter/kuzan_canon.png"
        self.akainu_ref = "01_charter/akainu_canon.png"
        self.open_macro = "06_panels/sea.png"
        self.open_face = "06_panels/kuzan_closeup.png"
        self.concept_mid = "06_panels/wing.png"
        for rel in [self.kuzan_ref, self.akainu_ref, self.open_macro, self.open_face, self.concept_mid]:
            (self.p / rel).parent.mkdir(parents=True, exist_ok=True)
            Image.new("RGB", (1280, 720), "navy").save(self.p / rel)

        pe.update_step("op", "project_charter", dict(
            status="approved",
            advance=True,
            art_direction=dict(
                revision=0,
                references=[
                    dict(rel_proj=self.kuzan_ref, focus="人物造型", note="青雉锁脸"),
                    dict(rel_proj=self.akainu_ref, focus="人物造型", note="赤犬锁脸"),
                ],
                direction="东映剧场版二维手绘赛璐璐",
                confirmed=True,
            ),
        ))
        self.doc = dict(title="庞克哈萨德", scenes=[
            dict(
                id="D01",
                title="海面破围",
                tempo="爆发",
                seconds=24,
                body=(
                    "【+0秒】岸边水尺向下狂退，停在零以下。停三格。\n"
                    "库赞「冰军刀！」\n"
                    "【+12秒】山壁里，一只蓝眼向右转。电话虫响起。"
                ),
            ),
            dict(
                id="D02",
                title="断墩交谈",
                tempo="留白",
                seconds=14,
                body="【+0秒】背靠石墩。\n萨卡斯基「冥狗！」",
            ),
        ])
        pe._atomic_write(self.p / "02_script/dialogue_ja.json", {})
        sp = screenplay.view(self.p)
        screenplay.save("op", dict(action="confirm", document=self.doc, revision=sp["revision"], production_key=sp["production_key"]))

    def test_hallucination_phrases_are_cleaned_and_glossary_injected(self):
        seq = segments.view(self.p)
        prompt = seq["rows"][0]["prompt"]
        self.assertNotIn("水尺", prompt)
        self.assertNotIn("停三格", prompt)
        self.assertNotIn("一只蓝眼", prompt)
        self.assertIn("黑色礁床与生锈铁锚", prompt)
        self.assertIn("生物蜗牛", prompt)
        self.assertIn("无护手", prompt)
        self.assertIn("岩浆巨爪", prompt)

    def test_lint_detects_blind_face_and_clears_on_r2v_with_refs(self):
        token = segments.view(self.p)["info"]["token"]
        # Split 38s into 24s + 14s first
        res = segments.update("op", dict(action="split", index=0, at=24, token=token))["sequence"]
        # Second segment (14s) with macro sea.png has blind_face warning in I2V mode
        res = segments.update("op", dict(
            action="save", index=1, token=res["info"]["token"],
            changes=dict(opening=self.open_macro),
        ))["sequence"]
        codes = [w["code"] for w in res["rows"][1]["lint"]["warnings"]]
        self.assertIn("blind_face", codes)

        # Switching to Seedance 2.5 R2V + attaching character refs clears blind_face and exports image_urls!
        res = segments.update("op", dict(
            action="save", index=1, token=res["info"]["token"],
            changes=dict(
                model="bytedance/seedance-2.5/reference-to-video",
                refs=[self.kuzan_ref, self.akainu_ref],
                resolution="1080p",
            ),
        ))["sequence"]
        row = res["rows"][1]
        self.assertTrue(row["lint"]["is_r2v"])
        self.assertEqual(row["lint"]["status"], "clean")
        self.assertEqual(row["settings"]["image_urls"], [self.open_macro, self.kuzan_ref, self.akainu_ref])

        # Confirm segments and export Base64 R2V payload
        res = segments.update("op", dict(action="confirm", step="segments", token=res["info"]["token"]))["sequence"]
        payload = segments.update("op", dict(action="export", index=1, token=res["info"]["token"]))["payload"]
        self.assertEqual(payload["model"], "bytedance/seedance-2.5/reference-to-video")
        self.assertEqual(len(payload["image_urls"]), 3)
        self.assertTrue(all(u.startswith("data:image/png;base64,") for u in payload["image_urls"]))

    def test_smart_resegment_and_audio_modes_switch_cleanly(self):
        plan = segments.read_plan(self.p, segments.source(self.p))
        plan["rows"][0]["concept_frames"] = [dict(at=12, file=self.concept_mid, title="展翼")]
        segments.write(self.p / segments.PLAN, plan)

        v0 = segments.view(self.p)
        res = segments.update("op", dict(action="smart_resegment", token=v0["info"]["token"]))["sequence"]
        # 24s explosion scene split at 12s concept anchor -> [12, 24, 38]
        self.assertEqual([r["end"] for r in res["rows"]], [12, 24, 38])
        self.assertEqual(res["rows"][1]["opening"], self.concept_mid)

        # Switch audio mode from full -> sfx_only -> silent without duplicate directions
        for mode, marker in [("sfx_only", SFX_ONLY_DIRECTION), ("silent", SILENT_DIRECTION), ("full", SOUND_DIRECTION)]:
            res = segments.update("op", dict(
                action="style", style=res["style"], audio_mode=mode, token=res["info"]["token"],
            ))["sequence"]
            self.assertEqual(res["audio_mode"], mode)
            for r in res["rows"]:
                self.assertIn(marker, r["prompt"])
                for other in (SFX_ONLY_DIRECTION, SILENT_DIRECTION, SOUND_DIRECTION):
                    if other != marker:
                        self.assertNotIn(other, r["prompt"])

    def test_all_nine_infron_flagship_models_export_valid_schemas(self):
        v0 = segments.view(self.p)
        # Split into an 8s first segment so every model (including Veo 3.1 max 8s) is eligible
        res = segments.update("op", dict(action="split", index=0, at=8, token=v0["info"]["token"]))["sequence"]
        flagships = [
            "kling/kling-4.5-preview/image-to-video",
            "bytedance/seedance-2.5/reference-to-video",
            "google/veo3.1/reference-to-video",
            "happyhorse/happyhorse1.1/reference-to-video",
            "wan/wan3.0-prime/reference-to-video",
            "wan/happywan-prime/reference-to-video",
            "minimax/minimax-h3/reference-to-video",
            "vega/vega-1.5-pro/reference-to-video",
            "x-ai/grok-imagine-video-1.5/image-to-video",
        ]
        for mid in flagships:
            res = segments.update("op", dict(
                action="save",
                index=0,
                token=res["info"]["token"],
                changes=dict(
                    model=mid,
                    opening=self.open_face,
                    closing=self.concept_mid,
                    refs=[self.kuzan_ref, self.akainu_ref],
                ),
            ))["sequence"]
            res = segments.update("op", dict(action="confirm", step="segments", token=res["info"]["token"]))["sequence"]
            payload = segments.update("op", dict(action="export", index=0, token=res["info"]["token"]))["payload"]
            self.assertEqual(payload["model"], mid)
            if mid == "google/veo3.1/reference-to-video":
                self.assertEqual(payload["duration"], "8s")
                self.assertLessEqual(len(payload["image_urls"]), 3)
            elif mid == "x-ai/grok-imagine-video-1.5/image-to-video":
                self.assertEqual(len(payload["image_urls"]), 1)
                self.assertIn(payload["resolution"], ("480p", "720p"))
            elif mid == "minimax/minimax-h3/reference-to-video":
                self.assertIn(payload["resolution"], ("768P", "2K"))


if __name__ == "__main__":
    unittest.main()
