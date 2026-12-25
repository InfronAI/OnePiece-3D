"""No paid or remote calls. All saved media and source annotations are project-local."""
import base64
import hashlib
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch, MagicMock
import urllib.error
import urllib.request
import uuid

from studio import board, project_engine as pe, provenance as pr, server, infron_images
from scripts import infron


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.project = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.original = server.WEB_DIR / "assets/logo.png"
        self.raw = self.original.read_bytes()
        self.rel = board.upload(self.project, self.raw, "A1.png")["rel_proj"]
        self.enterContext(patch.dict(os.environ, FAL_KEY="", INFRON_KEY=""))
        self.enterContext(patch.object(infron, "LOCAL_CONFIG", self.project / ".env.local"))
        self.req = dict(rel=self.rel, action="draft", token=uuid.uuid4().hex, inputs=[self.rel],
                        engine="imagegen", prompt="雨夜逆光", params={"transparent_background": False})

    def test_credit_links_and_record_revisions(self):
        base = {"kind": "generated", "api": "image_gen.imagegen", "model": None}
        (self.project/"asset_sources.json").write_text(json.dumps({self.rel: base}))
        data = dict(action="annotate", kind="web", url="https://example.org/community/42", rel=self.rel)
        pr.apply(self.project, data)
        with self.assertRaises(ValueError):
            pr.apply(self.project, data)
        self.assertEqual(pr.view(self.project)["manual"][self.rel]["url"], data["url"])
        pr.apply(self.project, dict(data, revision=1, kind="generated", model="M", api="custom", params={"steps": 20}))
        loaded = pr.view(self.project)
        self.assertEqual(loaded["sources"][self.rel], base)
        self.assertEqual(loaded["manual"][self.rel]["params"], {"steps": 20})
        self.assertFalse((self.project/"canvas.json").exists())

    def test_reference_review_is_isolated_and_versioned(self):
        directory = self.project / pr.OFFICIAL
        directory.mkdir(parents=True)
        catalog = {"entries": [{"id":"OP01"},{"id":"OP02"}]}
        (directory/"sources.json").write_text(json.dumps(catalog))
        self.assertTrue(pr.view(self.project)["official_gallery"])
        base = dict(action="save_reference_picks",revision=0,ids=["OP02","OP01"])
        with patch.object(infron_images,"submit") as submit,patch.object(pr,"_call") as call:
            for ids in [["other"],["OP01","OP01"],["../file"],[None],None]:
                with self.assertRaises(ValueError):
                    pr.apply(self.project,dict(base,ids=ids))
            result=pr.apply(self.project,base)["selection"]
            self.assertEqual(result["revision"],1)
            self.assertEqual(result["ids"],base["ids"])
            with self.assertRaises(ValueError):
                pr.apply(self.project,base)
            self.assertEqual(json.loads((directory/"selection.json").read_text()),result)
            self.assertFalse((self.project/"canvas.json").exists())
            self.assertFalse((self.project/pr.HISTORY).exists())
            self.assertEqual(pr.apply(self.project,dict(base,ids=[],revision=1))["selection"]["ids"],[])
            submit.assert_not_called()
            call.assert_not_called()

    def test_only_reviewed_originals_enter_the_board(self):
        directory = self.project/pr.OFFICIAL
        (directory/"images").mkdir(parents=True)
        entry = dict(id="OP01", file="images/OP01.png", sha256=hashlib.sha256(self.raw).hexdigest(),
                     title="冰岛", context="北岸", description="山脊", url="https://example.org/1",
                     asset_category="场景")
        (directory/"sources.json").write_text(json.dumps({"entries":[entry, {"id":"OP02"}]}))
        (directory/entry["file"]).write_bytes(self.raw)
        board.save(self.project, dict(revision=0, edges=[dict(a="a",b="b")],
                   nodes=[dict(id=i,kind="text",x=100,y=k*320) for k,i in enumerate("ab")]), pe.STAGE_DIRS)
        before = board.view(self.project)["graph"]
        pr.apply(self.project, dict(action="save_reference_picks",ids=["OP01"],revision=0))
        action = dict(action="place_reference_picks",revision=1)
        with self.assertRaises(ValueError):
            pr.apply(self.project, dict(action,revision=0), pe.STAGE_DIRS)
        (directory/entry["file"]).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            pr.apply(self.project, action, pe.STAGE_DIRS)
        self.assertEqual(board.view(self.project)["graph"], before)
        (directory/entry["file"]).write_bytes(self.raw)
        self.assertEqual(pr.apply(self.project, action, pe.STAGE_DIRS)["added"], 1)
        self.assertEqual(pr.apply(self.project, action, pe.STAGE_DIRS)["added"], 0)
        graph = board.view(self.project)["graph"]
        self.assertEqual(graph["revision"], 2)
        self.assertEqual(graph["nodes"][:-1], before["nodes"])
        self.assertEqual(graph["edges"], before["edges"])
        node = graph["nodes"][-1]
        self.assertEqual(node["group"], "official")
        self.assertEqual(node["tags"], ["project_charter"])
        self.assertEqual(graph["assets"][node["rel"]]["category"], "场景")
        self.assertEqual(pr.view(self.project)["sources"][node["rel"]]["url"], entry["url"])
        self.assertEqual((self.project/node["rel"]).read_bytes(), self.raw)

    def test_review_generated_round_separately_and_reuse_media(self):
        folder = self.project/"art_explorations/04"
        folder.mkdir(parents=True)
        row = dict(status="ready", code="R1", title="岸边", output=self.rel,
                   asset_category="场景", sha256=hashlib.sha256(self.raw).hexdigest())
        (folder/"prompts.json").write_text(json.dumps({"entries":[row]}))
        record = dict(row, kind="generated", collection="art_explorations/04/index.html")
        sources = self.project/"asset_sources.json"
        sources.write_text(json.dumps({self.rel:record}))
        original = sources.read_bytes()
        req = dict(action="save_reference_picks",collection="04",revision=0,ids=["R1"],notes={"R1":"保留远景"})
        for fields in [dict(collection="../04"), dict(ids=["OP01"]), dict(notes={"R2":"x"})]:
            with self.assertRaises(ValueError):
                pr.apply(self.project, dict(req, **fields))
        self.assertEqual(pr.apply(self.project, req)["selection"]["notes"], req["notes"])
        self.assertFalse((self.project/pr.OFFICIAL/"selection.json").exists())
        self.assertFalse((self.project/"canvas.json").exists())
        place = dict(action="place_reference_picks",collection="04",revision=1)
        with patch.object(board, "upload") as upload:
            self.assertEqual(pr.apply(self.project, place, pe.STAGE_DIRS)["added"],1)
            self.assertEqual(pr.apply(self.project, place, pe.STAGE_DIRS)["added"],0)
            upload.assert_not_called()
        graph = board.view(self.project)["graph"]
        self.assertEqual(graph["nodes"][0]["group"],"art04-selected")
        self.assertEqual(graph["nodes"][0]["text"],"保留远景")
        self.assertEqual(sources.read_bytes(),original)

    def test_invalid_links_secrets_and_media(self):
        data = dict(action="annotate", kind="web", rel=self.rel)
        for link in ["file:///server","javascript:alert(1)","https://user:pass@x", " ", "https://x?token=value"]:
            with self.subTest(link=link), self.assertRaises(ValueError):
                pr.apply(self.project, dict(data, url=link))
        with self.assertRaises(ValueError):
            pr.apply(self.project, dict(data, kind="generated", params={"headers":{"Authorization":"test"}}))
        (self.project/"canvas_media/alias.png").symlink_to(self.original)
        for inputs in [["../other/image.png"], ["canvas_media/alias.png"], [self.rel,self.rel], ["/tmp/foo.png"]]:
            with self.assertRaises(ValueError):
                pr.apply(self.project, dict(self.req, inputs=inputs))
        self.assertFalse((self.project/pr.HISTORY).exists())

    def test_draft_completion_and_parent(self):
        with patch.object(pr, "_call") as call:
            job = pr.apply(self.project, self.req)["job"]
            self.assertEqual(job["status"], "draft")
            self.assertIsNone(job["model"])
            with self.assertRaises(ValueError):
                pr.apply(self.project, self.req)
            res = pr.complete_imagegen(self.project, job["id"], self.original, "N1")
            with self.assertRaises(ValueError):
                pr.complete_imagegen(self.project, job["id"], self.original)
            call.assert_not_called()
        child = res["media"]["rel_proj"]
        self.assertNotEqual(child, self.rel)
        self.assertEqual(len(board.view(self.project)["media"]), 2)
        trace = pr.view(self.project)
        self.assertEqual(trace["jobs"][job["id"]]["status"], "ready")
        self.assertEqual(trace["sources"][child]["parent"], self.rel)
        self.assertEqual(trace["sources"][child]["api"],"image_gen.imagegen")
        self.assertEqual(trace["sources"][child]["prompt"],self.req["prompt"])
        self.assertEqual((self.project/child).read_bytes(),self.raw)

    def test_validate_before_request(self):
        req = dict(self.req, action="generate", engine="seedream", params={})
        with patch.object(pr, "_call") as call:
            with self.assertRaises(ValueError):
                pr.apply(self.project, dict(req, confirmed=True))
            with patch.dict(os.environ, FAL_KEY="test"):
                for change in [{}, {"engine":"unknown"}, {"params":{"image_urls":["invalid"]}},
                               {"params":{"seed":-2}}, {"params":{"seed":True}}, {"engine":"imagegen"}]:
                    with self.assertRaises(ValueError):
                        pr.apply(self.project, {**req, "confirmed":bool(change), **change})
            call.assert_not_called()

    def test_provider_requests_with_and_without_references(self):
        for engine, model, params in [
            ("banana", "fal-ai/nano-banana-pro", {"resolution":"2K","aspect_ratio":"16:9","seed":7}),
            ("gpt", "openai/gpt-image-2", {"image_size":"square_hd","quality":"medium"}),
            ("seedream", "fal-ai/bytedance/seedream/v4.5", {"image_size":"auto_2K","seed":0}),
        ]:
            for inputs in [[], [self.rel]]:
                with self.subTest(engine=engine, edit=bool(inputs)), patch.dict(os.environ, FAL_KEY="private-key"), \
                        patch("requests.post") as post:
                    data = "data:image/png;base64," + base64.b64encode(self.raw).decode()
                    r = MagicMock(status_code=200, headers={"x-fal-request-id":"req-42"})
                    r.iter_content.return_value = [json.dumps({"images":[{"url":data}], "seed":24}).encode()]
                    post.return_value.__enter__.return_value = r
                    req = dict(self.req, action="generate", engine=engine, confirmed=True, params=params,
                               inputs=inputs, token=uuid.uuid4().hex)
                    result = pr.apply(self.project,req)
                    body = post.call_args.kwargs["json"]
                    endpoint = model+("/edit" if inputs else "/text-to-image" if engine=="seedream" else "")
                    self.assertEqual(post.call_args.args[0],"https://fal.run/"+endpoint)
                    self.assertTrue(body["sync_mode"])
                    self.assertEqual(body.get("image_urls",[]),[data] if inputs else [])
                    record=pr.view(self.project)["sources"][result["media"]["rel_proj"]]
                    self.assertEqual(record["model"],endpoint)
                    self.assertEqual(record["params"],{k:v for k,v in body.items() if k not in ("prompt","image_urls")})
                    self.assertEqual(record["request_id"], "req-42")
                    with self.assertRaises(ValueError):
                        pr.apply(self.project,req)
                    post.assert_called_once()
        contents=(self.project/pr.HISTORY).read_text()
        self.assertNotIn("private-key",contents)
        self.assertNotIn("base64,",contents)
        self.assertEqual((self.project/self.rel).read_bytes(),self.raw)

    def test_fal_failure_is_not_a_new_version_or_a_retry(self):
        with patch.dict(os.environ,FAL_KEY="test"), patch.object(pr,"_call",side_effect=TimeoutError("private")) as call:
            req = dict(self.req,action="generate",confirmed=True,engine="gpt",params={})
            job=pr.apply(self.project, req)["job"]
            self.assertEqual(job["status"],"error")
            self.assertNotIn("private",job["error"])
            self.assertFalse(pr.view(self.project)["sources"])
            self.assertEqual((self.project/self.rel).read_bytes(),self.raw)
            with self.assertRaises(ValueError):
                pr.apply(self.project,req)
            call.assert_called_once()

    def test_only_named_project_uses_private_config(self):
        folder=self.project/"projects"/"first"
        folder.mkdir(parents=True)
        file=infron.LOCAL_CONFIG
        file.write_text("INFRON_PROJECT=first\nINFRON_KEY=private-test-credential\n")
        file.chmod(0o600)
        self.assertEqual(infron.configured_key(folder),"private-test-credential")
        self.assertEqual(pr.view(folder)["provider"],"Infron")
        self.assertNotIn("private-test-credential",json.dumps(pr.view(folder)))
        self.assertFalse(infron.configured_key(folder.parent/"another"))
        file.chmod(0o644)
        self.assertFalse(infron.configured_key(folder))
        file.rename(self.project/"old")
        file.symlink_to(self.project/"old")
        self.assertFalse(infron.configured_key(folder))

    def test_infron_rerun_and_status_do_not_resubmit(self):
        req=dict(self.req,action="generate",engine="gpt",provider="Infron",params={"size":"2048x1152","quality":"medium"},confirmed=True)
        with patch.dict(os.environ,INFRON_KEY="private-test-credential"), \
                patch.object(infron_images,"_request") as call, \
                patch.object(infron_images,"_download",return_value=self.raw) as fetch, \
                patch.object(pr,"_call") as fal:
            call.side_effect=[{"task_id":"mock42"},{"status":"processing"},
                              {"task_id":"mock42","provider":"Azure","status":"completed","outputs":["https://infron.ai/media/mock"],
                               "cost":{"total_cost":0.042}}]
            with self.assertRaises(ValueError):
                pr.apply(self.project,dict(req,provider="fal"))
            with self.assertRaises(ValueError):
                pr.apply(self.project,dict(req,confirmed=False))
            self.assertFalse(call.called)
            job=pr.apply(self.project,req)["job"]
            self.assertEqual(job["model"],"openai/gpt-image-2/image-to-image")
            self.assertEqual(job["status"],"queued")
            self.assertEqual(job["api"],infron_images.SUBMIT)
            self.assertEqual(job["params"]["size"],"2048x1152")
            payload=call.call_args.kwargs["json"]
            self.assertTrue(payload["image_urls"][0].startswith("data:image/png;base64,"))
            self.assertEqual(payload["n"],1)
            poll={"action":"refresh","token":req["token"]}
            self.assertEqual(pr.apply(self.project,poll)["job"]["status"],"queued")
            result=pr.apply(self.project,poll)
            self.assertEqual(pr.apply(self.project,poll)["job"],result["job"])
            self.assertEqual(sum(c.args[0]=="POST" for c in call.call_args_list),1)
            self.assertEqual(result["job"]["cost_usd"],"0.042")
            self.assertEqual(result["job"]["upstream"],"Azure")
            self.assertEqual(result["job"]["parent"],self.rel)
            fetch.assert_called_once()
            fal.assert_not_called()
            trace=pr.view(self.project)
            self.assertNotIn("private-test-credential",json.dumps(trace))
            self.assertNotIn("base64,",json.dumps(trace))
            self.assertEqual(trace["sources"][result["media"]["rel_proj"]]["request_id"],"mock42")

    def test_infron_restricts_result_hosts_and_supports_three_engines(self):
        for engine in ["gpt","banana","seedream"]:
            for edit in [True,False]:
                api,model,params=pr._settings(engine,{},edit,True)
                self.assertEqual(api,"https://media.onerouter.pro/v1/images/generations")
                self.assertTrue(model.endswith("/image-to-image" if edit else "/text-to-image"))
                self.assertEqual(params["n"],1)
        for url in ["file:///tmp/image","https://untrusted.example/a","https://infron.ai@untrusted.example/a","http://infron.ai/test"]:
            with self.assertRaises(ValueError):
                infron_images._download(url)

    def test_infron_text_models_are_scoped_and_never_forward_references(self):
        engines = {"kling4", "qwen3", "grok2", "mai27", "nb3", "wan27", "sd55", "sun26"}
        for engine in engines:
            with self.subTest(engine=engine):
                spec = infron_images.ENGINES[engine]
                self.assertTrue(spec["text_only"])
                with self.assertRaises(ValueError):
                    pr._settings(engine, {}, False, False)
                with self.assertRaises(ValueError):
                    pr._settings(engine, {}, True, True)
                with self.assertRaises(ValueError):
                    pr._settings(engine, {"n": 10}, False, True)
                url, model, options = pr._settings(engine, {}, False, True)
                self.assertEqual(url, infron_images.SUBMIT)
                self.assertEqual(model, spec["model"] + "/text-to-image")
                self.assertEqual(options.get("n", 1), 1)
                self.assertEqual(options["provider"], {"service_tier": "standard"})
                self.assertNotIn("image_urls", options)
                self.assertNotIn(engine, pr.view(self.project)["engines"])
        with patch.dict(os.environ, INFRON_KEY="test"), patch.object(infron_images, "_request") as request:
            req = dict(self.req, engine="kling4", provider="Infron", action="generate", params={}, confirmed=True)
            with self.assertRaises(ValueError):
                pr.apply(self.project, req)
            request.assert_not_called()
            request.return_value = {"task_id": "t1"}
            job = pr.apply(self.project, dict(req, inputs=[]))["job"]
            self.assertEqual(job["params"]["resolution"], "2k")
            self.assertEqual(job["status"], "queued")
            request.return_value = {"status":"processing", "provider":"Kling AI"}
            self.assertEqual(infron_images.poll("t1", "test")[2]["upstream"], "Kling AI")

    def test_local_endpoint_rejects_cross_origin(self):
        httpd = self.enterContext(server.ThreadingHTTPServer(("127.0.0.1",0), server.StudioHandler))
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.shutdown)
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        url=f"http://127.0.0.1:{httpd.server_port}/api/v5/projects/test/provenance"
        with patch.object(server,"ROOT",self.project):
            infron.LOCAL_CONFIG.write_text("test value")
            (self.project/"link.png").symlink_to(infron.LOCAL_CONFIG)
            for name in (".env.local","%2eenv.local","link.png"):
                with self.assertRaises(urllib.error.HTTPError) as exc:
                    opener.open(url.split("/api/")[0]+"/media/"+name)
                self.assertEqual(exc.exception.code,404)
        with patch.object(pe,"_proj_dir",return_value=self.project):
            for origin in ["https://example.org",url.split("/api/")[0]]:
                req=urllib.request.Request(url,json.dumps(self.req).encode(),
                                           headers={"Origin":origin,"Content-Type":"application/json"})
                if "example" in origin:
                    with self.assertRaises(urllib.error.HTTPError) as exc:
                        opener.open(req)
                    self.assertEqual(exc.exception.code,403)
                else:
                    with opener.open(req) as response:
                        self.assertEqual(json.load(response)["job"]["status"],"draft")

