"""Project and canvas recovery, with all writes confined to a temporary workspace."""
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

from studio import art_direction, board, project_engine as pe, server


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(pe, "ROOT", root))
        self.enterContext(patch.object(pe, "PROJECTS_DIR", root / "projects"))
        self.enterContext(patch.object(server, "ROOT", root))
        pe.create_project("film", "旧片名")
        self.folder = pe.PROJECTS_DIR / "film"
        self.image = (server.WEB_DIR / "assets" / "logo.png").read_bytes()
        self.rel = board.upload(self.folder, self.image, "still.png")["rel_proj"]
        self.still = dict(id="still", kind="image", rel=self.rel, title="外港", x=32, y=-72,
                          group="scene", groupName="第一日", tags=["project_charter"])
        self.note = dict(id="note", kind="text", text="风声", x=83, y=-15)
        self.link = dict(a="note", b="still")

    def save(self, revision, nodes, edges, **extra):
        data = dict(revision=revision, nodes=nodes, edges=edges, **extra)
        self.assertEqual(board.save(self.folder, data, pe.STAGE_DIRS), revision + 1)
        return board.view(self.folder)["graph"]

    def test_partial_restore_keeps_links_until_both_endpoints_are_back(self):
        original = self.save(0, [self.still, self.note], [self.link])
        deleted = self.save(1, [], [])
        self.assertEqual(pe.list_projects()[0]["trash_count"], 2)
        removed = deleted["recycle"]["nodes"]
        self.assertTrue(all(n["removedAt"] for n in removed))
        self.assertEqual(removed[0]["groupName"], "第一日")
        self.assertEqual((self.folder/self.rel).read_bytes(), self.image)
        one = self.save(2, [removed[0]], [])
        self.assertEqual(one["recycle"], {"nodes": [removed[1]], "edges": [self.link]})
        restored = self.save(3, removed, one["recycle"]["edges"])
        self.assertEqual(restored, dict(original, revision=4))
        self.assertEqual(pe.list_projects()[0]["trash_count"], 0)
        with self.assertRaises(ValueError):
            self.save(2, [], [])
        self.assertEqual(board.view(self.folder)["graph"], restored)

    def test_delete_before_first_autosave_and_undo_redo(self):
        pending = {"nodes": [self.note], "edges": [self.link]}
        with self.assertRaises(ValueError):
            self.save(0, [self.still], [], recycle={"nodes":[self.still]})
        with self.assertRaises(ValueError):
            self.save(0, [self.still], [], recycle={"nodes":[dict(self.still, id="x", rel="../image.png")]})
        deleted = self.save(0, [self.still], [], recycle=pending)
        self.assertEqual(deleted["recycle"]["nodes"][0]["text"], "风声")
        self.assertNotIn("recycle", self.save(1, [self.still,self.note], [self.link]))
        redo = self.save(2, [self.still], [], recycle=pending)
        self.assertEqual(len(redo["recycle"]["nodes"]), 1)
        self.assertEqual(redo["recycle"]["edges"], [self.link])

    def test_history_is_distinct_from_deletions(self):
        history = self.folder/"art_explorations"/"canvas_recovery.json"
        history.parent.mkdir()
        history.write_text(json.dumps(dict(nodes=[self.note], edges=[])))
        self.save(0, [self.still], [])
        view = board.view(self.folder)
        self.assertEqual(view["history"]["nodes"], [self.note])
        self.assertNotIn("recycle",view["graph"])
        self.assertEqual(pe.list_projects()[0]["trash_count"], 0)

    def test_file_discard_and_recovery_do_not_overwrite_live_assets(self):
        self.save(0, [self.still], [])
        with self.assertRaises(ValueError):
            pe.discard_project_item("film", self.rel)
        self.save(1, [], [])
        item = pe.discard_project_item("film", self.rel)["trash"][0]
        path = self.folder / self.rel
        self.assertFalse(path.exists())
        path.write_bytes(b"new")
        with self.assertRaises(ValueError):
            pe.restore_project_trash("film",item["trash_id"])
        self.assertEqual(path.read_bytes(),b"new")
        path.unlink()
        restored = pe.restore_project_trash("film",item["trash_id"])
        self.assertFalse(restored["trash"])
        self.assertEqual(path.read_bytes(),self.image)
        self.assertEqual(len(restored["canvas"]["graph"]["recycle"]["nodes"]),1)

    def test_rename_and_revise_brief_without_reselecting_images(self):
        self.save(0, [self.still], [])
        draft = dict(references=[{"rel_proj":self.rel}], confirmed=True, direction="初稿")
        with patch.object(pe, "_now_iso", return_value="2026-09-10T10:11:12+08:00"):
            first = pe.update_step("film","project_charter",{"art_direction":draft})["art_direction"]
        changed=pe.update_step("film","project_charter",{
            "art_direction":dict(first,direction="新总述"),"locked":True})["art_direction"]
        self.assertEqual(changed,dict(first,direction="新总述",revision=2))
        state = (self.folder/"project_state.json").read_bytes()
        for title in ("", "   ", "标题\n换行", "x"*161):
            with self.assertRaises(ValueError):
                pe.rename_project("film",title)
        pe.rename_project("film","  新片名  ","旧片名")
        with self.assertRaises(ValueError):
            pe.rename_project("film","旧窗口","旧片名")
        self.assertEqual(art_direction.load(self.folder),changed)
        self.assertEqual((self.folder/"project_state.json").read_bytes(),state)
        self.assertEqual(pe.list_projects()[0]["title"], "新片名")

    def test_last_project_delete_checks_revision_and_restores_complete_directory(self):
        self.save(0, [self.still], [])
        self.save(1, [], [])
        saved = (self.folder/"canvas.json").read_bytes()
        script = self.folder/"02_script"/"screenplay.json"
        script.write_text('{"status":"draft"}')
        for title, revision in (("别的标题",2),("旧片名",1)):
            with self.assertRaises(ValueError):
                pe.delete_project("film",title,revision)
        item = pe.delete_project("film","旧片名",2)
        self.assertFalse(pe.list_projects())
        self.assertEqual(pe.deleted_projects()[0]["id"],item["id"])
        self.assertEqual(pe.restore_project(item["id"]),"film")
        self.assertFalse(pe.deleted_projects())
        self.assertEqual(saved,(self.folder/"canvas.json").read_bytes())
        self.assertEqual(script.read_text(),'{"status":"draft"}')
        self.assertEqual((self.folder/self.rel).read_bytes(),self.image)
        with self.assertRaises(ValueError):
            pe.restore_project(item["id"])

    def test_legacy_project_archive_refuses_directory_collision(self):
        old = pe.PROJECTS_DIR/".deleted"/"1700000000_film"
        old.parent.mkdir()
        self.folder.rename(old)
        pe.create_project("film","同目录新项目")
        with self.assertRaises(ValueError):
            pe.restore_project(old.name)
        self.assertEqual(pe.deleted_projects()[0]["title"],"旧片名")
        self.assertEqual(pe.list_projects()[0]["title"],"同目录新项目")
        self.assertEqual((old/self.rel).read_bytes(),self.image)

    def test_http_project_controls(self):
        httpd=self.enterContext(server.ThreadingHTTPServer(("127.0.0.1",0),server.StudioHandler))
        thread=threading.Thread(target=httpd.serve_forever,daemon=True)
        thread.start()
        self.addCleanup(httpd.shutdown)
        host=f"http://127.0.0.1:{httpd.server_port}"
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        def request(path,body=None,origin=host):
            req=urllib.request.Request(host+"/api/v5/"+path, None if body is None else json.dumps(body).encode(),
                                       headers={"Origin":origin,"Content-Type":"application/json"})
            with opener.open(req,timeout=5) as resp:
                return json.load(resp)
        with self.assertRaises(urllib.error.HTTPError) as denied:
            request("projects/film/delete",{},"https://elsewhere.invalid")
        self.assertEqual(denied.exception.code,403)
        request("projects/film/rename",{"title":"新片名","previous":"旧片名"})
        result=request("projects/film/delete",{"title":"新片名","revision":0})
        self.assertEqual(request("projects")["deleted_projects"],result["deleted_projects"])
        item=request("deleted-projects")["deleted_projects"][0]
        restored=request("deleted-projects/"+item["id"]+"/restore",{})
        self.assertEqual(restored["projects"][0]["title"],"新片名")
        self.assertFalse(restored["deleted_projects"])
        new=request("projects",{"title":"下一部"})["project"]
        self.assertEqual(new["charter"]["title"],"下一部")
        self.assertNotEqual(new["slug"],"film")
