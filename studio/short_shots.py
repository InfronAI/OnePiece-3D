"""Short-shot reviews. No upload, queue client or generation side effects."""
from __future__ import annotations

from functools import lru_cache
import hashlib
import json

STEP = 'short_shots'
FOLDER = '02_short_shots'


def _signature(path):
    s = path.stat()
    return path, s.st_mtime_ns, s.st_ctime_ns, s.st_size


@lru_cache(maxsize=1024)
def _hash(path, *signature):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@lru_cache(maxsize=5)
def _plan(path, *signature):
    raw = path.read_bytes()
    doc = json.loads(raw)
    clips = doc['clips']
    cursor = 0
    frame = 0
    ids = set()
    boards = set()
    for i,c in enumerate(clips):
        prev = clips[i-1] if i else None
        nxt = clips[i+1] if i+1 < len(clips) else None
        if (c['start'] != cursor or c['in_frame'] != frame or c['out_frame'] <= frame
                or not 10 <= c['stop'] - cursor <= 30 or c['id'] in ids
                or c['out_frame'] != (c['stop'] * doc['fps'] + 5)//10
                or c['seconds'] != (c['stop'] - cursor)/10
                or c['scene'] not in doc['scenes'] or not c['boards']
                or c['key'] not in c['boards'] or c['join'] not in ('cut','match','continuation')
                or set(c['profiles']) != set(doc['models']) or c['default'] not in c['profiles']):
            raise ValueError("短镜编排有重叠、空档或配置缺失")
        if (c['prev'] != (prev and prev['id']) or c['next'] != (nxt and nxt['id'])
                or c['start_from'] != (c['prev'] if c['join']=='continuation' else None)
                or c['end_board'] != (nxt['key'] if nxt and nxt['join']=='match' else None)
                or (c['join']!='cut' and (not prev or prev['exit']!=c['entry']))):
            raise ValueError('请核对短镜的前后衔接')
        boards.update(c['boards'])
        for name, profile in c['profiles'].items():
            inputs = profile['inputs']
            payload = profile['payload']
            if (not payload['prompt'].strip() or payload['model']!=doc['models'][name]['model']
                    or profile['request_seconds'] < c['seconds'] or not inputs
                    or any(x['rel'] not in doc['files'] and not (
                        x['rel'] is None and c['start_from'] and x.get('from_clip')==c['prev']) for x in inputs)):
                raise ValueError('请核对提示词、输入图和取用时长')
        ids.add(c['id'])
        cursor, frame = c['stop'], c['out_frame']
    if (doc.get('format') != 'short-shots-1' or not clips or cursor != doc['seconds']*10
            or boards != {b['number'] for b in doc['frames']}
            or frame != doc['seconds']*doc['fps']):
        raise ValueError("请检查短镜时间线")
    return doc, hashlib.sha256(raw).hexdigest()


def plan(project):
    f = project / FOLDER / 'plan.json'
    if not f.is_file():
        return None, ''
    if f.resolve() != project.resolve() / FOLDER / 'plan.json':
        raise ValueError('短镜目录无效')
    return _plan(*_signature(f))


def _issue(project, st, doc):
    try:
        from studio import screenplay
        if any(st['steps'][k]['status']!='approved' for k in ('project_charter','script_beats','key_storyboard')):
            return '请核对美术、剧本与关键分镜的确认状态'
        if screenplay.view(project)['production_key'] != doc['production_key']:
            return '剧本制作版已更新'
        if _hash(*_signature(project/'02_script/script_timeline.json')) != doc['timeline_sha']:
            return '时间线或台词已更新'
        if _hash(*_signature(project/'01_charter/art_direction.json')) != doc['art_sha']:
            return '美术参考已改变'
        if st['steps']['key_storyboard'].get('binding_revision', 0) != doc['bindings']:
            return '分镜关联已改变'
        for rel, expected in doc['files'].items():
            f = project / rel
            if (not f.resolve().is_relative_to(project.resolve()) or f.is_symlink()
                    or st.get('items', {}).get(rel, {}).get('status') in ('discarded', 'rejected')
                    or _hash(*_signature(f)) != expected):
                return '输入图已改变或被移除'
    except OSError:
        return '来源文件已移除'
    return ''


def _preview(project, key):
    """Attach an isolated review cut to its source plan without altering any approvals."""
    for path in sorted((project/'screen_tests').glob('short*_v*/manifest.json'), reverse=True):
        folder = path.parent
        if path.is_symlink() or not folder.resolve().is_relative_to(project.resolve()):
            continue
        try:
            data = json.loads(path.read_text('utf8'))
            if (data.get('stage')==STEP and data.get('plan_key')==key
                    and (folder/'index.html').is_file() and (folder/'preview.mp4').is_file()):
                return {'path':(folder/'index.html').relative_to(project).as_posix(),
                        'count':len(data['clips']), 'seconds':round(data['seconds'],1)}
        except (OSError, ValueError, KeyError, AttributeError, TypeError):
            continue
    return None


def _comparison(project, key):
    """Show a review experiment only alongside the edit it was made for."""
    for f in sorted((project/'screen_tests').glob('*_ab_v*/comparison.json'), reverse=True):
        page = f.with_name('index.html')
        if any(x.is_symlink() or not x.is_file() or x.resolve() != project.resolve()/x.relative_to(project)
               for x in (f,page)):
            continue
        try:
            meta=json.loads(f.read_text('utf8'))
            label=meta.get('label')
            if meta.get('plan_key')==key and isinstance(label,str) and label.strip():
                return dict(path=page.relative_to(project).as_posix(),label=label.strip()[:60])
        except (OSError, ValueError, AttributeError):
            continue
    return None


def summary(project, st):
    empty = dict(count=0, approved=0, revise=0, ready=False, released=False, issue='', key='')
    try:
        doc, key = plan(project)
    except (OSError, KeyError, TypeError, AttributeError, ValueError):
        return {**empty, 'issue': '短镜计划不完整，请核对来源并重建'}
    if not doc:
        return empty
    review = st['steps'][STEP]
    items = review.get('reviews', {}) if review.get('plan_key') == key else {}
    states = [items.get(c['id'], {}).get('status') for c in doc['clips']]
    issue = _issue(project, st, doc)
    ready = not issue and states.count('approved') == len(states)
    opening = doc.get('opening')
    if opening:
        page = project / opening['path']
        if not (page.resolve().is_relative_to((project/FOLDER).resolve()) and page.is_file()):
            opening = None
    return dict(key=key, version=doc['version'], count=len(states), approved=states.count('approved'),
                revise=states.count('revise'), issue=issue, ready=ready, profiles=len(doc['models']),
                preview=_preview(project,key), opening=opening, comparison=_comparison(project,key),
                released=ready and review['status']=='approved' and review.get('release_key')==key)


def require_ready(project, state, released=False):
    s = summary(project, state)
    if s['issue']:
        raise ValueError(s['issue']+'，请先核对新版拆解')
    if not s['count']:
        raise ValueError('当前没有可交接的短镜')
    if not s['ready']:
        raise ValueError(f"短镜已通过 {s['approved']}/{s['count']}，请先逐条审阅")
    if released and not s['released']:
        raise ValueError('请先确认短镜拆解并交给镜头试拍')
    return s


def review(slug, data):
    """Single-clip optimistic concurrency. Never infer approval from saving a draft."""
    from studio import project_engine as pe
    with pe._LOCK:
        p = pe._proj_dir(slug)
        st = pe.load_project_state(slug)
        step = st['steps'][STEP]
        doc, key = plan(p)
        if not doc or not isinstance(data, dict) or data.get('key') != key:
            raise ValueError('短镜版本已变化，请刷新')
        if step.get('locked'):
            raise PermissionError('短镜拆解已锁定')
        issue = _issue(p, st, doc)
        if issue:
            raise ValueError(issue+'，请先更新拆解')
        item = next((c for c in doc['clips'] if c['id']==data.get('id')), None)
        if not item:
            raise ValueError('找不到短镜')
        status, model = data.get('status'), data.get('model')
        note, edits = data.get('note',''), data.get('edits', {})
        if (status not in ('pending','approved','revise') or not isinstance(model, str)
                or model not in item['profiles'] or not isinstance(note, str) or len(note)>2000
                or not isinstance(edits, dict) or any(
                    k not in item['profiles'] or not isinstance(v,str) or not v.strip() or len(v)>5000
                    for k,v in edits.items())):
            raise ValueError('请检查选择的模型、提示词和批注')
        if step.get('plan_key')!=key:
            if step.get('reviews'):
                pe._atomic_write(p/FOLDER/('reviews-'+step['plan_key']+'.json'), step['reviews'])
            step.update(plan_key=key, reviews={})
        records = step['reviews']
        before = records.get(item['id'],{})
        if type(data.get('revision')) is not int or before.get('revision', 0) != data.get('revision'):
            raise ValueError('这条短镜已被其他窗口修改，请刷新后再核对')
        now = pe._now_iso()
        record = dict(status=status, model=model, note=note.strip(), edits=edits,
                      revision=data['revision']+1, saved_at=now)
        records[item['id']] = record
        step.update(status='in_progress', updated_at=now, last_audit=None, release_key=None)
        st['updated_at'] = now
        st['current_step'] = STEP
        pe._atomic_write(p/'project_state.json', st)
        pe.append_project_ledger(slug, 'short_shot_review', item['id'],
                                 dict(status=status, model=model, revision=record['revision'], plan=key))
        return dict(record=record, summary=summary(p,st))


def handoff(project, state):
    """Produce only the reviewed selection, with future tail-frame dependencies preserved."""
    require_ready(project, state, released=True)
    doc, key = plan(project)
    selections = state['steps'][STEP]['reviews']
    jobs = []
    for c in doc['clips']:
        r = selections[c['id']]
        model = r['model']
        version = c['profiles'][model]
        payload = version['payload'].copy()
        if model in r['edits']:
            payload['prompt'] = r['edits'][model]
        jobs.append({**{k:c[k] for k in ('id','title','scene','in_frame','out_frame','prev','next','key','boards',
                                          'start_from','end_board','seconds','join','audio','exit','entry','action')},
                     **{k:c[k] for k in ('composition','opening_pose','performers','source_range') if k in c},
                     'model':model,'note':r['note'],'review_revision':r['revision'],**version,'payload':payload})
    return dict(submitted=False, key=key, fps=doc['fps'], version=doc['version'], models=doc['models'],
                files=doc['files'], frames=doc['frames'], jobs=jobs)
