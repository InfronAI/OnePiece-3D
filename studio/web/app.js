/* OnePiece Studio v6 — Calm Cinema-Grade Minimalist Project Workbench */
const STATUS_LABEL = {
  approved: '已通过',
  pending_review: '待审片',
  in_progress: '进行中',
  pending: '未开始',
  needs_redo: '需返工',
  rejected: '已淘汰',
  discarded: '已丢弃',
};

const SHORT_STEP_NAMES = {
  canvas:'画布素材',
  project_charter: '美术参考',
  segments: '剧情分段', segment_trials: '段落试拍', edit: '剪辑精修',
  script_beats: '剧本创作',
  key_storyboard: '分镜库',
  short_shots: '短镜补拍',
  character_bible: '历史试拍',
  voice_premix: '先导配音',
  animatic_layout: '分镜预演',
  keyframe_production: '关键帧原画',
  motion_and_sandbox: '动态演绎',
  audio_mastering: '多轨混音',
  typography_subtitles: '字幕排版',
  final_delivery_qa: '成片',
};

const PHASES = [
  { label: '创作', ids: ['project_charter', 'script_beats'] },
  { label: '段落制作', ids: ['segments', 'segment_trials'] },
  { label: '后期', ids: ['edit', 'final_delivery_qa'] },
];
const allStages=()=>[...PROJECT.stages,...PROJECT.archive_stages];

const ASSET_FRIENDLY = {
  '01_kuzan_3dcg_bible': '青雉 · 暗黑 3D CG 角色卡',
  '02_akainu_3dcg_bible': '赤犬 · 暗黑 3D CG 角色卡',
  '03_sengoku_3dcg_bible': '战国 · 暗黑 3D CG 角色卡',
  '04_punk_hazard_3dcg_env': '庞克哈萨德 · 战前双舰登岛环境',
  '05_admirals_back_turnaround_3dcg': '双大将背面「正義」大衣三视图圣经',
  'forensic_metrics_comparison': '逆向实测数据对比图（参考片 vs 样片）',
  'forensic_choreography_strip': '5 秒打斗机位微切视觉实证图',
  '01_sengoku_jp_stem_48k': '战国 · 日语对白干声 (48kHz)',
  '02_akainu_jp_stem_48k': '赤犬 · 日语对白干声 (48kHz)',
  '03_kuzan_jp_stem_48k': '青雉 · 日语对白干声 (48kHz)',
  '04_pilot_dialogue_guide_63s': '全片日语先导对白导轨 (63s)',
  'punk_hazard_animatic_24fps': '24fps 全片静态预演 (Animatic)',
  'previs_action_s05_s06_24fps': 'S05–S06 152 BPM 动作快切预演 (Pre-Vis)',
  'S01_sengoku_resigns': 'S01 · 战国马林梵多辞任',
  'S02_warships_punk_hazard': 'S02 · 双舰驶抵庞克哈萨德',
  'S03_akainu_magma_oath': 'S03 · 赤犬熔岩觉醒立誓',
  'S04_kuzan_ice_age': 'S04 · 青雉起手「冰河时代」',
  'S05_ice_vs_magma_clash': 'S05 (v1) · 冰川海啸 VS 大喷火',
  'S06_ice_saber_vs_meigo': 'S06 · 冰军刀 VS 冥狗近战',
  'S07_split_island_cataclysm': 'S07 · 庞克哈萨德冰火永分',
  'S08_kuzan_ice_leg_departure': 'S08 · 断腿寒冰义肢踏冰独行',
  'S05v2_C02_kuzan_fisheye_fist_start': 'C02 · 18mm 鱼眼冰拳蓄力（大透视）',
  'S05v2_C03_chest_impact_guard_start': 'C03 · 贴脸过肩冰拳砸胸格挡',
  'S05v2_C04_akainu_giant_fist_start': 'C04 · 反向大透视赤犬熔岩巨拳破屏',
  'S05v2_C05_kuzan_aerial_saber_start': 'C05 · 极低仰拍青雉高空冰刀劈落',
  'S05v2_C07_kuzan_knockback_start': 'C07 · 冥狗破防碎刃与青雉倒飞砸岩',
  'S05v2_C02_kuzan_fisheye_fist': 'v2-C02 · 鱼眼冰拳突进 (1080p)',
  'S05v2_C03_chest_impact_guard': 'v2-C03 · 贴脸冰拳撞击格挡 (1080p)',
  'S05v2_C04_akainu_giant_fist': 'v2-C04 · 熔岩巨拳破屏反击 (1080p)',
  'S05v2_C05_kuzan_aerial_saber': 'v2-C05 · 高空冰军刀俯冲劈斩 (1080p)',
  'S05v2_C07_kuzan_knockback': 'v2-C07 · 冥狗破防击飞砸岩 (1080p)',
  'S05_S06_v2_DarkCinema_15s': 'S05–S06 v2 暗黑电影调色 · 硬核打击 14s 成片',
  'S05_S06_v2_Hardcore_15s': 'S05–S06 v2 硬核打击 14s（调色前）',
  '01_original_dark_score_sfx_bed_48k': '原创暗黑交响配乐与冰火音效轨',
  '02_punk_hazard_pilot_master_48k': 'v1 样片广播级混音母带 (-14 LUFS)',
  '03_s05_s06_hardcore_152bpm_48k': 'v2 硬核打斗 152BPM 超低音重击母带',
  '01_opening_title_card': '片头电影标题卡',
  '02_ending_credits_card': '片尾终局字幕卡',
  '03_dark_cinema_lut_lookdev': '暗黑哥特电影 LUT 调色 Look-Dev 对照表',
  'PunkHazard_3DCG_Pilot_v2_DarkCinema_24fps': '终审正片 v2 · 暗黑电影调色硬核版 (1080p 24fps)',
  'PunkHazard_3DCG_Pilot_v2_Hardcore_24fps': '正片 v2 · 硬核打击版（调色前）',
  'PunkHazard_AB_Compare_Before_vs_After': 'S05–S06 改造前后 A/B 实测对比片 (Before vs After)',
  'PunkHazard_3DCG_Pilot_24fps_1080p': '初版样片 v1 · 1080p 24fps 中日字幕版',
  'PunkHazard_3DCG_Pilot_Clean_NoSub': '纯净无字母带（含可选外挂字幕）',
};

const LOCK_SVG = `<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>`;

let PROJECTS = [];
let DELETED_PROJECTS = [];
let PROJECT = null;
let ACTIVE_SLUG = null;
let SELECTED_STEP = null;
const stageTabs = new Map();
let DRAWER_TAB = 'trash';
let MODAL_LIST = [];
let MODAL_INDEX = -1;
// Remember in-progress text and checklist edits when a director visits the canvas or the reference board.
const stageEdits = new Map();

const esc = s => String(s ?? '').replace(/[&<>"']/g, m => ({ '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;' }[m]));
const fmtBytes = n => !n ? '—' : (n >= 1e6 ? (n/1e6).toFixed(1)+' MB' : (n >= 1e3 ? (n/1e3).toFixed(0)+' KB' : n+' B'));
const pillHtml = st => `<span class="pill pill-${esc(st)}">${esc(STATUS_LABEL[st] || st)}</span>`;
const prettyAssetName = m => ASSET_FRIENDLY[m.stem] || m.stem.replace(/^PH_art\d+_/,'').replace(/[_-]+/g, ' ');

function phaseOf(stepId) {
  return (PHASES.find(p => p.ids.includes(stepId)) || { label: '' }).label;
}

function toast(msg, isErr = false) {
  const host = document.getElementById('toast-host');
  const el = document.createElement('div');
  el.className = 'toast' + (isErr ? ' err' : '');
  el.textContent = msg;
  host.appendChild(el);
  setTimeout(() => el.remove(), 3200);
}

async function api(url, method = 'GET', body = null) {
  const opts = { method, headers: {} };
  if (body !== null) {
    opts.headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body);
  }
  const r = await fetch(url, opts);
  const data = await r.json();
  if (!r.ok || data.ok === false) throw new Error(data.error || `HTTP ${r.status}`);
  return data;
}

/* ==================== TOPBAR ==================== */
function renderTopbar() {
  const sel = document.getElementById('project-select');
  if (!PROJECTS.length) {
    sel.innerHTML = '<option value="">暂无项目</option>';
  } else {
    sel.innerHTML = PROJECTS.map(p =>
      `<option value="${esc(p.slug)}" ${p.slug === ACTIVE_SLUG ? 'selected' : ''}>${esc(p.title)}</option>`
    ).join('');
  }
  sel.title=PROJECT?.charter.title || '切换项目';
  sel.disabled=!PROJECT;
  for(const id of ['btn-manage-project','btn-audit-all','open-library'])document.getElementById(id).disabled=!PROJECT;
  if (!PROJECT) document.querySelector('#open-library span').textContent='';
  syncTrash();
}

/* ==================== AIRY LEFT SIDEBAR ==================== */
function renderStepperRail() {
  const progEl = document.getElementById('rail-progress');
  const listEl = document.getElementById('stepper-list');

  if (!PROJECT) {
    progEl.innerHTML = '<div class="prog-meta">请先点击顶部「新建」创建项目</div>';
    listEl.innerHTML = '';
    return;
  }

  const stages = PROJECT.stages || [];
  const byId = Object.fromEntries(stages.map(s => [s.id, s]));
  const draft=PROJECT.screenplay?.status==='draft'&&PROJECT.screenplay?.document;
  const phaseStatus=s=>s.id==='script_beats'&&draft?'in_progress':s.state.status||'pending';
  const doneN = stages.filter(s => phaseStatus(s) === 'approved').length;
  const pct = Math.round((doneN / stages.length) * 100);
  const ch = PROJECT.charter || {};

  progEl.innerHTML = `
    <div class="prog-row">
      <span class="prog-label">项目进度</span>
      <span class="prog-val">${doneN} / ${stages.length}</span>
    </div>
    <div class="prog-track"><div class="prog-fill" style="width:${pct}%"></div></div>
    <div class="prog-meta">${esc(ch.fps || 24)} fps · ${PROJECT.screenplay?.document?'剧本 '+PROJECT.screenplay.document.scenes.reduce((n,s)=>n+s.seconds,0)+' 秒'+(draft?' · 待确认':'') :esc(ch.target_duration_s || 180)+'s · 0→1 原创'}</div>
  `;

  listEl.innerHTML = PHASES.map(ph => `
    <div class="phase-group">
      <div class="phase-label">${esc(ph.label)}</div>
      ${ph.ids.map(id => {
        const s = byId[id];
        if (!s) return '';
        const active = s.id === SELECTED_STEP ? 'active' : '';
        const r = phaseStatus(s);
        const dot = String(s.step_no).padStart(2,'0');
        const rightMeta = [
          s.id==='project_charter' ? References.current().references.length || '' :
          s.id==='segments' ? (PROJECT.sequence.count ? PROJECT.sequence.count+' 段' : '') :
          s.id==='segment_trials' ? (PROJECT.sequence.count ? PROJECT.sequence.selected+' / '+PROJECT.sequence.count : '') :
          ['edit','final_delivery_qa'].includes(s.id) ? '' :
          s.id==='script_beats' ? (PROJECT.screenplay?.document?.scenes.length||Shots.nodes().length)+' 场 ↗' : s.media.length || '',
          s.state.locked ? LOCK_SVG : '',
        ].filter(Boolean).join('');
        return `
          <button aria-current="${active ? 'step' : 'false'}" class="step-item st-${esc(r)} ${active}" data-step-id="${esc(s.id)}" title="${esc(s.name)}">
            <span class="step-dot">${dot}</span>
            <span class="step-name">${esc(SHORT_STEP_NAMES[s.id] || s.name)}</span>
            ${rightMeta ? `<span class="step-meta">${rightMeta}</span>` : ''}
          </button>
        `;
      }).join('')}
    </div>
  `).join('');

  listEl.querySelectorAll('[data-step-id]').forEach(b => {
    if (Sequences.handles(b.dataset.stepId)) {
      b.onclick=()=>openStep(b.dataset.stepId);
      return;
    }
    if (b.dataset.stepId==='script_beats') {
      b.addEventListener('click',openManuscript);
      return;
    }
    b.addEventListener('click', () => Pipeline.mark(b.dataset.stepId));
    b.addEventListener('dblclick', () => openStep(b.dataset.stepId));
  });
}

/* ==================== CINEMA MEDIA GALLERY ==================== */
function renderMediaGrid(step) {
  if (!step.media.length) return '';
  const imgsAndVids = step.media.filter(m => m.kind === 'image' || m.kind === 'video');
  const auds = step.media.filter(m => m.kind === 'audio');
  let html = '';

  if (auds.length) {
    html += `
      <div class="section">
        <div class="section-head">
          <div class="section-title">音频资产（${auds.length}）</div>
        </div>
        <div class="audio-grid">
          ${auds.map(a => `
            <div class="audio-box">
              <div class="row-between"><div class="mcard-title">${esc(prettyAssetName(a))}</div>${pillHtml(a.state.status)}</div>
              <div class="mono-dim" style="margin-top:4px">${fmtBytes(a.size_bytes)}</div>
              <audio controls preload="none" src="/media/${esc(a.rel_root)}?t=${a.mtime}"></audio>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }

  if (imgsAndVids.length) {
    const heroVideo = step.id === 'final_delivery_qa'
      ? (imgsAndVids.find(m => /DarkCinema/i.test(m.stem)) || imgsAndVids.find(m => /v2_Hardcore/i.test(m.stem)) || imgsAndVids.find(m => m.kind === 'video'))
      : null;
    if (heroVideo) {
      const panelStage = allStages().find(s => s.id === 'keyframe_production');
      const posterAsset = panelStage && (panelStage.media.find(m => /C02|clash|S05/i.test(m.stem)) || panelStage.media[0]);
      const posterAttr = posterAsset ? `poster="/media/${esc(posterAsset.rel_root)}?t=${posterAsset.mtime}"` : '';
      const abVid = imgsAndVids.find(m => /AB_Compare/i.test(m.stem));
      const tel = PROJECT.combat_telemetry;
      html += `
        <div class="section">
          <div class="section-head">
            <div class="section-title">终审影院直放 · ${esc(prettyAssetName(heroVideo))}</div>
            <div class="section-sub">${fmtBytes(heroVideo.size_bytes)} · 原生 24fps 1080p BT.709</div>
          </div>
          <div style="background:#04060a;border:1px solid var(--border-hi);border-radius:12px;overflow:hidden;box-shadow:0 18px 48px rgba(0,0,0,0.55)">
            <video id="hero-player" controls preload="metadata" ${posterAttr} src="/media/${esc(heroVideo.rel_root)}?t=${heroVideo.mtime}" style="width:100%;max-height:540px;display:block;background:#000"></video>
          </div>
          ${abVid ? `
            <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
              <button class="btn btn-primary" data-swap-src="/media/${esc(heroVideo.rel_root)}?t=${heroVideo.mtime}">播放暗黑电影终审正片 v2</button>
              <button class="btn btn-subtle" data-swap-src="/media/${esc(abVid.rel_root)}?t=${abVid.mtime}">切换播放：改造前后 A/B 实测对比片</button>
            </div>
          ` : ''}
        </div>
      `;
      if (tel && tel.before_v1 && tel.after_v2_hardcore) {
        const b = tel.before_v1, a = tel.after_v2_hardcore;
        html += `
          <div class="card">
            <div class="card-head">
              <div class="card-title">S05–S06 硬核改造前后 · 像素与声波量化取证对比</div>
              <span class="pill pill-approved">v7 打击感门禁达标</span>
            </div>
            <div class="qa-list">
              <div class="qa-row pass"><div><div class="qa-name">画面平均运动烈度 (MAE)</div><div class="qa-detail">改造前 v1：${b.motion_mae_mean}  →  改造后 v2：<b>${a.motion_mae_mean}</b>（P95 爆发峰值 ${a.motion_mae_p95}）</div></div><span class="pill pill-approved">大幅跃升</span></div>
              <div class="qa-row pass"><div><div class="qa-name">打斗镜长与切镜频率</div><div class="qa-detail">改造前 v1：${b.shot_dur_median_s}s/镜（${b.cuts_per_min} cuts/min）  →  改造后 v2：<b>${a.shot_dur_median_s}s/镜（${a.cuts_per_min} cuts/min）</b></div></div><span class="pill pill-approved">快切连招</span></div>
              <div class="qa-row pass"><div><div class="qa-name">卡肉顿帧 (Hit-Stop) 与黑白冲击帧 (Impact Flash)</div><div class="qa-detail">改造前 v1：卡肉 ${b.hit_stop_clusters} 次 · 冲击帧 ${b.impact_flash_events} 次  →  改造后 v2：<b>卡肉 ${a.hit_stop_clusters} 次 · 冲击帧 ${a.impact_flash_events} 次</b></div></div><span class="pill pill-approved">拳拳到肉</span></div>
              <div class="qa-row pass"><div><div class="qa-name">20–90Hz 胸腔超低频占比</div><div class="qa-detail">改造前 v1：${b.sub_bass_20_90hz_pct}%  →  改造后 v2：<b>${a.sub_bass_20_90hz_pct}%</b>（对标参考片 57.7%）</div></div><span class="pill pill-approved">重击低频</span></div>
            </div>
          </div>
        `;
      }
    }
    const denseCls = imgsAndVids.length > 4 ? 'dense' : '';
    html += `
      <div class="section">
        <div class="section-head">
          <div class="section-title">本步视觉资产（${imgsAndVids.length}）</div>
          <div class="section-sub">点击任意画面全屏审片、批注或退回</div>
        </div>
        <div class="media-grid ${denseCls}">
          ${imgsAndVids.map((m, mi) => `
            <div class="mcard ${m.state.status === 'discarded' ? 'discarded' : ''}" data-open-idx="${mi}">
              <div class="mcard-thumb">
                ${m.kind === 'video'
                  ? `<video muted preload="none" src="/media/${esc(m.rel_root)}?t=${m.mtime}"></video>`
                  : `<img src="${esc(References.url(m))}" draggable="true" loading="lazy" alt="${esc(prettyAssetName(m))}">`}
                <div class="mcard-tr">${pillHtml(m.state.status || 'pending_review')}</div>
                <div class="mcard-hover-hint">全屏审片</div>
              </div>
              <div class="mcard-foot">
                <div class="mcard-title">${esc(prettyAssetName(m))}</div>
                <div class="mcard-size">${fmtBytes(m.size_bytes)}</div>
              </div>
              ${m.state.note ? `<div class="mcard-note">批注：${esc(m.state.note)}</div>` : ''}
              ${m.kind==='image'?Shots.shortcuts(m):`<div class="frame-shortcuts"><button class="ref-action" data-place="${esc(m.rel_proj)}">放到画布</button></div>`}
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }
  return html;
}

/* ==================== MAIN CANVAS ==================== */
function renderStageMain(main, stepId) {
  const local = id => main.querySelector('[data-control="'+id+'"]') || main.querySelector('#'+id);
  const tabKey = ACTIVE_SLUG+'/'+stepId;
  const STAGE_TAB = stageTabs.get(tabKey) || 'work';
  let GUIDE_OPEN=false;
  if (!PROJECT) {
    main.innerHTML = `
      <div class="card" style="padding:56px 28px;text-align:center;margin-top:24px">
        <img src="/assets/logo.png" width="52" height="52" style="border-radius:12px;margin:0 auto 16px" alt="">
        <h2 style="margin:0 0 8px;font-size:20px">开始新项目</h2>
        <p class="section-sub" style="max-width:440px;margin:0 auto 22px">在无限画布上开始创作，或从回收站恢复项目。</p>
        <button class="btn btn-primary" id="btn-empty-new" style="padding:9px 20px">新建项目</button>
      </div>
    `;
    local('btn-empty-new').addEventListener('click', openNewProjectModal);
    return;
  }

  if(Sequences.handles(stepId)) return Sequences.mount(main,stepId);
  const auxiliary=PROJECT.archive_stages.some(s=>s.id===stepId);
  const stages = auxiliary ? PROJECT.archive_stages : PROJECT.stages;
  const idx = Math.max(0, stages.findIndex(x => x.id === stepId));
  const step = stages[idx];
  const isCharter = step.id === 'project_charter';
  const isShort = step.id === 'short_shots';
  const isBoard = step.id === 'key_storyboard';
  const isTrial = step.id === 'character_bible';
  const next = auxiliary ? null : stages[idx+1];
  const readOnly = (isCharter || step.id==='script_beats') && step.state.locked;
  const st = step.state;
  const audit = st.last_audit;
  const ch = PROJECT.charter || {};
  const preset = PROJECT.preset || {};
  const prompts = PROJECT.prompt_templates || {};
  const checkedN = (st.checked || []).filter(Boolean).length;

  let tabBody = '';
  if (STAGE_TAB === 'work') {
    let editorHtml = '';
    if (isCharter) {
      editorHtml = References.board();
    } else if (step.id === 'script_beats') {
      editorHtml = `<div class="script-link"><strong>逐镜制作版 · ${esc(PROJECT.script_timeline?.total_duration_s||0)} 秒</strong>
        <button class="btn btn-primary" data-read-script>打开剧本全文 ↗</button></div>` + Shots.scriptHTML() + `
        <details class="fold-card">
          <summary><span>武术动作四拍分镜表（02_script/action_beats.csv）</span><span class="mono-dim">展开编辑</span></summary>
          <div class="fold-body"><textarea class="code-area" id="ed-action-beats-csv">${esc(PROJECT.action_beats_csv || '')}</textarea></div>
        </details>
        <details class="fold-card">
          <summary><span>三幕剧本节拍 JSON（02_script/script_beats.json）</span><span class="mono-dim">展开编辑</span></summary>
          <div class="fold-body"><textarea class="code-area" id="ed-script-json">${esc(JSON.stringify(PROJECT.script_beats || {}, null, 2))}</textarea></div>
        </details>
        <details class="fold-card">
          <summary><span>中日双语台词表 CSV（02_script/dialogue_script.csv）</span><span class="mono-dim">展开编辑</span></summary>
          <div class="fold-body"><textarea class="code-area" id="ed-dialogue-csv">${esc(PROJECT.dialogue_csv || '')}</textarea></div>
        </details>
      `;
    } else if (isShort) {
      editorHtml = ShortShots.html();
    } else if (isBoard) {
      editorHtml = Storyboards.html();
    } else if (step.id === 'character_bible') {
      editorHtml = Shots.trialsHTML() + '<details class="fold-card bible-assets"><summary>角色与场景设定库 · '+step.media.length+' 份素材</summary><div class="fold-body">' + renderMediaGrid(step) + '</div></details>' + (prompts.character_bible_card ? `
        <details class="fold-card">
          <summary>
            <span>角色设定卡提示词模板</span>
            <span class="mono-dim">展开 / 复制</span>
          </summary>
          <div class="fold-body">
            <div style="display:flex;justify-content:flex-end;margin-bottom:10px">
              <button class="btn btn-subtle" data-copy-el="tpl-bible">复制提示词</button>
            </div>
            <textarea class="code-area" id="tpl-bible" readonly style="min-height:110px">${esc(prompts.character_bible_card)}</textarea>
          </div>
        </details>
      ` : '');
    } else if (step.id === 'animatic_layout') {
      editorHtml = Shots.chosenHTML() + renderMediaGrid(step) + `
        <div class="card">
          <div class="card-head"><div class="card-title">逐镜分镜脚本表</div><span class="mono-dim">05_animatic/shot_list.csv</span></div>
          <textarea class="code-area" id="ed-shots-csv" style="min-height:240px">${esc(PROJECT.shot_list_csv || '')}</textarea>
        </div>
      `;
    } else if (step.id === 'motion_and_sandbox') {
      editorHtml = renderMediaGrid(step) + `
        <details class="fold-card">
          <summary><span>黄金动作切片时间码表（07_motion/golden_slices.json · 去头尾废帧）</span><span class="mono-dim">展开编辑</span></summary>
          <div class="fold-body">
            <textarea class="code-area" id="ed-golden-slices" style="min-height:180px">${esc(JSON.stringify(PROJECT.golden_slices || { slices: [] }, null, 2))}</textarea>
          </div>
        </details>
      ` + (prompts.multishot_scene_updream ? `
        <details class="fold-card">
          <summary>
            <span>多镜原生音画同步提示词模板</span>
            <span class="mono-dim">展开 / 复制</span>
          </summary>
          <div class="fold-body">
            <div style="display:flex;justify-content:flex-end;margin-bottom:10px">
              <button class="btn btn-subtle" data-copy-el="tpl-scene">复制提示词</button>
            </div>
            <textarea class="code-area" id="tpl-scene" readonly style="min-height:160px">${esc(prompts.multishot_scene_updream)}</textarea>
          </div>
        </details>
      ` : '');
    } else {
      editorHtml = renderMediaGrid(step) || `
        <div class="card" style="padding:36px 24px;text-align:center">
          <div class="card-title" style="margin-bottom:6px">本步骤尚无产出资产</div>
          <div class="section-sub" style="margin-bottom:16px">生成后的图片、音频或视频放入 <code>${esc(step.rel_dir)}/</code> 将自动展示于此。</div>
          <div class="mono-dim">验收门禁：${esc(step.qa_gate)}</div>
        </div>
      `;
    }

    tabBody = (['script_beats','key_storyboard','short_shots','character_bible'].includes(step.id) ? '' : References.strip(step)) + editorHtml;
  } else if (STAGE_TAB === 'qa') {
    tabBody = `
      <details class="fold-card" open>
        <summary>
          <span>创作自检清单</span>
          <span class="mono-dim" data-checked-count>${checkedN} / ${step.checklist.length} 已勾</span>
        </summary>
        <div class="fold-body">
          <div class="checklist">
            ${step.checklist.map((txt, ci) => {
              const chk = Boolean((st.checked || [])[ci]);
              return `<label class="check-item ${chk ? 'done' : ''}"><input type="checkbox" data-chk-idx="${ci}" ${chk ? 'checked' : ''}><span>${esc(txt)}</span></label>`;
            }).join('')}
          </div>
        </div>
      </details>
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">自动检查</div>
            <div class="mono-dim">${audit ? `最近检查　${esc(audit.audited_at)}` : '尚未运行'}</div>
          </div>
          <button class="btn btn-primary" id="btn-step-audit">重新质检</button>
        </div>
        <div class="qa-list">
          ${audit ? audit.checks.map(c => `
            <div class="qa-row ${c.severity === 'info' ? 'info' : (c.ok ? 'pass' : 'fail')}">
              <div>
                <div class="qa-name">${esc(c.name)}</div>
                <div class="qa-detail">${esc(c.detail)}</div>
                ${c.standard ? `<div class="qa-std">标准：${esc(c.standard)}</div>` : ''}
              </div>
              <span class="pill ${c.ok ? 'pill-approved' : 'pill-rejected'}">${c.ok ? '通过' : c.severity==='info' ? '提示' : '待处理'}</span>
            </div>
          `).join('') : '<div class="section-sub">点击「重新质检」检查当前项目。</div>'}
        </div>
      </div>
    `;
  }

  main.innerHTML = `
    <div class="zone-bar">
      <button class="zone-grip" tabindex="-1">
        <svg width="12" height="18" viewBox="0 0 12 18" fill="currentColor"><path d="M2 2h3v3H2zM8 2h3v3H8zM2 8h3v3H2zM8 8h3v3H8zM2 14h3v3H2zM8 14h3v3H8z"/></svg>
        <span>${auxiliary?'资料':String(step.step_no).padStart(2,'0')}</span>${esc(SHORT_STEP_NAMES[step.id])}
      </button>
      <div class="header-badges">
        ${isCharter && !PROJECT.art_direction && st.status==='approved' ? '<span class="pill pill-pending">待选图</span>' : pillHtml(st.status)}
        ${st.locked ? `<button class="btn btn-subtle" id="btn-unlock-legacy">解锁编辑</button>` : ''}
      </div>
    <div class="subtabs-bar">
      <div class="stab-group">
        <button class="stab ${STAGE_TAB === 'work' ? 'active' : ''}" data-stab="work">
          工作台 ${isShort ? `<span class="stab-badge">${ShortShots.progress()}</span>` : isTrial ? `<span class="stab-badge">${PROJECT.screen_tests.book?.segments?PROJECT.screen_tests.book.segments+' 段稿':PROJECT.screen_tests.takes.filter(t=>t.status==='ready').length}</span>` : isBoard ? `<span class="stab-badge">${Storyboards.count()}</span>` : !isCharter && step.media.length ? `<span class="stab-badge">${step.media.length}</span>` : ''}
        </button>
        <button class="stab ${STAGE_TAB === 'qa' ? 'active' : ''}" data-stab="qa">
          质检门禁 ${audit ? `<span class="stab-badge ${audit.passed ? 'ok' : 'fail'}">${esc(audit.score)}</span>` : ''}
        </button>
      </div>
    </div>

    </div>
    <div class="zone-body">
      ${tabBody}
    <div class="guide-bar" ${(isBoard||isTrial||isShort)&&STAGE_TAB==='work'?'hidden':''}>
      <button class="guide-summary" id="btn-toggle-guide" aria-expanded="${GUIDE_OPEN}">
        <div class="guide-summary-left">
          <span class="guide-pill">本步目标</span>
          <span class="guide-goal-line">${esc(step.beginner_goal)}</span>
        </div>
        <span class="guide-toggle">${GUIDE_OPEN ? '收起指南 ▴' : '操作与避坑 ▾'}</span>
      </button>
      <div class="guide-details ${GUIDE_OPEN ? '' : 'hidden'}">
        <ol class="guide-steps">${step.how_to.map(x => `<li>${esc(x)}</li>`).join('')}</ol>
        <div class="guide-pitfall">避坑提醒：${esc(step.pitfall)}</div>
      </div>
    </div>

    </div>
    <div class="wizard-footer">
      <button class="btn btn-subtle" id="f-prev">${auxiliary ? '← 剧情分段' : idx ? '← 上一步' : '← 返回画布'}</button>
      <div class="wf-actions">
        <button class="btn btn-subtle" id="f-redo" ${readOnly || ((isCharter||isBoard||isShort) && STAGE_TAB==='work') ? 'hidden' : ''}>退回重做</button>
        <button class="btn btn-subtle" id="f-save" ${readOnly || ((isCharter||isBoard||isShort) && STAGE_TAB==='work') ? 'hidden' : ''}>保存</button>
        <button class="btn btn-primary" id="f-next">${auxiliary ? '返回段落试拍 →' : isCharter ? (readOnly?'查看剧本 →':'确认并进入剧本 →') : '前往剧情分段 →'}</button>
      </div>
    </div>
  `;

  main.querySelectorAll('[id]').forEach(field => {
    if (/^(f-|btn-|step-note|art-status)/.test(field.id)) {
      field.dataset.control=field.id; field.removeAttribute('id');
    }
  });
  const editKey = [ACTIVE_SLUG,step.id,STAGE_TAB].join('/');
  if (readOnly) main.querySelectorAll('textarea[id^="ed-"],[data-chk-idx]').forEach(f=>f.disabled=true);
  const edited = stageEdits.get(editKey) || new Map();
  main.querySelectorAll('textarea[id^="ed-"], [data-chk-idx]').forEach(field => {
    const check = field.type === 'checkbox';
    const key = field.id || field.dataset.control || field.dataset.chkIdx;
    const prop = check ? 'checked' : 'value';
    const original = field[prop];
    if (edited.has(key)) field[prop] = edited.get(key);
    if (check) field.closest('label').classList.toggle('done',field.checked);
    field.addEventListener('input',()=>{
      if (check) field.closest('label').classList.toggle('done',field.checked);
      if (field[prop] === original) edited.delete(key);
      else edited.set(key,field[prop]);
      if (edited.size) stageEdits.set(editKey,edited);
      else stageEdits.delete(editKey);
    });
  });

  function refreshCount(){
    const count=main.querySelector('[data-checked-count]');
    if(count) count.textContent=main.querySelectorAll('[data-chk-idx]:checked').length+' / '+step.checklist.length+' 已勾';
  }
  refreshCount();
  main.querySelectorAll('[data-chk-idx]').forEach(el=>el.addEventListener('change',refreshCount));
  // Wire events
  local('btn-toggle-guide').addEventListener('click', () => {
    GUIDE_OPEN = !GUIDE_OPEN;
    main.querySelector('.guide-details').classList.toggle('hidden', !GUIDE_OPEN);
    main.querySelector('.guide-toggle').textContent = GUIDE_OPEN ? '收起指南 ▴' : '操作与避坑 ▾';
    local('btn-toggle-guide').setAttribute('aria-expanded', String(GUIDE_OPEN));
  });

  main.querySelectorAll('[data-stab]').forEach(b => b.addEventListener('click', () => { stageTabs.set(tabKey,b.dataset.stab); renderStageMain(main,stepId); }));
  main.querySelectorAll('[data-copy-el]').forEach(b => b.addEventListener('click', async () => {
    const el = local(b.dataset.copyEl);
    if (!el) return;
    try { await navigator.clipboard.writeText(el.value); toast('已复制到剪贴板'); }
    catch (_) { el.select(); document.execCommand('copy'); toast('已复制'); }
  }));

  main.querySelectorAll('[data-swap-src]').forEach(b => b.addEventListener('click', () => {
    const vp = local('hero-player');
    if (!vp) return;
    vp.src = b.dataset.swapSrc;
    vp.play().catch(() => {});
  }));

  const imgsAndVids = step.media.filter(m => m.kind === 'image' || m.kind === 'video');
  main.querySelectorAll('[data-open-idx]').forEach(el => {
    el.addEventListener('click', e => {
      if (e.target.closest('[data-frame-path],[data-place]')) return;
      MODAL_LIST = imgsAndVids;
      MODAL_INDEX = Number(el.dataset.openIdx);
      renderLightbox();
      document.getElementById('item-modal').classList.remove('hidden');
    });
  });

  const auditBtn = local('btn-step-audit');
  if (auditBtn) {
    auditBtn.addEventListener('click', async () => {
      try {
        const res = await api(`/api/v5/projects/${ACTIVE_SLUG}/steps/${step.id}/audit`, 'POST');
        PROJECT = res.project; PROJECTS = res.projects; renderAll();
        toast(`质检完成：${res.audit.score}`);
      } catch (e) { toast(e.message, true); }
    });
  }

  local('btn-unlock-legacy')?.addEventListener('click',async()=>{
    const slug=ACTIVE_SLUG;
    try {
      const res=await api('/api/v5/projects/'+slug+'/steps/'+step.id,'POST',{locked:false,preserve_cursor:true});
      if(slug===ACTIVE_SLUG){PROJECT=res.project;PROJECTS=res.projects;renderAll();}
    } catch(e){toast(e.message,true);}
  });

  function collectWorkPayload(status, advance = false) {
    const p = { status, advance, preserve_cursor: !advance };
    if (STAGE_TAB === 'work') {
      if (isCharter && local('ed-art-prompt') && !st.locked) {
        const direction=local('ed-art-prompt').value.trim();
        if (direction!==PROJECT.art_direction.direction) p.art_direction={...PROJECT.art_direction,direction};
      }
      if (step.id === 'script_beats') {
        p.script_timeline = Shots.timeline();
        p.script_beats = JSON.parse(local('ed-script-json').value);
        p.dialogue_csv = local('ed-dialogue-csv').value;
        const ab = local('ed-action-beats-csv');
        if (ab) p.action_beats_csv = ab.value;
      } else if (step.id === 'animatic_layout') {
        p.shot_list_csv = local('ed-shots-csv').value;
      } else if (step.id === 'motion_and_sandbox') {
        const gs = local('ed-golden-slices');
        if (gs && gs.value.trim()) p.golden_slices = JSON.parse(gs.value);
      }
    }
    const qa=stageEdits.get(tabKey+'/qa');
    if (STAGE_TAB==='qa' || (advance && qa)) {
      p.checked=step.checklist.map((_,i)=>qa?.get(String(i)) ?? Boolean(st.checked?.[i]));
    }
    return p;
  }

  async function saveCurrent(status, advance, msg) {
    try {
      const slug = ACTIVE_SLUG;
      const payload = collectWorkPayload(status, advance);
      if (isShort) payload.plan_key=PROJECT.short_shots.key;
      const res = await api(`/api/v5/projects/${slug}/steps/${step.id}`, 'POST', payload);
      stageEdits.delete(editKey);
      if (payload.checked) stageEdits.delete(tabKey+'/qa');
      if (payload.script_timeline) Shots.saved(slug);
      if (slug !== ACTIVE_SLUG) return;
      PROJECT = res.project; PROJECTS = res.projects;
      renderAll();
      if(payload.art_direction)Shots.syncArt();
      if (advance && isCharter) return openManuscript();

      if (advance && idx + 1 < stages.length) openStep(stages[idx + 1].id);
      toast(msg);
    } catch (e) { toast(e.message, true); }
  }

  if (isShort) ShortShots.bind(main);
  if (isBoard && STAGE_TAB === 'work') Storyboards.bind(main);
  if (STAGE_TAB === 'work') Shots.bind(main,step);
  if (STAGE_TAB === 'work') References.bind(main);
  main.querySelector('[data-read-script]')?.addEventListener('click',openManuscript);
  main.querySelector('[data-save-art]')?.addEventListener('click',()=>saveCurrent(null,false,'已保存美学 Prompt'));
  local('f-prev').addEventListener('click', () => auxiliary ? openStep('segments') : idx ? openStep(stages[idx-1].id) : Pipeline.close());
  local('f-redo').addEventListener('click', () => saveCurrent('needs_redo', false, '已标记退回重做'));
  local('f-save').addEventListener('click', () => saveCurrent(STAGE_TAB==='qa'?null:st.status === 'pending' ? 'in_progress' : st.status, false, '已保存并刷新质检'));
  local('f-next').addEventListener('click', () => {
    if (auxiliary) return openStep('segment_trials');
    if (readOnly) return isCharter ? openManuscript() : openStep(stages[idx+1].id);
    if (step.id==='script_beats' && STAGE_TAB!=='work' && Shots.scriptDirty()) return openStep(step.id);
    if (STAGE_TAB!=='work' && stageEdits.has(tabKey+'/work')) return openStep(step.id);
    if (isCharter && !PROJECT.art_direction?.confirmed) {
      openStep(step.id); return toast('请先在画布上确认美术参考');
    }
    saveCurrent('approved', true, next ? `已进入第 ${next.step_no} 步` : '全片终审完成');
  });
}

/* ==================== LIGHTBOX ==================== */
function renderLightbox() {
  const it = MODAL_LIST[MODAL_INDEX];
  if (!it) return;
  const frame = Storyboards.link(it.rel_proj);
  const scene = frame && PROJECT.storyboard.scenes.find(s=>s.id===frame.scene);
  document.getElementById('modal-key').textContent = `${MODAL_INDEX + 1} / ${MODAL_LIST.length} · ${it.rel_proj}`;
  document.getElementById('modal-title').textContent = frame ? PROJECT.provenance.sources[it.rel_proj]?.title||prettyAssetName(it) : prettyAssetName(it);
  document.getElementById('modal-prev').disabled = MODAL_INDEX <= 0;
  document.getElementById('modal-next').disabled = MODAL_INDEX >= MODAL_LIST.length - 1;
  const media = document.getElementById('modal-media');
  media.innerHTML = it.kind === 'video'
    ? `<video controls autoplay loop src="/media/${esc(it.rel_root)}?t=${it.mtime}"></video>`
    : `<img src="/media/${esc(it.rel_root)}?t=${it.mtime}">`;
  document.getElementById('modal-meta').innerHTML = `
    ${frame?`<div class="sb-lightbox"><b>${esc(scene?.title||frame.title)}　${esc(scene?.timecode)}</b>
      <p>${esc(frame.excerpt||scene?.body)}</p>${frame.stale?'剧本已变化，请核对原文。':''}</div>`:''}
    <div><b>状态：</b>${pillHtml(it.state.status || 'pending_review')}</div>
    <div><b>文件：</b><code>${esc(it.name)}</code> · ${fmtBytes(it.size_bytes)}</div>
  `;
  document.getElementById('modal-note').value = it.state.note || '';
}

function closeLightbox() {
  const rel=MODAL_LIST[MODAL_INDEX]?.rel_proj;
  const frame=Storyboards.link(rel);
  document.getElementById('item-modal').classList.add('hidden');
  document.getElementById('modal-media').innerHTML = '';
  MODAL_INDEX = -1;
  if(frame&&SELECTED_STEP==='key_storyboard'){
    Object.assign(Storyboards.current(),{id:frame.scene,rel});
    Storyboards.refresh();
  }
}

/* ==================== LOAD & BOOTSTRAP ==================== */
function syncAddress() {
  const url = new URL(location.href);
  if(url.searchParams.get('panel')==='prompt')url.searchParams.delete('at');
  if(url.searchParams.get('panel')==='assets'){
    url.searchParams.delete('collection');
    url.searchParams.delete('fullscreen');
  }
  url.searchParams.delete('panel');
  url.searchParams.delete('inspect');
  url.searchParams.delete('pick');
  url.searchParams.delete('group');
  if (PROJECT) {
    url.searchParams.set('project',ACTIVE_SLUG);
    if (SELECTED_STEP && !document.getElementById('stage-shelf').hidden) url.searchParams.set('step',SELECTED_STEP);
    else url.searchParams.delete('step');
  } else {
    url.searchParams.delete('project'); url.searchParams.delete('step');
  }
  if(url.searchParams.get('step')==='script_beats')url.searchParams.set('view','shots');
  else url.searchParams.delete('view');
  url.searchParams.delete('scene');url.searchParams.delete('frame');url.searchParams.delete('take');
  url.searchParams.delete('clip');url.searchParams.delete('segment');url.searchParams.delete('profile');
  if(url.searchParams.get('step')==='short_shots')ShortShots.address(url);
  if(url.searchParams.get('step')==='key_storyboard')Storyboards.address(url);
  if(url.searchParams.get('step')==='character_bible')Shots.address(url);
  Sequences.address(url);
  history.replaceState(null,'',url);
}

function selectStep(id) {
  SELECTED_STEP=id;
  if (matchMedia('(max-width:960px)').matches) document.getElementById('studio-shell').classList.remove('rail-collapsed');
  document.querySelectorAll('[data-step-id]').forEach(el=>{
    const on=el.dataset.stepId===id;
    el.classList.toggle('active',on);
    el.setAttribute('aria-current', on?'step':'false');
  });
  syncAddress();
}

function openManuscript(scene) {
  if(!ACTIVE_SLUG)return;
  const url='/script.html?project='+encodeURIComponent(ACTIVE_SLUG)+(typeof scene==='string'?'#'+encodeURIComponent(scene):'');
  if(stageEdits.size||Sequences.dirty()||Shots.dirty()||ShortShots.dirty()||Pipeline.dirty())window.open(url,'_blank','noopener');
  else location.assign(url);
}

function openStep(id,work=true) {
  if (!PROJECT) return;
  if(!Sequences.canLeave())return;
  selectStep(id);
  Pipeline.focus(id,work);
}

function openFlow() { Pipeline.fit(); }

let loadSequence=0;
async function loadProject(slug,requestedStep) {
  const seq=++loadSequence;
  const res=await api('/api/v5/projects/'+encodeURIComponent(slug));
  if (seq!==loadSequence) return;
  PROJECTS=res.projects; PROJECT=res.project; ACTIVE_SLUG=slug;
  const explicit=allStages().some(s=>s.id===requestedStep);
  SELECTED_STEP=explicit ? requestedStep : null;
  Sequences.restore(slug,SELECTED_STEP);
  if(SELECTED_STEP==='short_shots')ShortShots.restore(new URL(location.href));
  if(SELECTED_STEP==='key_storyboard')Storyboards.restore(new URL(location.href));
  renderAll(true);
}

function renderAll(initial=false) {
  renderTopbar();
  renderStepperRail();
  const empty=document.getElementById('stage-main');
  empty.classList.toggle('hidden',!!PROJECT);
  document.getElementById('flow').classList.toggle('hidden',!PROJECT);
  if (PROJECT) { Pipeline.render(initial); syncTrash(); }
  else renderStageMain(empty,null);
  syncAddress();
  if (!document.getElementById('ops-drawer').classList.contains('hidden')) renderDrawer();
}

async function bootstrap() {
  const res = await api('/api/v5/projects');
  PROJECTS = res.projects; DELETED_PROJECTS=res.deleted_projects||[];
  const query = new URLSearchParams(location.search);
  const requested = PROJECTS.find(p=>p.slug===query.get('project'));
  if(requested && query.get('step')==='script_beats' && query.get('view')!=='shots') {
    location.replace('/script.html?project='+encodeURIComponent(requested.slug));return;
  }
  if (PROJECTS.length > 0) await loadProject((requested || PROJECTS[0]).slug, query.get('step'));
  else renderAll();
  if(requested&&query.get('step')==='character_bible')Shots.openTrial(query.get('scene'),query.get('take'),query.get('segment'),query.get('profile'));
  if (PROJECT && query.get('panel')==='assets') Library.open('',null,null,requested?query.getAll('pick'):[],false,{
    collection:query.get('collection'),full:query.get('fullscreen')==='1'
  });
  if (requested && query.get('inspect')) Sources.asset(query.get('inspect'));
  if (requested && query.get('group')) Pipeline.locateGroup(query.get('group'));
  if (requested && ['art-archive','art-archive-03'].includes(query.get('panel'))) Pipeline.artArchive(query.get('panel')==='art-archive-03');

  document.getElementById('btn-toggle-rail').addEventListener('click', () => {
    document.getElementById('studio-shell').classList.toggle('rail-collapsed');
  });
  document.getElementById('project-select').addEventListener('change', async e => {
    if (e.target.value) await loadProject(e.target.value);
  });
  document.getElementById('btn-new-project').addEventListener('click', openNewProjectModal);
  document.getElementById('btn-manage-project').addEventListener('click', () => projectDialog(false));
  if(query.get('panel')==='trash')openDrawer();
  if(requested && query.get('panel')==='prompt' && PROJECT.art_direction?.confirmed){
    if(SELECTED_STEP!=='project_charter')openStep('project_charter');
    References.readBrief(document.getElementById('ed-art-prompt'),query.get('at'));
  }

  document.getElementById('btn-audit-all').addEventListener('click', async () => {
    if (!ACTIVE_SLUG) return;
    try {
      const res = await api(`/api/v5/projects/${ACTIVE_SLUG}/audit-all`, 'POST');
      PROJECT = res.project; PROJECTS = res.projects; renderAll();
      toast('已完成全部阶段质检');
    } catch (e) { toast(e.message, true); }
  });

  document.getElementById('btn-toggle-drawer').addEventListener('click', () => openDrawer());
  document.getElementById('btn-close-drawer').addEventListener('click', closeDrawer);
  document.getElementById('drawer-backdrop').addEventListener('click', closeDrawer);
  document.querySelectorAll('.dtab').forEach(b => b.addEventListener('click', () => openDrawer(b.dataset.tab)));

  document.getElementById('modal-close').addEventListener('click', closeLightbox);
  document.getElementById('item-modal').addEventListener('click', e => { if (e.target.id === 'item-modal') closeLightbox(); });
  document.getElementById('modal-prev').addEventListener('click', () => { if (MODAL_INDEX > 0) { MODAL_INDEX--; renderLightbox(); } });
  document.getElementById('modal-next').addEventListener('click', () => { if (MODAL_INDEX < MODAL_LIST.length - 1) { MODAL_INDEX++; renderLightbox(); } });
  document.addEventListener('keydown', e => {
    if (MODAL_INDEX < 0 || e.target.tagName === 'TEXTAREA' || e.target.tagName === 'INPUT') return;
    if (e.key === 'Escape') closeLightbox();
    if (e.key === 'ArrowLeft' && MODAL_INDEX > 0) { MODAL_INDEX--; renderLightbox(); }
    if (e.key === 'ArrowRight' && MODAL_INDEX < MODAL_LIST.length - 1) { MODAL_INDEX++; renderLightbox(); }
  });

  document.querySelectorAll('[data-item-action]').forEach(b => {
    b.addEventListener('click', async () => {
      const it = MODAL_LIST[MODAL_INDEX];
      if (!it || !ACTIVE_SLUG) return;
      try {
        const res = await api(`/api/v5/projects/${ACTIVE_SLUG}/items/review`, 'POST', {
          rel_proj: it.rel_proj,
          status: b.dataset.itemAction,
          note: document.getElementById('modal-note').value,
        });
        PROJECT = res.project; PROJECTS = res.projects;
        const index=new Map(Library.media().map(m=>[m.rel_proj,m]));
        MODAL_LIST = MODAL_LIST.map(m=>index.get(m.rel_proj)||m);
        renderLightbox(); renderAll();
        toast(`已标记为：${STATUS_LABEL[b.dataset.itemAction]}`);
      } catch (e) { toast(e.message, true); }
    });
  });

  document.getElementById('modal-discard').addEventListener('click', async () => {
    const it = MODAL_LIST[MODAL_INDEX];
    if (!it || !ACTIVE_SLUG) return;
    if (!confirm(`确定将「${prettyAssetName(it)}」移入回收站吗？`)) return;
    try {
      const res = await api(`/api/v5/projects/${ACTIVE_SLUG}/items/discard`, 'POST', {
        rel_proj: it.rel_proj,
        reason: document.getElementById('modal-note').value || '导演复查丢弃',
      });
      PROJECT = res.project; PROJECTS = res.projects;
      closeLightbox(); renderAll(); openDrawer('files');
      toast('已移入回收站，随时可恢复');
    } catch (e) { toast(e.message, true); }
  });
}

window.addEventListener('pageshow',e=>{
  if(e.persisted&&!stageEdits.size&&!Sequences.dirty()&&!Shots.dirty()&&!ShortShots.dirty()&&!Pipeline.dirty()) location.reload();
});
window.addEventListener('beforeunload',e=>{
  if (stageEdits.size || Sequences.dirty()||Shots.dirty() || ShortShots.dirty() || Pipeline.dirty()) {
    e.preventDefault();
    e.returnValue = true;
  }
});

bootstrap().catch(err => {
  document.getElementById('flow').classList.add('hidden');
  document.getElementById('stage-main').classList.remove('hidden');
  document.getElementById('stage-main').innerHTML = `<div class="card">连接工作台失败：${esc(err.message)}</div>`;
});
