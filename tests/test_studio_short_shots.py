"""Reviewing a plan is offline. Only a complete, current selection can be handed off."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studio import project_engine as pe, screenplay, screen_tests, short_shots as ss, server


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


class ShortShotsTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(pe, 'ROOT', root))
        self.enterContext(patch.object(pe, 'PROJECTS_DIR', root/'projects'))
        pe.create_project('film', '潮起')
        self.p = p = pe._proj_dir('film')
        self.rel = '06_panels/wave.png'
        (p/self.rel).write_bytes((server.WEB_DIR/'assets/logo.png').read_bytes())
        art, timeline = p/'01_charter/art_direction.json', p/'02_script/script_timeline.json'
        pe._atomic_write(art, dict(confirmed=True, references=[]))
        pe._atomic_write(timeline, dict(nodes=[]))
        st = self.state()
        for step in ('project_charter','script_beats','key_storyboard'):
            st['steps'][step]['status']='approved'
        pe._atomic_write(p/'project_state.json',st)
        clips=[]
        for i in range(2):
            inputs = [dict(rel=None,from_clip='A')] if i else [dict(rel=self.rel)]
            profiles={m:dict(payload=dict(model=m,prompt=m+' 原稿'),request_seconds=4,inputs=inputs)
                      for m in ('one','two')}
            clips.append(dict(id='AB'[i],title='海浪',scene='S1',key=1,boards=[1],start=10*i,stop=10*(i+1),
                              seconds=1,in_frame=24*i,out_frame=24*(i+1),default='one',profiles=profiles,
                              join='continuation' if i else 'cut',start_from='A' if i else None,end_board=None,
                              prev='A' if i else None,next=None if i else 'B',entry='起浪',action='浪涌',
                              exit='起浪',audio=[]))
        self.plan=dict(format='short-shots-1',version='01',clips=clips,scenes={'S1':{}},seconds=2,fps=24,
                       models={m:dict(model=m) for m in ('one','two')},frames=[dict(number=1)],
                       production_key=screenplay.view(p)['production_key'],files={self.rel:digest(p/self.rel)},
                       art_sha=digest(art),timeline_sha=digest(timeline),bindings=0)
        self.path=p/ss.FOLDER/'plan.json'
        pe._atomic_write(self.path,self.plan)
        self.key=ss.plan(p)[1]
        self.approval=dict(status='approved',advance=True,plan_key=self.key)

    def state(self):
        return pe.load_project_state('film')

    def save(self, id='A', **kw):
        args = dict(id=id,model='two',status='approved',revision=0,key=self.key)
        return ss.review('film',{**args,**kw})

    def test_comparison_is_bound_to_plan_and_does_not_change_progress(self):
        root=self.p/'screen_tests'/'pilot_ab_v01'
        root.mkdir(parents=True,exist_ok=True)
        page=root/'index.html'
        path=root/'comparison.json'
        before=self.state()
        pe._atomic_write(path,dict(label='开场样片',plan_key=self.key))
        self.assertIsNone(ss.summary(self.p,before)['comparison'])
        page.write_text('test')
        self.assertEqual(ss.summary(self.p,before)['comparison']['path'],page.relative_to(self.p).as_posix())
        pe._atomic_write(path,dict(label='旧版',plan_key='old'))
        self.assertIsNone(ss.summary(self.p,before)['comparison'])
        self.assertEqual(self.state(),before)

    def test_approval_is_individual_and_never_submits(self):
        with self.assertRaises(ValueError):
            pe.update_step('film',ss.STEP,self.approval)
        a=self.save(edits={'two':'从堤岸推近'},note='保留风声')
        self.assertEqual(a['summary']['approved'],1)
        self.assertFalse(pe.audit_project_step('film',ss.STEP)['passed'])
        with self.assertRaises(ValueError):
            self.save()
        self.assertTrue(self.save('B')['summary']['ready'])
        with self.assertRaises(ValueError):
            ss.handoff(self.p,self.state())
        with self.assertRaises(ValueError):
            pe.update_step('film',ss.STEP,{**self.approval,'plan_key':'old'})
        detail=pe.update_step('film',ss.STEP,self.approval)
        self.assertEqual(detail['current_step'],'segments')
        self.assertTrue(detail['short_shots']['released'])
        self.assertEqual(detail['screen_tests']['takes'],[])
        result=ss.handoff(self.p,self.state())
        self.assertFalse(result['submitted'])
        a,b=result['jobs']
        self.assertEqual(a['payload'],dict(model='two',prompt='从堤岸推近'))
        self.assertEqual(b['inputs'][0]['from_clip'],a['id'])
        self.assertEqual(b['payload']['prompt'],'two 原稿')
        # Editing after release must withdraw the handoff.
        self.assertFalse(self.save(status='revise',revision=1)['summary']['released'])
        with self.assertRaises(ValueError):
            ss.handoff(self.p,self.state())

    def test_stale_sources_and_replaced_plans(self):
        self.save()
        self.save('B')
        pe.update_step('film',ss.STEP,self.approval)
        src=self.p/self.rel
        old=src.read_bytes()
        src.write_bytes(b'changed')
        self.assertTrue(ss.summary(self.p,self.state())['issue'])
        with self.assertRaises(ValueError):
            ss.handoff(self.p,self.state())
        src.write_bytes(old)
        pe._atomic_write(self.path,{**self.plan,'version':'02'})
        self.assertEqual(ss.summary(self.p,self.state())['approved'],0)
        with self.assertRaises(ValueError):
            self.save(revision=1)
        self.save(key=ss.plan(self.p)[1],status='pending')
        self.assertTrue((self.path.parent/('reviews-'+self.key+'.json')).is_file())
        (self.p/'02_script/script_timeline.json').write_text('{"nodes":[{}]}')
        self.assertFalse(ss.summary(self.p,self.state())['ready'])
        self.assertTrue(ss.summary(self.p,self.state())['issue'])

    def test_invalid_edits_and_timings(self):
        for changes in [dict(edits={'one':'  '}),dict(model='bad'),dict(id='missing'),dict(status='all'),
                        dict(revision=False),dict(note='X'*2001)]:
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                self.save(**changes)
        self.plan['clips'][1]['in_frame']=23
        pe._atomic_write(self.path,self.plan)
        with self.assertRaises(ValueError):
            ss.plan(self.p)
        self.assertTrue(pe.get_project_detail('film')['short_shots']['issue'])

    def test_old_cloud_path_cannot_skip_review(self):
        task=dict(shot_id='S1',summary='潮水',mode='kling',pacing='quick',seconds=4,
                  first=self.rel,confirmed_upload=True)
        with patch.object(screen_tests,'_cloud') as cloud:
            with self.assertRaisesRegex(ValueError,'逐条审阅'):
                screen_tests.create(self.p,task,24)
            cloud.assert_not_called()
        self.assertFalse(screen_tests.view(self.p)['takes'])


if __name__ == '__main__':
    unittest.main()
