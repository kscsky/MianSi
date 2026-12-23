/* MianSi v3 — HTML-as-Video Learning Platform Engine */
(function () {
  const D = window.MIANSI_DATA || [];
  const TRACKS = window.MIANSI_TRACKS || [];
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const rich = s => esc(s).replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  const fmt = sec => {
    sec = Math.max(0, Math.floor(sec || 0));
    return Math.floor(sec / 60) + ':' + String(sec % 60).padStart(2, '0');
  };

  // Persistent state
  let state = { done: [], stars: [], lastId: D[0]?.id || '', speed: 1, auto: true };
  try {
    const saved = JSON.parse(localStorage.getItem('miansi-v3') || '{}');
    state = { ...state, ...saved };
  } catch {}
  const save = () => { try { localStorage.setItem('miansi-v3', JSON.stringify(state)); } catch {} };

  // Catalog filter state
  let activeTrack = 'ALL', onlyStar = false, onlyTodo = false, query = '';

  // Player state
  let curIdx = 0, sceneIdx = 0, diagOpt = 0, examMode = false, examRevealed = true;
  let rate = state.speed || 1, muted = false, toyStep = 0;
  const audio = new Audio();
  let useSynthFallback = false, fallbackTimer = null, fallbackStart = 0, fallbackElapsed = 0, fallbackDur = 120;
  let renderedKey = '';

  const SCENE_META = [
    { key: 'intuition', label: '① 感性直觉', tag: '先用例子秒懂' },
    { key: 'theory',    label: '② 理性原理', tag: '公式与底层机制' },
    { key: 'diagram',   label: '③ 核心图解', tag: '交互式原理动画' },
    { key: 'code',      label: '④ 代码演示', tag: '真实 Python 运行' },
    { key: 'answer',    label: '⑤ 面试主答', tag: '口述 + 代码锚点' },
    { key: 'follow1',   label: '⑥ 追问一',   tag: '深度机制追问' },
    { key: 'follow2',   label: '⑦ 追问二',   tag: '边界与故障追问' },
  ];

  /* ===== Syntax highlighter (Python / SQL / Go / JS friendly) ===== */
  function hlCode(line) {
    const re = /(#.*$|"[^"]*"|'[^']*'|\b(?:def|class|return|if|elif|else|for|while|in|not|and|or|from|import|as|try|except|raise|True|False|None|async|await|assert|lambda|with|break|continue|pass|SELECT|FROM|WHERE|CREATE|INDEX|USING|LIMIT|ORDER|BY|INSERT|INTO|VALUES)\b|\b(?:print|len|sum|max|min|round|sorted|range|enumerate|zip|dict|list|set|int|str|float|type|isinstance|abs|exp|log|sqrt|cos|sin|ceil)\b|\b\d+(?:\.\d+)?\b)|([^"'\w\d#]+|\w+|.)/gm;
    return [...String(line).matchAll(re)].map(m => {
      if (!m[1]) return esc(m[0]);
      const t = m[1];
      if (t.startsWith('#')) return `<span class="tk-cmt">${esc(t)}</span>`;
      if (t.startsWith('"') || t.startsWith("'")) return `<span class="tk-str">${esc(t)}</span>`;
      if (/^\d/.test(t)) return `<span class="tk-num">${esc(t)}</span>`;
      if (/^(print|len|sum|max|min|round|sorted|range|enumerate|zip|dict|list|set|int|str|float|type|isinstance|abs|exp|log|sqrt|cos|sin|ceil)$/.test(t))
        return `<span class="tk-fn">${esc(t)}</span>`;
      return `<span class="tk-kw">${esc(t)}</span>`;
    }).join('');
  }

  /* ===== Catalog Rendering ===== */
  function renderCatalog() {
    const doneSet = new Set(state.done);
    const starSet = new Set(state.stars);
    const pct = D.length ? Math.round((doneSet.size / D.length) * 100) : 0;
    $('hero-prog-text').textContent = `已学 ${doneSet.size} / ${D.length} 章 (${pct}%)`;
    $('hero-prog-fill').style.width = pct + '%';

    // Track tabs
    const counts = { ALL: D.length };
    D.forEach(c => counts[c.track] = (counts[c.track] || 0) + 1);
    $('track-tabs').innerHTML = [{ name: 'ALL', label: '全部' }, ...TRACKS.map(t => ({ name: t.name, label: t.short || t.name }))]
      .map(t => `<button class="track-tab ${activeTrack === t.name ? 'on' : ''}" data-track="${esc(t.name)}">${esc(t.label)}<span>${counts[t.name] || 0}</span></button>`).join('');

    const q = query.trim().toLowerCase();
    const list = D.filter(c => {
      if (activeTrack !== 'ALL' && c.track !== activeTrack) return false;
      if (onlyStar && !starSet.has(c.id)) return false;
      if (onlyTodo && doneSet.has(c.id)) return false;
      if (q) {
        const hay = `${c.id} ${c.title} ${c.question} ${c.track} ${(c.tags || []).join(' ')} ${c.intuition?.headline || ''}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    $('cat-grid').innerHTML = list.map(c => {
      const isDone = doneSet.has(c.id);
      const isStar = starSet.has(c.id);
      return `<div class="card" role="button" tabindex="0" data-open="${c.id}">
        <div class="card-top">
          <span class="card-id">${c.id}</span>
          <span class="card-dur">${c.duration ? fmt(c.duration) : '图解'}</span>
        </div>
        <div class="card-title">${esc(c.title)}</div>
        <div class="card-hook">${esc(c.intuition?.headline || c.question)}</div>
        <div class="card-track">${esc(c.track)}</div>
        <div class="card-tags">${(c.tags || []).slice(0, 3).map(t => `<span>${esc(t)}</span>`).join('')}</div>
        <button class="card-star-btn ${isStar ? 'on' : ''}" title="待复习" data-star="${c.id}">${isStar ? '★' : '☆'}</button>
        <button class="card-seen ${isDone ? 'done' : ''}" title="标记已学" data-done="${c.id}">✓</button>
      </div>`;
    }).join('') || `<div style="grid-column:1/-1;text-align:center;color:#93a0bf;padding:48px 0">没有找到匹配章节，试试换个关键词。</div>`;
  }

  /* ===== Hero Mini ReAct Toy ===== */
  const TOY_DATA = [
    { name: '1. 用户提问', sub: 'Thought', line: 0, msg: '识别到查询报错 E401，还缺日志证据' },
    { name: '2. 提议工具', sub: 'Action',  line: 1, msg: '模型提议查最近 10 分钟脱敏日志' },
    { name: '3. 权限核验', sub: 'Guard',   line: 2, msg: '服务端注入租户身份，绝不采信模型字段' },
    { name: '4. 停止决策', sub: 'Observe', line: 3, msg: '拿到明确证据或达 3 轮上限即停止' },
  ];
  const TOY_LINES = [
    'state = {"q": "E401 报错", "budget": 3}',
    'act = llm_propose(state)  # search_logs',
    'if guard(act, auth.tenant): obs = run(act)',
    'if has_evidence(obs) or budget == 0: break',
  ];
  function renderToy() {
    $('toy-steps').innerHTML = TOY_DATA.map((d, i) => `<div class="toy-node ${i === toyStep ? 'on' : ''}">${d.name}<small>${d.sub}</small></div>`).join('');
    $('toy-code').innerHTML = TOY_LINES.map((l, i) => `<div class="${i === toyStep ? 'hl' : ''}">${hlCode(l)}</div>`).join('');
    $('toy-msg').textContent = TOY_DATA[toyStep].msg;
  }

  /* ===== Timeline Helpers ===== */
  function curChap() { return D[curIdx]; }
  function totalDur(ch = curChap()) { return ch.duration || (ch.timeline?.length ? ch.timeline[ch.timeline.length - 1].end : 120); }
  function curTime() { return useSynthFallback ? fallbackElapsed : (audio.currentTime || 0); }
  function isPlaying() { return useSynthFallback ? !!fallbackTimer : !audio.paused; }

  function sceneStart(ch, idx) {
    const sc = ch.scene_times?.[idx];
    return sc ? sc.start : (idx / 7) * totalDur(ch);
  }
  function findSceneByTime(ch, t) {
    const st = ch.scene_times;
    if (!st || !st.length) return Math.min(6, Math.floor((t / Math.max(1, totalDur(ch))) * 7));
    let idx = 0;
    for (let i = 0; i < st.length; i++) if (t + 0.05 >= st[i].start) idx = i;
    return idx;
  }
  function findCue(ch, t) {
    const tl = ch.timeline || [];
    for (let i = tl.length - 1; i >= 0; i--) {
      if (t + 0.04 >= tl[i].start) return tl[i];
    }
    return tl[0] || { text: ch.intuition?.speech || '', scene: 0, step: 0 };
  }

  /* ===== Render Active Scene Stage ===== */
  function renderSceneStage(ch, sIdx, cue) {
    const meta = SCENE_META[sIdx];
    const key = `${ch.id}:${sIdx}:${diagOpt}:${examMode}:${examRevealed}`;
    const body = $('scene-body');

    $('scene-num').textContent = sIdx + 1;
    $('scene-tag').textContent = meta.tag;
    const heads = [
      ch.intuition.headline,
      ch.theory.headline,
      `${ch.title} · 原理动画`,
      ch.code_demo.title,
      ch.answer.headline,
      ch.follow1.q,
      ch.follow2.q,
    ];
    $('scene-title').textContent = (examMode && sIdx >= 4 && !examRevealed) ? '模拟面试 · 先自己口述回答' : heads[sIdx];

    if (renderedKey === key && sIdx !== 3 && sIdx !== 1 && sIdx !== 4) return;
    renderedKey = key;

    // Mock Interview Mask
    if (examMode && sIdx >= 4 && !examRevealed) {
      const qText = sIdx === 4 ? ch.question : sIdx === 5 ? ch.follow1.q : ch.follow2.q;
      body.innerHTML = `<div class="exam-mask">
        <span class="poster-kicker">${meta.label} · 脱稿自测</span>
        <h3>${esc(qText)}</h3>
        <p>先用自己的话讲出：<strong>感性例子 → 底层原理 → 核心代码 → 边界兜底</strong></p>
        <button class="poster-go" id="reveal-btn">揭晓参考答法与代码</button>
      </div>`;
      $('reveal-btn').onclick = () => { examRevealed = true; renderedKey = ''; renderSceneStage(ch, sIdx, cue); playNow(); };
      return;
    }

    if (sIdx === 0) {
      body.innerHTML = `<div class="intuition-grid">
        <div class="bubble-card">
          <span class="interviewer-row">面试官提问</span>
          <h3 class="question-big">${esc(ch.question)}</h3>
          <div class="analogy-box"><strong>感性类比 · 一秒看懂：</strong>${esc(ch.intuition.analogy)}</div>
        </div>
        <div class="mini-card">
          <div class="contrast-pill feel">
            <b>感性视角（先抓直觉）</b>
            <p>${esc(ch.intuition.headline)}</p>
          </div>
          <div class="contrast-pill logic">
            <b>理性视角（马上深入）</b>
            <p>${esc(ch.theory.headline)}</p>
          </div>
          <div style="font:600 12px var(--mono);color:var(--dim);text-align:right">标签：${(ch.tags || []).join(' · ')} ${ch.nowcoder ? '｜ ' + esc(ch.nowcoder) : ''}</div>
        </div>
      </div>`;
    } else if (sIdx === 1) {
      const activePt = cue && cue.scene === 1 ? Math.min(ch.theory.points.length - 1, cue.step || 0) : 0;
      body.innerHTML = `<div class="theory-wrap">
        <div>
          ${ch.theory.formula ? `<div class="formula-banner">${esc(ch.theory.formula)}</div>` : ''}
          <div class="theory-list">
            ${ch.theory.points.map((pt, i) => `<div class="theory-item ${i === activePt ? 'active' : i > activePt ? 'dim' : ''}"><b>0${i + 1}</b><div>${esc(pt)}</div></div>`).join('')}
          </div>
        </div>
        <div class="diagram-box" style="padding:10px">${window.MianSiDiagrams.render(ch.diagram, diagOpt, ch)}</div>
      </div>`;
    } else if (sIdx === 2) {
      const opts = ch.diagram_opts || ['视图一', '视图二', '视图三'];
      body.innerHTML = `<div class="diagram-stage">
        <div class="diagram-box">${window.MianSiDiagrams.render(ch.diagram, diagOpt, ch)}</div>
        <div class="diagram-opts">${opts.map((o, i) => `<button class="${i === diagOpt ? 'sel' : ''}" data-dopt="${i}">${esc(o)}</button>`).join('')}</div>
      </div>`;
      body.querySelectorAll('[data-dopt]').forEach(b => b.onclick = () => { diagOpt = +b.dataset.dopt; renderedKey = ''; renderSceneStage(ch, sIdx, cue); });
    } else if (sIdx === 3) {
      const cd = ch.code_demo;
      const lines = cd.code.split('\n');
      const stepIdx = cue && cue.scene === 3 ? Math.max(0, Math.min(3, cue.step || 0)) : 0;
      const st = cd.steps[stepIdx];
      body.innerHTML = `<div class="code-stage">
        <div class="ide-card">
          <div class="ide-bar">
            <div class="ide-dots"><i></i><i></i><i></i><span style="margin-left:8px">${esc(cd.title)} · Python 3</span></div>
            <button class="ide-copy" id="copy-demo">复制代码</button>
          </div>
          <div class="ide-body">
            ${lines.map((l, i) => {
              const ln = i + 1;
              const cls = ln >= st[0] && ln <= st[1] ? 'lit' : ln > st[1] ? 'future' : '';
              return `<div class="code-line ${cls}"><em>${String(ln).padStart(2, '0')}</em>${hlCode(l) || ' '}</div>`;
            }).join('')}
          </div>
        </div>
        <div class="snap-panel">
          <div class="snap-head"><span>变量执行快照</span><small>构建时真实运行</small></div>
          ${cd.steps.map((s, i) => {
            const cls = i === stepIdx ? 'active' : i < stepIdx ? 'past' : 'waiting';
            return `<div class="snap-card ${cls}" data-cstep="${i}">
              <div class="s-label"><span>0${i + 1} · ${esc(s[2])}</span><code>${esc(s[3])}</code></div>
              <div class="s-val">${esc(ch.snap_values?.[i] ?? '—')}</div>
            </div>`;
          }).join('')}
        </div>
      </div>`;
      $('copy-demo').onclick = () => copyText(cd.code, $('copy-demo'));
      body.querySelectorAll('[data-cstep]').forEach(el => el.onclick = () => {
        const idx = +el.dataset.cstep;
        const target = (ch.timeline || []).find(t => t.scene === 3 && t.step === idx);
        if (target) seekTo(target.start + 0.05);
      });
    } else if (sIdx === 4) {
      const activePt = cue && cue.scene === 4 ? Math.min(ch.answer.points.length - 1, cue.step || 0) : 0;
      body.innerHTML = `<div class="oral-grid">
        <div class="oral-card">
          <div class="oral-q"><span>面试主答</span>${esc(ch.question)}</div>
          ${ch.answer.points.map((p, i) => `<div class="oral-point ${i === activePt ? 'active' : ''}"><b>0${i + 1}</b><div>${rich(p)}</div></div>`).join('')}
          <div class="oral-prose">${rich(ch.answer.speech)}</div>
        </div>
        <div class="ide-card">
          <div class="ide-bar">
            <div class="ide-dots"><i></i><i></i><i></i><span style="margin-left:8px">配套代码锚点（边说边画）</span></div>
            <button class="ide-copy" id="copy-ans">复制</button>
          </div>
          <div class="ide-body">
            ${ch.answer.code.split('\n').map((l, i) => `<div class="code-line anchor"><em>${String(i + 1).padStart(2, '0')}</em>${hlCode(l) || ' '}</div>`).join('')}
          </div>
        </div>
      </div>`;
      $('copy-ans').onclick = () => copyText(ch.answer.code, $('copy-ans'));
    } else {
      const f = sIdx === 5 ? ch.follow1 : ch.follow2;
      const badge = sIdx === 5 ? '追问一' : '追问二';
      body.innerHTML = `<div class="oral-grid">
        <div class="oral-card">
          <div class="oral-q"><span>${badge}</span>${esc(f.q)}</div>
          <div class="oral-prose" style="font-size:15.5px">${rich(f.a)}</div>
        </div>
        <div class="ide-card">
          <div class="ide-bar">
            <div class="ide-dots"><i></i><i></i><i></i><span style="margin-left:8px">${badge} · 关键代码 / 边界</span></div>
            <button class="ide-copy" id="copy-fu">复制</button>
          </div>
          <div class="ide-body">
            ${(f.code || '# 结合业务边界与验证指标口述').split('\n').map((l, i) => `<div class="code-line anchor"><em>${String(i + 1).padStart(2, '0')}</em>${hlCode(l) || ' '}</div>`).join('')}
          </div>
        </div>
      </div>`;
      $('copy-fu').onclick = () => copyText(f.code || '', $('copy-fu'));
    }
  }

  function highlightSubtitle(text) {
    if (!text) return '';
    const m = text.match(/(.{0,10})([，。；！？、]?)(.+)/);
    if (text.length <= 28) return `<mark>${esc(text)}</mark>`;
    const parts = text.split(/([，。；！？])/).filter(Boolean);
    let out = '', done = false;
    for (let i = 0; i < parts.length; i++) {
      const p = parts[i];
      if (!done && p.length >= 6 && !/^[，。；！？]$/.test(p)) {
        out += `<mark>${esc(p)}</mark>`;
        done = true;
      } else {
        out += esc(p);
      }
    }
    return out;
  }

  function copyText(txt, btn) {
    navigator.clipboard?.writeText(txt).then(() => {
      const old = btn.textContent; btn.textContent = '已复制 ✓'; setTimeout(() => btn.textContent = old, 1200);
    }).catch(() => {});
  }

  function updateFrame() {
    const ch = curChap();
    if (!ch) return;
    const dur = totalDur(ch);
    const t = Math.min(dur, curTime());
    $('seek').value = dur ? (t / dur) * 1000 : 0;
    $('clock').textContent = `${fmt(t)} / ${fmt(dur)}`;
    const cue = findCue(ch, t);
    const ns = findSceneByTime(ch, t);
    if (ns !== sceneIdx) {
      sceneIdx = ns;
      if (examMode && sceneIdx >= 4) { examRevealed = false; pauseNow(); }
    }
    document.querySelectorAll('#scene-pills button').forEach((b, i) => b.classList.toggle('on', i === sceneIdx));
    $('subtitle').innerHTML = (examMode && sceneIdx >= 4 && !examRevealed) ? '先思考你的回答，再点上方揭晓参考答法。' : highlightSubtitle(cue.text);
    renderSceneStage(ch, sceneIdx, cue);
  }

  function playNow() {
    $('poster').classList.add('hide');
    document.body.classList.remove('paused');
    if (useSynthFallback) {
      clearInterval(fallbackTimer);
      fallbackStart = performance.now() - fallbackElapsed * 1000 / rate;
      fallbackTimer = setInterval(() => {
        fallbackElapsed = ((performance.now() - fallbackStart) / 1000) * rate;
        if (fallbackElapsed >= totalDur()) { fallbackElapsed = totalDur(); onChapterEnd(); }
        updateFrame();
      }, 150);
    } else {
      audio.playbackRate = rate;
      audio.muted = muted;
      audio.play().catch(() => {
        // graceful fallback if audio file missing
        useSynthFallback = true;
        fallbackDur = totalDur();
        playNow();
      });
    }
    $('play-btn').textContent = 'Ⅱ 暂停';
  }

  function pauseNow() {
    document.body.classList.add('paused');
    if (useSynthFallback) { clearInterval(fallbackTimer); fallbackTimer = null; }
    else audio.pause();
    $('play-btn').textContent = '▶ 播放';
  }

  function seekTo(sec) {
    const ch = curChap();
    sec = Math.max(0, Math.min(totalDur(ch) - 0.05, sec));
    if (useSynthFallback) fallbackElapsed = sec;
    else audio.currentTime = sec;
    renderedKey = '';
    updateFrame();
  }

  function onChapterEnd() {
    const ch = curChap();
    if (!state.done.includes(ch.id)) { state.done.push(ch.id); save(); }
    pauseNow();
    if (state.auto && curIdx < D.length - 1) openChapter(D[curIdx + 1].id, true);
  }

  function openChapter(id, autoPlay = false) {
    const idx = D.findIndex(c => c.id === id);
    if (idx < 0) return;
    curIdx = idx; sceneIdx = 0; diagOpt = 0; renderedKey = ''; examRevealed = !examMode;
    const ch = D[idx];
    state.lastId = ch.id; save();

    $('catalog-view').hidden = true;
    $('player-view').hidden = false;
    $('hud-badge').textContent = `${ch.id} · ${idx + 1} / ${D.length}`;
    $('hud-track').textContent = ch.track;
    $('hud-star').textContent = state.stars.includes(ch.id) ? '★ 已标复习' : '☆ 待复习';
    $('poster-kicker').textContent = `${ch.id} · ${ch.track} · 第 ${idx + 1} / ${D.length} 章`;
    $('poster-title').textContent = ch.title;
    $('poster-q').textContent = ch.question;
    $('poster-meta').textContent = `感性类比 + 理性公式 + 真实代码 + 带代码主答 + 2轮追问 · 时长 ${fmt(totalDur(ch))}`;
    $('poster').classList.toggle('hide', autoPlay);

    // Scene pills & seek ticks
    $('scene-pills').innerHTML = SCENE_META.map((m, i) => `<button data-sc="${i}" class="${i === 0 ? 'on' : ''}">${m.label}</button>`).join('');
    $('scene-pills').querySelectorAll('button').forEach(b => b.onclick = () => {
      const i = +b.dataset.sc;
      $('poster').classList.add('hide');
      if (examMode && i >= 4) examRevealed = false;
      seekTo(sceneStart(ch, i) + 0.05);
    });
    const dur = totalDur(ch);
    $('seek-ticks').innerHTML = (ch.scene_times || []).map(s => `<i style="left:${(s.start / Math.max(1, dur)) * 100}%"></i>`).join('');

    // Reset audio
    pauseNow();
    fallbackElapsed = 0;
    if (ch.audio) {
      useSynthFallback = false;
      audio.src = ch.audio;
      audio.load();
    } else {
      useSynthFallback = true;
      fallbackDur = dur;
    }
    updateFrame();
    history.replaceState(null, '', '#' + ch.id);
    if (autoPlay) playNow();
  }

  function backToCatalog() {
    pauseNow();
    $('player-view').hidden = true;
    $('catalog-view').hidden = false;
    renderCatalog();
    history.replaceState(null, '', '#');
  }

  function openNotes() {
    const ch = curChap();
    pauseNow();
    $('notes-title').textContent = `${ch.id} · ${ch.title} — 完整讲义`;
    $('notes-body').innerHTML = `
      <h3>① 感性直觉</h3><p><b>${esc(ch.intuition.headline)}</b></p><p>${esc(ch.intuition.analogy)}</p>
      <h3>② 理性原理</h3><p><b>${esc(ch.theory.headline)}</b></p>${ch.theory.formula ? `<pre>${esc(ch.theory.formula)}</pre>` : ''}
      <ul>${ch.theory.points.map(p => `<li>${esc(p)}</li>`).join('')}</ul>
      <h3>④ 可运行 Python 示例（${esc(ch.code_demo.title)}）</h3><pre>${esc(ch.code_demo.code)}</pre>
      <p>运行快照：<code>${ch.code_demo.steps.map((s, i) => `${s[2]}=${ch.snap_values?.[i]}`).join(' | ')}</code></p>
      <h3>⑤ 面试主答（口述 + 代码）</h3><p>${esc(ch.answer.speech)}</p><pre>${esc(ch.answer.code)}</pre>
      <h3>⑥ 追问一：${esc(ch.follow1.q)}</h3><p>${esc(ch.follow1.a)}</p>${ch.follow1.code ? `<pre>${esc(ch.follow1.code)}</pre>` : ''}
      <h3>⑦ 追问二：${esc(ch.follow2.q)}</h3><p>${esc(ch.follow2.a)}</p>${ch.follow2.code ? `<pre>${esc(ch.follow2.code)}</pre>` : ''}
    `;
    $('notes-modal').showModal();
  }

  /* ===== Ctrl+K Command Palette ===== */
  function openCmdK() {
    $('cmdk-modal').showModal();
    $('cmdk-input').value = '';
    renderCmdK('');
    setTimeout(() => $('cmdk-input').focus(), 20);
  }
  function renderCmdK(val) {
    const q = val.trim().toLowerCase();
    const hits = D.filter(c => !q || `${c.id} ${c.title} ${c.track} ${c.question} ${(c.tags || []).join(' ')}`.toLowerCase().includes(q)).slice(0, 24);
    $('cmdk-list').innerHTML = hits.map(c => `<button class="cmdk-item" data-pick="${c.id}"><b>${c.id}</b><span>${esc(c.title)}<br><small>${esc(c.intuition?.headline || '')}</small></span><small>${esc(c.track)}</small></button>`).join('');
    $('cmdk-list').querySelectorAll('[data-pick]').forEach(b => b.onclick = () => { $('cmdk-modal').close(); openChapter(b.dataset.pick, false); });
  }

  /* ===== Event Wiring ===== */
  audio.addEventListener('timeupdate', updateFrame);
  audio.addEventListener('ended', onChapterEnd);

  $('track-tabs').onclick = e => { const b = e.target.closest('[data-track]'); if (!b) return; activeTrack = b.dataset.track; renderCatalog(); };
  $('search-input').oninput = e => { query = e.target.value; renderCatalog(); };
  $('filter-star').onclick = () => { onlyStar = !onlyStar; $('filter-star').classList.toggle('on', onlyStar); renderCatalog(); };
  $('filter-todo').onclick = () => { onlyTodo = !onlyTodo; $('filter-todo').classList.toggle('on', onlyTodo); renderCatalog(); };
  $('cat-grid').onclick = e => {
    const st = e.target.closest('[data-star]');
    if (st) { e.stopPropagation(); const id = st.dataset.star; state.stars = state.stars.includes(id) ? state.stars.filter(x => x !== id) : [...state.stars, id]; save(); renderCatalog(); return; }
    const dn = e.target.closest('[data-done]');
    if (dn) { e.stopPropagation(); const id = dn.dataset.done; state.done = state.done.includes(id) ? state.done.filter(x => x !== id) : [...state.done, id]; save(); renderCatalog(); return; }
    const card = e.target.closest('[data-open]');
    if (card) openChapter(card.dataset.open, false);
  };

  $('btn-start-learn').onclick = () => openChapter(state.lastId || D[0].id, false);
  $('btn-random').onclick = () => openChapter(D[Math.floor(Math.random() * D.length)].id, false);
  $('btn-cmdk').onclick = openCmdK;
  $('cmdk-input').oninput = e => renderCmdK(e.target.value);
  $('cmdk-close').onclick = () => $('cmdk-modal').close();

  $('toy-next').onclick = () => { toyStep = (toyStep + 1) % TOY_DATA.length; renderToy(); };
  $('toy-reset').onclick = () => { toyStep = 0; renderToy(); };

  $('poster-go').onclick = () => playNow();
  $('poster-back').onclick = backToCatalog;
  $('hud-back').onclick = backToCatalog;
  $('hud-notes').onclick = openNotes;
  $('notes-close').onclick = () => $('notes-modal').close();
  $('hud-dl').onclick = () => {
    const ch = curChap();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([`# ${ch.id} ${ch.title}\n${ch.code_demo.code}\n`], { type: 'text/plain;charset=utf-8' }));
    a.download = `${ch.id}.py`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  };
  $('hud-star').onclick = () => {
    const id = curChap().id;
    state.stars = state.stars.includes(id) ? state.stars.filter(x => x !== id) : [...state.stars, id];
    save(); $('hud-star').textContent = state.stars.includes(id) ? '★ 已标复习' : '☆ 待复习';
  };
  $('hud-exam').onclick = () => {
    examMode = !examMode; examRevealed = !examMode;
    $('hud-exam').classList.toggle('active', examMode);
    $('hud-exam').textContent = examMode ? '模拟面试: 开' : '模拟面试';
    renderedKey = ''; updateFrame();
  };

  let toastTimer = null;
  function flashToast(label) {
    let el = $('play-toast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'play-toast';
      $('stage').appendChild(el);
    }
    el.textContent = label;
    el.classList.remove('show');
    void el.offsetWidth;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 560);
  }
  function togglePlay(showToast = false) {
    if (isPlaying()) { pauseNow(); if (showToast) flashToast('Ⅱ 暂停'); }
    else { playNow(); if (showToast) flashToast('▶ 播放'); }
  }

  $('play-btn').onclick = () => togglePlay(false);
  $('stage').addEventListener('dblclick', e => {
    if ($('player-view').hidden || $('notes-modal').open || $('cmdk-modal').open) return;
    if (e.target.closest('button, a, input, select, .ide-copy, .snap-card, .diagram-opts, .hud-left, .hud-right')) return;
    if (examMode && sceneIdx >= 4 && !examRevealed) return;
    window.getSelection?.().removeAllRanges?.();
    togglePlay(true);
  });
  $('prev-ch').onclick = () => curIdx > 0 && openChapter(D[curIdx - 1].id, isPlaying());
  $('next-ch').onclick = () => curIdx < D.length - 1 && openChapter(D[curIdx + 1].id, isPlaying());
  $('seek').oninput = e => seekTo((e.target.value / 1000) * totalDur());
  $('speed-sel').value = String(rate);
  $('speed-sel').onchange = e => { rate = parseFloat(e.target.value); state.speed = rate; save(); if (!useSynthFallback) audio.playbackRate = rate; };
  $('mute-btn').onclick = () => { muted = !muted; audio.muted = muted; $('mute-btn').textContent = muted ? '🔇' : '🔊'; };
  $('auto-btn').onclick = () => { state.auto = !state.auto; save(); $('auto-btn').textContent = state.auto ? '连播 ✓' : '单章'; };
  $('auto-btn').textContent = state.auto ? '连播 ✓' : '单章';
  $('fs-btn').onclick = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen().catch(() => {});

  document.onkeydown = e => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openCmdK(); return; }
    if ($('cmdk-modal').open || $('notes-modal').open || e.target.matches('input,select')) return;
    if ($('player-view').hidden) return;
    if (e.code === 'Space') { e.preventDefault(); isPlaying() ? pauseNow() : playNow(); }
    if (e.key === 'ArrowLeft') seekTo(curTime() - 5);
    if (e.key === 'ArrowRight') seekTo(curTime() + 5);
    if (e.key === 'ArrowUp' && sceneIdx > 0) seekTo(sceneStart(curChap(), sceneIdx - 1) + 0.05);
    if (e.key === 'ArrowDown' && sceneIdx < 6) seekTo(sceneStart(curChap(), sceneIdx + 1) + 0.05);
    if (e.key.toLowerCase() === 'r') seekTo(0);
    if (e.key.toLowerCase() === 'f') $('fs-btn').click();
    if (e.key.toLowerCase() === 'm') backToCatalog();
  };

  /* ===== Boot ===== */
  if (location.hostname.endsWith('github.io')) {
    document.querySelectorAll('a[href="牛客80题对照.md"]').forEach(a => {
      const u = location.hostname.split('.')[0]; a.href = 'https://github.com/' + u + '/MianSi/blob/main/%E7%89%9B%E5%AE%A280%E9%A2%98%E5%AF%B9%E7%85%A7.md';
    });
  }
  renderToy();
  renderCatalog();
  const h = location.hash.slice(1);
  if (h && D.some(c => c.id === h)) openChapter(h, false);
})();
