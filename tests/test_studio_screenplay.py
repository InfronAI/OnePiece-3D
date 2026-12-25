"""Checks for the manuscript, separate production timeline and canvas brief."""
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
import urllib.request
import urllib.error

from studio import project_engine as pe, screenplay, server


class ScreenplayTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(pe, "ROOT", self.root))
        self.enterContext(patch.object(pe, "PROJECTS_DIR", self.root / "projects"))
        self.enterContext(patch.object(server, "ROOT", self.root))
        pe.create_project("film", "小岛")
        self.project = self.root/"projects"/"film"
        self.dir = self.project/"02_script"
        self.doc = dict(title="雾", scenes=[
            dict(id=f'D{i}', title=f'场 {i}', act=str(i), seconds=100, body='风起。\n甲「往左走。」')
            for i in range(1, 4)])
        self.args = dict(action='draft', revision=0, document=self.doc)

    def test_motion_review_is_optional_and_keeps_production_intact(self):
        before = screenplay.view(self.project)
        self.assertFalse(before['has_motion_pass'])
        proposal = self.dir / "motion_pass.json"
        proposal.write_text(json.dumps(dict(scenes=[])))
        self.assertEqual(screenplay.view(self.project), {**before, 'has_motion_pass': True})
        proposal.unlink()
        self.assertEqual(screenplay.view(self.project), before)

    def test_draft_confirmation_and_history(self):
        state = (self.project/'project_state.json').read_bytes()
        beats = (self.dir/'script_beats.json').read_text()
        draft = screenplay.save('film', self.args)
        self.assertEqual((self.project/'project_state.json').read_bytes(), state)
        self.assertEqual((self.dir/'script_beats.json').read_text(), beats)
        self.assertFalse((self.dir/'script_timeline.json').exists())
        with self.assertRaises(ValueError):
            screenplay.save('film', self.args)
        self.doc['title'] = "雾散"
        approved = screenplay.save('film',dict(self.args,action='confirm',revision=1,
                                               production_key=draft['production_key']))
        p = pe.get_project_detail('film')
        self.assertEqual(p['screenplay']['status'], 'confirmed')
        self.assertEqual(approved['history'],[1])
        self.assertEqual(p['script_timeline']['total_duration_s'],300)
        self.assertEqual(p['script_timeline']['nodes'][2]['timecode'],'03:20–05:00')
        self.assertEqual(p['script_timeline']['nodes'][1]['dialogue_zh'],'甲「往左走。」')
        self.assertEqual(p['script_timeline']['title'],"雾散")
        self.assertNotIn('往左走',p['script_timeline']['nodes'][1]['beat_summary'])
        self.assertEqual(p['current_step'],json.loads(state)['current_step'])
        self.assertEqual(p['screen_tests']['takes'],[])
        self.assertEqual(p['stages'][1]['state']['status'],'approved')
        self.assertEqual(screenplay.read(self.dir/'versions/1.json')['document']['title'],'雾')
        self.assertEqual(screenplay.read(self.dir/'versions/production-before-2.json')['files']['script_beats.json'], beats)

    def test_server_rejects_bad_scenes_and_stale_confirmations(self):
        for bad in (dict(seconds=0),dict(seconds=True),dict(id='D1'),dict(id='..'),dict(reference='../outside.png')):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                screenplay.save('film', dict(self.args, document=dict(self.doc, scenes=self.doc['scenes']+
                                                    [dict(dict(self.doc['scenes'][0], id='D4'),**bad)])))
        draft=screenplay.save('film',self.args)
        (self.dir/'dialogue_script.csv').write_text('updated by another editor')
        with self.assertRaises(ValueError):
            screenplay.save('film', dict(self.args,action='confirm',revision=1,production_key=draft['production_key']))
        self.assertEqual((self.dir/'dialogue_script.csv').read_text(),'updated by another editor')
        pe.update_step('film','script_beats',{'locked':True})
        with self.assertRaises(PermissionError):
            screenplay.save('film',dict(self.args,revision=1))

    def test_canvas_prompt_and_checks_independent(self):
        img=pe.upload_reference('film',(server.WEB_DIR/'assets/favicon.png').read_bytes(),'look.png')
        step='project_charter'
        art=dict(references=[dict(rel_proj=img['rel_proj'])],confirmed=True,direction="主图",revision=0)
        p=pe.update_step('film',step,dict(art_direction=art, preserve_cursor=True))
        checked=[True,False,True,False]
        pe.update_step('film',step,dict(checked=checked))
        p=pe.update_step('film',step,dict(art_direction=dict(p['art_direction'],direction="主图 · 逆光")))
        self.assertEqual(p['stages'][0]['state']['checked'],checked)
        self.assertEqual(p['art_direction']['direction'],"主图 · 逆光")
        self.assertEqual(p['art_direction']['references'][0]['rel_proj'],img['rel_proj'])
        self.doc['scenes'][0]['reference']=img['rel_proj']  # previous editor format
        draft=screenplay.save('film',self.args)
        self.assertNotIn('reference',draft['document']['scenes'][0])
        self.assertEqual(pe.get_project_detail("film")["art_direction"],p['art_direction'])

    def test_old_scene_art_is_neither_required_nor_published_as_a_frame(self):
        self.doc['scenes'][0]['reference']='canvas_media/retired.png'
        self.doc['scenes'][1]['reference_rel']='01_charter/old.png'
        draft = screenplay.save('film',self.args)
        screenplay.save('film',dict(self.args,action='confirm',revision=1,
                                    production_key=draft['production_key']))
        project = pe.get_project_detail("film")
        for row in project['screenplay']['document']['scenes']+project['script_timeline']['nodes']:
            self.assertFalse({'reference','reference_rel','sample_rel'} & set(row))
        self.assertEqual(project['script_timeline']['nodes'][0]['beat_summary'],'风起。')
        self.assertEqual(project['script_timeline']['total_duration_s'],300)

    def test_save_endpoint(self):
        httpd=self.enterContext(server.ThreadingHTTPServer(('127.0.0.1',0),server.StudioHandler))
        threading.Thread(target=httpd.serve_forever,daemon=True).start()
        self.addCleanup(httpd.shutdown)
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        origin=f'http://127.0.0.1:{httpd.server_port}'
        def send(site):
            req=urllib.request.Request(origin+'/api/v5/projects/film/screenplay',json.dumps(self.args).encode(),
                                      {'Origin':site,'Content-Type':'application/json'})
            with opener.open(req,timeout=4) as resp:
                return json.load(resp)
        with self.assertRaises(urllib.error.HTTPError) as exc:
            send('https://unrelated.invalid')
        self.assertEqual(exc.exception.code,403)
        self.assertEqual(send(origin)['screenplay']['revision'],1)
        self.assertEqual(pe.get_project_detail("film")["screenplay"]["document"]["title"],'雾')
