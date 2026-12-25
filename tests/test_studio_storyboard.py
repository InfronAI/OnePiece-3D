"""The storyboard follows production scenes and stays independent of style and trials."""
from pathlib import Path
import tempfile
import unittest
import uuid
from unittest.mock import patch

from studio import art_direction, project_engine as pe, provenance, screenplay, server, storyboard


class StoryboardTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(pe, 'ROOT', root))
        self.enterContext(patch.object(pe, 'PROJECTS_DIR', root/'projects'))
        self.p = root/'projects'/'film'
        pe.create_project('film', '风暴')
        self.img = server.WEB_DIR/'assets'/'logo.png'
        self.doc = dict(title='风暴', scenes=[
            dict(id='D01', title='登岛', seconds=20, body='两人下船。\n甲「走吧。」\n乙回头。'),
            dict(id='D02', title='栈桥', seconds=8, body='一截断桥沉入海中。')])
        self.script = self.save()
        self.rel = '06_panels/storyboard_v03_01/K01.png'
        path = self.p/self.rel
        path.parent.mkdir()
        path.write_bytes(self.img.read_bytes())
        self.src = dict(asset_kind=storyboard.KIND, scene='D01', scene_range='00:00–00:20',
                        script_revision=1, script_excerpt='甲「走吧。」\n乙回头。')
        pe._atomic_write(self.p/'asset_sources.json', {self.rel:self.src})

    def save(self, action='confirm'):
        head = screenplay.view(self.p)
        return screenplay.save('film', dict(action=action, revision=head['revision'],
                                             production_key=head['production_key'], document=self.doc))

    def bind(self, rel, scene, revision=0):
        return pe.update_step('film', storyboard.STEP, dict(preserve_cursor=True, storyboard_binding=dict(
            rel=rel, scene=scene, key=self.script['production_key'], revision=revision)))

    def test_migration_order_and_progress(self):
        st = pe.load_project_state('film')
        st['steps'].pop(storyboard.STEP)
        st['steps']['character_bible']['note'] = '保留'
        pe._atomic_write(self.p/'project_state.json', st)
        data = pe.update_step('film','script_beats',{'advance':True})
        self.assertEqual([s['step_no'] for s in data['stages']], list(range(1, 7)))
        self.assertEqual([s['id'] for s in data['stages']], [
            'project_charter', 'script_beats', 'segments', 'segment_trials', 'edit', 'final_delivery_qa'])
        self.assertEqual(data['current_step'], 'segments')
        archive = {s['id']:s for s in data['archive_stages']}
        self.assertEqual(archive['character_bible']['state']['note'], '保留')
        self.assertEqual([m['rel_proj'] for s in archive.values() for m in s['media']], [self.rel])
        self.assertEqual(archive[storyboard.STEP]['media'][0]['step_id'], storyboard.STEP)
        self.assertTrue(pe.audit_project_step('film',storyboard.STEP)['passed'])
        data = pe.update_step('film',storyboard.STEP,{'status':'approved','advance':True})
        self.assertEqual(data['current_step'],'segments')
        self.assertFalse(data['screen_tests']['takes'])

    def test_saved_draft_does_not_move_shots_and_new_publication_warns(self):
        self.doc['scenes'][0]['body']='两人离开。'
        self.save('draft')
        info = pe.get_project_detail('film')['storyboard']
        self.assertEqual(info['revision'],1)
        self.assertEqual(info['scenes'][0]['body'],'两人下船。\n甲「走吧。」\n乙回头。')
        self.assertFalse(info['frames'][self.rel]['stale'])
        self.save()
        self.assertTrue(pe.get_project_detail('film')['storyboard']['frames'][self.rel]['stale'])
        self.assertFalse(pe.audit_project_step('film',storyboard.STEP)['passed'])
        self.doc['scenes'].pop(0)
        self.save()
        frame=pe.get_project_detail('film')['storyboard']['frames'][self.rel]
        self.assertTrue(frame['stale'])
        self.assertEqual(frame['scene'],'D01')
        self.assertEqual(frame['excerpt'],self.src['script_excerpt'])

    def test_binding_is_reversible_and_does_not_edit_the_original(self):
        original=(self.p/'asset_sources.json').read_bytes()
        extra='02_storyboard/extra.png'
        (self.p/extra).write_bytes(self.img.read_bytes())
        self.assertEqual(len(self.bind(extra,'D01')['storyboard']['frames']),2)
        with self.assertRaises(ValueError):
            self.bind(extra,'D02')
        self.assertEqual(self.bind(self.rel,'D02',1)['storyboard']['frames'][self.rel]['scene'],'D02')
        self.assertNotIn(self.rel,self.bind(self.rel,'',2)['storyboard']['frames'])
        self.assertEqual(original,(self.p/'asset_sources.json').read_bytes())
        self.assertTrue((self.p/self.rel).exists())
        self.assertEqual(self.script['production_key'],screenplay.view(self.p)['production_key'])

    def test_style_and_missing_media_cannot_be_used(self):
        pe._atomic_write(self.p/art_direction.BRIEF_PATH,dict(confirmed=True,references=[dict(rel_proj=self.rel)]))
        self.assertFalse(pe.get_project_detail('film')['storyboard']['frames'])
        for path in [self.rel, '02_storyboard/unknown.png', '../x.png']:
            with self.assertRaises(ValueError):
                self.bind(path,'D01')
        (self.p/art_direction.BRIEF_PATH).unlink()
        with self.assertRaises(ValueError):
            self.bind(self.rel,'missing')
        pe.review_project_item('film',self.rel,'rejected')
        self.assertFalse(pe.get_project_detail('film')['storyboard']['frames'])

    def test_new_still_job_records_its_scene_and_inputs_without_a_fake_parent(self):
        body=dict(action='draft', engine='imagegen', prompt='风浪中只剩下半截桥', token=uuid.uuid4().hex,
                  storyboard_scene='D02', production_key=self.script['production_key'], inputs=[self.rel])
        for invalid in [dict(storyboard_scene='D99'),dict(production_key='changed'),dict(storyboard_excerpt='错误原文')]:
            with self.assertRaises(ValueError):
                provenance.apply(self.p,{**body,**invalid})
        job=provenance.apply(self.p,body)['job']
        self.assertEqual((job['status'],job['scene'],job['script_revision'],job['parent']),('draft','D02',1,''))
        self.assertEqual(job['script_excerpt'],self.doc['scenes'][1]['body'])
        self.assertEqual(len(pe.get_project_detail('film')['storyboard']['frames']),1)
        media=provenance.complete_imagegen(self.p,job['id'],self.img)['media']
        result=pe.get_project_detail('film')
        self.assertEqual(result['storyboard']['frames'][media['rel_proj']]['scene'],'D02')
        self.assertEqual(result['provenance']['sources'][media['rel_proj']]['inputs'],[self.rel])
        self.assertFalse(result['screen_tests']['takes'])
