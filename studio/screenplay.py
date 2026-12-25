"""Project screenplay. Only an explicit confirmation publishes to production."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from pathlib import Path

FILES = ('script_timeline.json', 'script_beats.json', 'dialogue_script.csv', 'action_beats.csv')
DIALOGUE = re.compile(r'^([^「」]{1,24})「(.+)」$')


def read(path: Path):
    return json.loads(path.read_text('utf8')) if path.is_file() else {}


def tc(seconds):
    return f'{seconds // 60:02d}:{seconds % 60:02d}'


def production_key(folder):
    digest = hashlib.sha256()
    for name in FILES:
        path = folder / name
        digest.update(name.encode())
        if path.exists():
            digest.update(path.read_bytes())
    return digest.hexdigest()


def view(project: Path):
    folder = project / '02_script'
    current = read(folder / 'screenplay.json')
    history = sorted((int(p.stem) for p in (folder/'versions').glob('*.json') if p.stem.isdigit()), reverse=True)
    proposal = folder / 'motion_pass.json'
    return {'revision': 0, 'status': 'draft', **current, 'history': history,
            'has_motion_pass': proposal.is_file() and not proposal.is_symlink(),
            'production_key': production_key(folder)}


def validate(doc, project, publish):
    def field(obj, key, maximum, required=False):
        val = obj.get(key, '')
        if not isinstance(val, str) or len(val) > maximum or (required and not val.strip()):
            raise ValueError(f'请检查 {key}，长度上限为 {maximum} 字')
        return val.strip()

    if not isinstance(doc, dict) or not isinstance(doc.get('scenes'), list) or not 1 <= len(doc['scenes']) <= 240:
        raise ValueError('请保留 1 至 240 场')
    scenes, seen = [], set()
    for i, item in enumerate(doc['scenes'], 1):
        if not isinstance(item, dict):
            raise ValueError('场次格式不正确')
        sid = field(item, 'id', 80)
        if not re.fullmatch(r'[\w-]+', sid) or sid in seen:
            raise ValueError('场次编号重复或缺失')
        seen.add(sid)
        seconds = item.get('seconds')
        if type(seconds) is not int or not 1 <= seconds <= 3600:
            raise ValueError(f'第 {i} 场时长应为 1 至 3600 秒的整数')
        # Old drafts can still be opened after the art board changes. Drop the
        # legacy path on save without resolving it or reading any media.
        legacy = Path(field(item, 'reference', 1024))
        if legacy.is_absolute() or '..' in legacy.parts:
            raise ValueError(f'第 {i} 场旧版路径无效')
        scene = dict(id=sid, seconds=seconds)
        for key, limit in [('title', 180), ('act', 80), ('heading', 250), ('tempo', 30), ('body', 4000)]:
            scene[key] = field(item, key, limit, publish and key in ('title', 'body'))
        scenes.append(scene)
    return dict(title=field(doc, 'title', 180, publish), subtitle=field(doc, 'subtitle', 240),
                premise=field(doc, 'premise', 2000), scenes=scenes)


def compile_script(doc, translations):
    """Keep the text in reading order. Separate cues are for the downstream shot editor."""
    nodes, acts = [], []
    dialogue, beats = io.StringIO(), io.StringIO()
    lines, actions = csv.writer(dialogue), csv.writer(beats)
    lines.writerow(['line_id','act','speaker','emotion','ja','zh','target_s'])
    actions.writerow(['beat_id','shot_id','phase','duration_s','camera_angle','action_physics','kana_shout','sfx_trigger'])
    t = count = 0
    for i, s in enumerate(doc['scenes'], 1):
        end = t + s['seconds']
        act = s['act'] or '正文'
        if not acts or acts[-1]['title'] != act:
            acts.append(dict(act='Act '+str(len(acts)+1), title=act, target_s=0, summary='', beats=[]))
        a = acts[-1]
        a['target_s'] += s['seconds']
        a['beats'].append(f"{tc(t)}–{tc(end)} {s['title']}")
        zh, ja, action = [], [], []
        for line in s['body'].splitlines():
            line = line.strip()
            match = DIALOGUE.fullmatch(line)
            if not match:
                if line:
                    action.append(line)
                continue
            who, words = match.groups()
            count += 1
            translation = translations.get(line, '')
            zh.append(line)
            if translation:
                ja.append(f'{who}「{translation}」')
            lines.writerow([f'L{count:02d}', a['act'], who, '', translation, words, f'{t}-{end}'])
        a['summary'] += (action[0] if action else s['title']) + ' '
        actions.writerow([f'B{i:02d}', s['id'], s['tempo'], s['seconds'], s['heading'], ' '.join(action), '', ''])
        nodes.append(dict(id=s['id'], act=act, timecode=tc(t)+'–'+tc(end), short_title=s['title'],
                          title=s['heading'], beat_summary='\n'.join(action) or s['title'], tempo=s['tempo'],
                          dialogue_zh='\n'.join(zh), dialogue_ja='\n'.join(ja) if len(ja)==len(zh) else ''))
        t = end
    return {'script_timeline':dict(title=doc['title'], total_duration_s=t, nodes=nodes),
            'script_beats':dict(project=doc['title'], premise=doc['premise'], total_target_s=t, acts=acts),
            'dialogue_csv':dialogue.getvalue(), 'action_beats_csv':beats.getvalue()}


def save(slug, payload):
    from studio import project_engine as pe
    with pe._LOCK:
        p = pe._proj_dir(slug)
        folder = p/'02_script'
        if folder.resolve() != p.resolve()/'02_script' or (folder/'versions').is_symlink():
            raise ValueError('剧本目录无效')
        current = view(p)
        if not isinstance(payload, dict) or payload.get('action') not in ('draft','confirm'):
            raise ValueError('请选择保存草稿或确认剧本')
        if payload.get('revision') != current['revision']:
            raise ValueError('另一个窗口已保存新版本。请先导出本页修改，再刷新比对。')
        publish = payload['action'] == 'confirm'
        st = pe.load_project_state(slug)['steps']['script_beats']
        if st['locked']:
            raise PermissionError('本项目的旧剧本受保护，请先在逐镜页解锁编辑')
        if publish and payload.get('production_key') != current['production_key']:
            raise ValueError('逐镜剧本已被修改，请先保存草稿并核对制作版')
        doc = validate(payload.get('document'), p, publish)
        old = read(folder/'screenplay.json')
        rev = current['revision']+1
        record = {'revision':rev, 'saved_at':pe._now_iso(), 'status':'confirmed' if publish else 'draft', 'document':doc}
        if old:
            pe._atomic_write(folder/'versions'/f'{rev-1}.json', old)
        if publish:
            # Archive the actual production files before replacing any of them.
            previous = {n:(folder/n).read_text('utf8') for n in FILES if (folder/n).is_file()}
            pe._atomic_write(folder/'versions'/f'production-before-{rev}.json', {'files':previous, 'state':st})
            derived = compile_script(doc, read(folder/'dialogue_ja.json'))
            pe.update_step(slug, 'script_beats', dict(**derived, status='approved', preserve_cursor=True,
                           checked=[False]*len(pe.STAGE_BY_ID['script_beats']['checklist']),
                           note=f"已确认《{doc['title']}》第 {rev} 版 · {len(doc['scenes'])} 场"))
            record['published_key'] = production_key(folder)
        pe._atomic_write(folder/'screenplay.json', record)
        pe.append_project_ledger(slug, 'screenplay_'+payload['action'], 'script_beats', {'revision':rev})
        return view(p)
