"""Scene links for storyboards. Art inputs are never candidates by themselves."""
from __future__ import annotations

from studio import art_direction, provenance, screenplay

STEP = 'key_storyboard'
KIND = '剧情分镜候选'


def production(project):
    """Use the published text, including dialogue order. A draft cannot replace it."""
    script = screenplay.view(project)
    timeline = screenplay.read(project/'02_script'/'script_timeline.json')
    record = script
    if script['status'] == 'draft' and timeline.get('nodes'):
        for revision in script['history']:
            previous = screenplay.read(project/'02_script'/'versions'/f'{revision}.json')
            if previous.get('status') == 'confirmed':
                record = previous
                break
    published = record.get('published_key') == script['production_key']
    manuscript = {s['id']: s for s in record.get('document', {}).get('scenes', [])} if published else {}
    scenes = []
    for n in timeline.get('nodes', []):
        s = manuscript.get(n['id'], {})
        body = s.get('body') or '\n'.join(filter(None, [n.get('beat_summary'), n.get('dialogue_zh')]))
        scenes.append(dict(id=n['id'], title=n.get('short_title') or n['id'], heading=n.get('title', ''),
                           timecode=n.get('timecode', ''), tempo=n.get('tempo', ''), body=body))
    return dict(scenes=scenes, revision=record['revision'] if published else None, key=script['production_key'])


def scene_record(project, scene_id, key):
    info = production(project)
    if info['key'] != key:
        raise ValueError('剧本制作版已变化，请刷新后核对场次')
    scene = next((s for s in info['scenes'] if s['id'] == scene_id), None)
    if not scene:
        raise ValueError('请先在剧本制作版中选择已有场次')
    return dict(scene=scene_id, scene_title=scene['title'], scene_range=scene['timecode'],
                script_revision=info['revision'], script_excerpt=scene['body'])


def links(project, state, sources):
    """Original generation records are immutable. A later assignment only changes where a frame is used."""
    info = production(project)
    scenes = {s['id']: s for s in info['scenes']}
    art = art_direction.load(project) or {}
    styles = {r['rel_proj'] for r in art.get('references', [])} if art.get('confirmed') else set()
    bindings = state['steps'][STEP].get('bindings', {})
    candidates = {path: row for path, row in sources.items() if row.get('asset_kind') == KIND}
    frames = {}
    for path, row in {**candidates, **bindings}.items():
        if not row or path in styles or state.get('items', {}).get(path, {}).get('status') in ('rejected', 'discarded'):
            continue
        try:
            provenance._media(project, path, True)
        except ValueError:
            continue
        scene = scenes.get(row.get('scene'))
        excerpt = row.get('script_excerpt', '')
        frames[path] = dict(scene=row.get('scene'), excerpt=excerpt, revision=row.get('script_revision'),
                            title=row.get('scene_title'), manual=path in bindings,
                            stale=not scene or bool(excerpt and excerpt not in scene['body'])
                                  or bool(row.get('scene_range') and row['scene_range'] != scene['timecode']))
    return {**info, 'frames': frames}


def bind(project, state, assignment):
    step = state['steps'][STEP]
    if step['locked']:
        raise PermissionError('请先解锁关键分镜')
    if not isinstance(assignment, dict) or assignment.get('revision') != step.get('binding_revision', 0):
        raise ValueError('分镜关联已变化，请刷新后再试')
    rel = assignment.get('rel')
    provenance._media(project, rel, True)
    art = art_direction.load(project) or {}
    if art.get('confirmed') and any(r['rel_proj'] == rel for r in art.get('references', [])):
        raise ValueError('美术图仅供画风参考，请选择独立的剧情分镜')
    if state.get('items', {}).get(rel, {}).get('status') in ('discarded', 'rejected'):
        raise ValueError('请重新选择可用的分镜')
    scene = assignment.get('scene')
    record = None if scene == '' else scene_record(project, scene, assignment.get('key'))
    step.setdefault('bindings', {})[rel] = record
    step['binding_revision'] = step.get('binding_revision', 0) + 1
    step['status'] = 'in_progress'
    step['checked'] = [False] * len(step['checked'])
