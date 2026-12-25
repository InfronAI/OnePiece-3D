"""Free canvas, catalog, media import and project isolation."""
import json
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
from pathlib import Path
from unittest.mock import patch

from studio import board, project_engine as pe, server


class CanvasTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(pe, "ROOT", self.root))
        self.enterContext(patch.object(pe, "PROJECTS_DIR", self.root / "projects"))
        self.enterContext(patch.object(server, "ROOT", self.root))
        self.project = self.root / "projects" / "film"
        self.image = (server.WEB_DIR/"assets/logo.png").read_bytes()
        detail = pe.create_project("film", "空白画布")
        self.assertEqual(detail["canvas"], {"graph":None,"media":[]})
        self.note = dict(id="a", kind="text", title="笔记", text="低饱和", x=-340.5, y=78, tags=[])
        self.trial = dict(id="b", kind="trial", x=-12, y=90, tags=["script_beats","character_bible"])
        self.graph = dict(nodes=[self.note,self.trial], edges=[dict(a="a",b="b")], revision=0)

    def test_graph_is_independent_of_stage_and_revisions(self):
        pe.update_step("film", "project_charter", {"locked":True})
        status = (self.project/"project_state.json").read_bytes()
        m = board.upload(self.project, self.image, "photo.png")
        self.assertEqual(m["rel_proj"],board.upload(self.project, self.image, "copy.png")["rel_proj"])
        self.graph["nodes"].append(dict(id="c",kind="image",x=210,y=500,tags=["script_beats"],rel=m["rel_proj"]))
        self.graph["assets"]={m["rel_proj"]:dict(category="人物",note="侧面",favorite=True),
                              "palette-a":dict(category="色彩",title="海",colors=["#202020","#5A6289"])}
        self.assertEqual(board.save(self.project,self.graph,pe.STAGE_DIRS),1)
        detail=pe.get_project_detail("film")
        saved=detail["canvas"]["graph"]
        self.assertEqual(saved["nodes"][1]["tags"],self.trial["tags"])
        self.assertEqual(saved["nodes"][0]["tags"],[])
        self.assertEqual(saved["assets"]["palette-a"]["colors"],["#202020","#5A6289"])
        self.assertEqual((self.project/"project_state.json").read_bytes(), status)
        self.assertIsNone(detail["art_direction"])
        with self.assertRaises(ValueError):
            board.save(self.project,self.graph,pe.STAGE_DIRS)
        self.assertEqual(board.save(self.project,dict(nodes=[],edges=[],revision=1),pe.STAGE_DIRS),2)
        self.assertTrue((self.project/m["rel_proj"]).is_file())
        self.assertEqual(pe.create_project("film_two","独立项目")["canvas"]["media"], [])

    def test_invalid_edges_nodes_assets_and_uploads_rejected(self):
        for changes in [dict(nodes=[self.note,self.note]),dict(edges=[dict(a="a",b="z")]),
                        dict(nodes=[dict(self.note,tags=["made-up"]), self.trial]),
                        dict(nodes=[dict(self.note,x=float("inf")), self.trial]),
                        dict(nodes=[dict(self.note,kind="image",rel="canvas_media/../other.png"),self.trial]),
                        dict(assets={"palette-a":dict(category="色彩",colors=["red"])})]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                board.save(self.project,dict(self.graph,**changes),pe.STAGE_DIRS)
        for path in ("bad.png","bad.mp4","empty.exe"):
            with self.assertRaises(ValueError):
                board.upload(self.project,b"not a file",path)
        self.assertIsNone(board.view(self.project)["graph"])
        self.assertEqual(board.view(self.project)["media"],[])

    def test_http_catalog_to_reference_and_graph(self):
        httpd=self.enterContext(server.ThreadingHTTPServer(("127.0.0.1",0),server.StudioHandler))
        threading.Thread(target=httpd.serve_forever,daemon=True).start()
        self.addCleanup(httpd.shutdown)
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        base=f"http://127.0.0.1:{httpd.server_port}/api/v5/projects/film"

        def request(endpoint,body,kind="application/json"):
            req=urllib.request.Request(base+endpoint,data=body,headers={"Content-Type":kind})
            with opener.open(req,timeout=5) as resp:
                return json.load(resp)

        image=request("/canvas/media?name=hero.png",self.image,"application/octet-stream")["media"]
        self.assertTrue(image["rel_proj"].startswith("canvas_media/"))
        self.assertEqual(request("/canvas",json.dumps(self.graph).encode())["revision"],1)
        payload={"art_direction":{"references":[{"rel_proj":image["rel_proj"]}],"confirmed":True}}
        result=request("/steps/project_charter",json.dumps(payload).encode())["project"]
        self.assertTrue(result["art_direction"]["confirmed"])
        self.assertEqual(result["canvas"]["graph"]["edges"],self.graph["edges"])
        self.assertEqual(result["canvas"]["media"],[image])
