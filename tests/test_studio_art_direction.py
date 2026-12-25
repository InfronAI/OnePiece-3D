"""Art direction, local upload, lock and revision tests using isolated projects."""
import io
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from studio import art_direction, project_engine as pe, server


class ArtDirectionTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(pe, "ROOT", self.root))
        self.enterContext(patch.object(pe, "PROJECTS_DIR", self.root / "projects"))
        self.enterContext(patch.object(server, "ROOT", self.root))
        self.project = pe.create_project("first", "第一部", premise="保留故事梗概")
        self.directory = self.root / "projects" / "first"
        self.png = (server.WEB_DIR / "assets/favicon.png").read_bytes()
        self.existing = "03_bible/scene.png"
        (self.directory / self.existing).write_bytes(self.png)
        self.brief = {"references": [{"rel_proj": self.existing, "focus": "场景空间", "note": "海边逆光"}],
                      "direction": "冷灰与暖橙", "confirmed": False, "revision": 0}

    def update(self, **kwargs):
        return pe.update_step("first", "project_charter", kwargs)

    def test_extended_brief_round_trip_and_limit(self):
        limit = self.project["art_direction_limit"]
        self.assertGreater(limit, 2000)
        text = ("交锋\n" * limit)[:limit-1] + "完"
        saved = self.update(art_direction=dict(self.brief, direction=text, confirmed=True))
        brief = saved["art_direction"]
        self.assertEqual(brief["direction"], text)
        with self.assertRaises(ValueError):
            self.update(art_direction=dict(brief, direction=text + "。"))
        self.assertEqual(art_direction.load(self.directory), brief)

    def test_legacy_draft_confirmation_and_revision(self):
        self.assertIsNone(self.project["art_direction"])
        self.assertEqual(self.project["stages"][0]["name"], "美术参考")
        self.assertEqual(len(self.project["stages"]), 6)
        st = self.update(art_direction=self.brief, charter={"budget_cap_usd": 0})
        self.assertFalse(st["stages"][0]["state"]["last_audit"]["passed"])
        self.assertEqual(st["charter"]["premise"], "保留故事梗概")
        self.assertEqual(st["charter"]["budget_cap_usd"], 0)
        self.assertFalse(st["art_direction"]["confirmed"])
        with self.assertRaises(ValueError):
            self.update(status="approved", advance=True)
        with self.assertRaises(ValueError):
            self.update(art_direction=self.brief, charter={"title":"不应写入"})
        self.assertEqual(pe.get_project_detail("first")["charter"]["title"],"第一部")
        self.assertEqual(pe.get_project_detail("first")["current_step"],"project_charter")
        art = dict(st["art_direction"], confirmed=True)
        p = self.update(art_direction=art, status="approved", advance=True, locked=True)
        self.assertEqual(p["current_step"], "script_beats")
        self.assertTrue(p["art_direction"]["confirmed_at"])
        self.assertTrue(p["stages"][0]["state"]["last_audit"]["passed"])
        self.assertEqual(json.loads((self.directory / art_direction.BRIEF_PATH).read_text()), p["art_direction"])
        with self.assertRaises(PermissionError):
            self.update(art_direction=p["art_direction"])
        with self.assertRaises(PermissionError):
            self.update(charter={"title":"被锁定"})
        with self.assertRaises(PermissionError):
            pe.upload_reference("first", self.png, "ref.png")
        with self.assertRaises(ValueError):
            pe.discard_project_item("first", self.existing)
        self.assertEqual(self.update(locked=False)["current_step"], "script_beats")
        p = self.update(art_direction=dict(p["art_direction"], confirmed=False, references=[]), status="in_progress")
        self.assertEqual(p["current_step"], "script_beats")
        self.assertTrue((self.directory / self.existing).is_file())
        self.assertTrue(pe.discard_project_item("first", self.existing)["trash"])

    def test_invalid_images_and_project_boundaries(self):
        pe.create_project("second","第二部")
        p = pe.upload_reference("second", self.png, "../../outside.php")
        self.assertTrue(p["rel_proj"].startswith("01_charter/references/outside_"))
        self.assertTrue(p["name"].endswith(".png"))
        self.assertFalse((self.directory / p["rel_proj"]).exists())
        (self.directory / "03_bible/link.png").symlink_to(self.root / p["rel_root"])
        (self.directory / "03_bible/not-a-picture.png").write_bytes(b"unexpected")
        for rel in [p["rel_proj"],"../second/"+p["rel_proj"],"03_bible/../03_bible/scene.png",
                    "03_bible/link.png","03_bible/not-a-picture.png","01_charter/charter.json",
                    "03_bible/missing.jpg",str(self.directory / self.existing)]:
            with self.subTest(rel=rel), self.assertRaises(ValueError):
                self.update(art_direction={"references":[{"rel_proj":rel}]})
        with self.assertRaises(ValueError):
            self.update(art_direction={"references":[],"confirmed":True})
        with self.assertRaises(ValueError):
            self.update(art_direction={"references":self.brief["references"] * 2})
        with self.assertRaises(ValueError):
            pe.update_step("first", "script_beats", {"art_direction":self.brief})
        self.assertFalse((self.directory / art_direction.BRIEF_PATH).exists())
        self.assertIsNone(pe.get_project_detail("second")["art_direction"])

    def test_http_import_readback_and_primary_order(self):
        httpd=self.enterContext(ThreadingHTTPServer(("127.0.0.1",0),server.StudioHandler))
        thread=threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(httpd.shutdown)
        url=f"http://127.0.0.1:{httpd.server_port}"
        api=url+"/api/v5/projects/first"
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def request(path, data, content_type="application/octet-stream"):
            req=urllib.request.Request(path,data=data,headers={"Content-Type":content_type})
            with opener.open(req,timeout=4) as resp:
                return json.load(resp)

        with self.assertRaises(urllib.error.HTTPError) as exc:
            request(api+"/references?name=bad.png", b"not image data")
        self.assertEqual(exc.exception.code, 400)
        with patch.object(server, "MAX_BYTES", 20), self.assertRaises(urllib.error.HTTPError) as exc:
            request(api+"/references", self.png)
        self.assertEqual(exc.exception.code,413)
        image=request(api+"/references?name=first.jpg", self.png)["media"]
        duplicate=request(api+"/references?name=second.jpg", self.png)["media"]
        self.assertEqual(image["rel_proj"], duplicate["rel_proj"])
        with opener.open(url+"/media/"+image["rel_root"],timeout=3) as resp:
            self.assertEqual(resp.headers["Content-Type"],"image/png")
            self.assertEqual(resp.read(),self.png)
        with Image.open(io.BytesIO(self.png)) as im:
            self.assertEqual(im.format,"PNG")
        self.brief["references"].insert(0, {"rel_proj":image["rel_proj"], "focus":"整体氛围","note":"主图"})
        self.brief["confirmed"]=True
        data=json.dumps({"art_direction":self.brief,"status":"approved","advance":True}).encode()
        saved=request(api+"/steps/project_charter",data,"application/json")["project"]
        self.assertEqual(saved["art_direction"]["references"],self.brief["references"])
        self.assertEqual(saved["current_step"],"script_beats")
        with opener.open(api,timeout=4) as resp:
            self.assertEqual(json.load(resp)["project"]["art_direction"],saved["art_direction"])


if __name__=="__main__":
    unittest.main()
