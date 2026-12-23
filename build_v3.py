# -*- coding: utf-8 -*-
"""MianSi v3 Builder — 99 chapters HTML-as-Video platform with verified Python demos & Edge TTS."""
import asyncio, contextlib, hashlib, io, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from courses import TRACK_TARGETS, load_all
from validate_courses import validate_chapter

AUDIO_DIR = ROOT / "audio"
DATA_DIR = ROOT / "data"
PY_DIR = ROOT / "python"
VOICE = "zh-CN-XiaoxiaoNeural"
FFMPEG = os.getenv("AGENT_STUDY_FFMPEG", "D:/again/Folia/resources/ffmpeg-audio/ffmpeg.exe")

TRACK_SHORT = {
    "大模型基础原理": "大模型基础",
    "Agent 核心原理": "Agent 核心",
    "RAG 检索增强": "RAG 检索",
    "MCP、Skills、工具调用": "MCP & 工具",
    "多 Agent 协作": "多 Agent",
    "Agent 工程化与部署": "工程化部署",
    "系统设计面试题": "系统设计",
    "简历项目专项追问": "简历项目",
}

PRONOUNCE_MAP = [
    ("QLoRA", "Q 洛拉"), ("LoRA", "洛拉"), ("Token", "托肯"), ("token", "托肯"),
    ("BM25", "B M 二十五"), ("HNSW", "H N S W"), ("RAGAS", "R A G A S"),
    ("GraphRAG", "图 R A G"), ("RAG", "R A G"), ("MCP", "M C P"), ("A2A", "A 二 A"),
    ("SSE", "S S E"), ("GQA", "G Q A"), ("MQA", "M Q A"), ("MHA", "M H A"),
    ("RoPE", "旋转位置编码"), ("KV Cache", "K V 缓存"), ("KV", "K V"),
    ("TTFT", "首字延迟 T T F T"), ("TPOT", "单字间隔 T P O T"),
    ("P95", "九十五分位"), ("P99", "九十九分位"), ("QPS", "Q P S"),
    ("GPU", "G P U"), ("CPU", "C P U"), ("HBM", "H B M"), ("SRAM", "S R A M"),
    ("API", "A P I"), ("LLM", "L L M"), ("SQL", "S Q L"), ("JSON", "杰森"),
    ("ReAct", "Re Act"), ("ReWOO", "Re Woo"), ("HITL", "人工确认 H I T L"),
    ("SFT", "S F T"), ("DPO", "D P O"), ("RLHF", "R L H F"), ("PPO", "P P O"),
    ("GRPO", "G R P O"), ("BPE", "B P E"), ("NF4", "N F 四"),
    ("MRR", "M R R"), ("NDCG", "N D C G"), ("RRF", "R R F"),
    ("TF-IDF", "T F I D F"), ("vLLM", "v L L M"), ("K8s", "K 八 s"),
    ("0.8", "零点八"), ("0.5", "零点五"), ("0.9", "零点九"),
]


def norm_tts(text: str) -> str:
    s = str(text).strip()
    for a, b in PRONOUNCE_MAP:
        s = s.replace(a, b)
    s = re.sub(r"[；;]", "，", s)
    s = re.sub(r"[。！？!?]+$", "", s)
    return s.strip("，, ") + "。"


def split_sentences(text: str):
    parts = [p.strip() for p in re.split(r"(?<=[。！？!?；;])", text.strip()) if p.strip()]
    return parts if parts else [text.strip()]


def build_segments(ch):
    """Return list of dicts: {scene, step, display, say}."""
    segs = []
    # Scene 0: Intuition
    for i, p in enumerate(split_sentences(ch["intuition"]["speech"])):
        segs.append(dict(scene=0, step=i, display=p, say=norm_tts(p)))
    # Scene 1: Theory
    t_parts = split_sentences(ch["theory"]["speech"])
    n_pts = len(ch["theory"]["points"])
    for i, p in enumerate(t_parts):
        step = min(n_pts - 1, int(i * n_pts / max(1, len(t_parts))))
        segs.append(dict(scene=1, step=step, display=p, say=norm_tts(p)))
    # Scene 2: Diagram bridge
    opts = ch.get("diagram_opts") or ["关键阶段"]
    diag_txt = f"现在看交互图解，可以点击下方切换对比：{'、'.join(opts)}，观察数据流和瓶颈变化。"
    segs.append(dict(scene=2, step=0, display=diag_txt, say=norm_tts(diag_txt)))
    # Scene 3: Code demo (4 exact steps)
    for i, st in enumerate(ch["code_demo"]["steps"]):
        segs.append(dict(scene=3, step=i, display=st[4], say=norm_tts(st[4])))
    # Scene 4: Interview main answer
    a_parts = split_sentences(ch["answer"]["speech"])
    n_ap = len(ch["answer"]["points"])
    for i, p in enumerate(a_parts):
        step = min(n_ap - 1, int(i * n_ap / max(1, len(a_parts))))
        segs.append(dict(scene=4, step=step, display=p, say=norm_tts(p)))
    # Scene 5: Follow-up 1
    f1_q = f"追问一：{ch['follow1']['q']}"
    segs.append(dict(scene=5, step=0, display=f1_q, say=norm_tts(f1_q)))
    for i, p in enumerate(split_sentences(ch["follow1"]["a"])):
        segs.append(dict(scene=5, step=i + 1, display=p, say=norm_tts(p)))
    # Scene 6: Follow-up 2
    f2_q = f"追问二：{ch['follow2']['q']}"
    segs.append(dict(scene=6, step=0, display=f2_q, say=norm_tts(f2_q)))
    for i, p in enumerate(split_sentences(ch["follow2"]["a"])):
        segs.append(dict(scene=6, step=i + 1, display=p, say=norm_tts(p)))
    return segs


def mp3_duration(path: Path) -> float:
    try:
        out = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, timeout=10).stderr.decode(errors="ignore")
        m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
        if m:
            h, mn, s = map(float, m.groups())
            return round(h * 3600 + mn * 60 + s, 2)
    except Exception:
        pass
    return 0.0


def align_timeline(segs, boundaries, total_dur):
    """Map TTS SentenceBoundary timings cleanly onto our ordered semantic segments."""
    if not boundaries:
        # Proportional fallback estimate based on text length
        total_chars = sum(max(4, len(s["say"])) for s in segs)
        cur = 0.0
        tl = []
        for s in segs:
            d = total_dur * max(4, len(s["say"])) / max(1, total_chars)
            tl.append(dict(start=round(cur, 2), end=round(cur + d, 2), scene=s["scene"], step=s["step"], text=s["display"]))
            cur += d
    else:
        b_total = sum(max(1, len(b[2])) for b in boundaries)
        s_total = sum(max(1, len(s["say"])) for s in segs)
        b_cum = []
        acc = 0
        for off, dur, txt in boundaries:
            b_cum.append((acc / b_total, off, off + dur))
            acc += max(1, len(txt))
        tl = []
        s_acc = 0
        for s in segs:
            r0 = s_acc / max(1, s_total)
            s_acc += max(1, len(s["say"]))
            r1 = s_acc / max(1, s_total)
            # Find start/end timestamp from boundaries
            start = b_cum[0][1]
            for br, bo, be in b_cum:
                if br <= r0 + 0.002:
                    start = bo
            end = b_cum[-1][2]
            for br, bo, be in b_cum:
                if br <= r1 + 0.002:
                    end = be
            tl.append(dict(start=round(start, 2), end=round(max(start + 0.5, end), 2), scene=s["scene"], step=s["step"], text=s["display"]))
        # Enforce strictly monotonic starts
        for i in range(1, len(tl)):
            if tl[i]["start"] < tl[i - 1]["start"] + 0.15:
                tl[i]["start"] = round(tl[i - 1]["start"] + 0.15, 2)
            if tl[i - 1]["end"] < tl[i]["start"]:
                tl[i - 1]["end"] = tl[i]["start"]
        tl[0]["start"] = 0.0
        tl[-1]["end"] = round(max(tl[-1]["end"], total_dur), 2)

    scene_times = []
    for sc in range(7):
        hits = [x for x in tl if x["scene"] == sc]
        if hits:
            scene_times.append(dict(scene=sc, start=hits[0]["start"], end=hits[-1]["end"]))
        else:
            prev_end = scene_times[-1]["end"] if scene_times else 0.0
            scene_times.append(dict(scene=sc, start=prev_end, end=prev_end))
    return tl, scene_times


async def synth_one(ch, segs, sem):
    full_say = "".join(s["say"] for s in segs)
    h = hashlib.sha256((VOICE + full_say).encode("utf-8")).hexdigest()[:12]
    mp3_path = AUDIO_DIR / f"{ch['id']}_{h}.mp3"
    meta_path = AUDIO_DIR / f"{ch['id']}_{h}.json"
    if mp3_path.exists() and meta_path.exists() and mp3_path.stat().st_size > 15000:
        return mp3_path, meta_path, False

    import edge_tts
    async with sem:
        for attempt in range(3):
            tmp = mp3_path.with_suffix(".part")
            boundaries = []
            try:
                with tmp.open("wb") as f:
                    comm = edge_tts.Communicate(full_say, VOICE, rate="+2%", connect_timeout=30, receive_timeout=90)
                    async for chunk in comm.stream():
                        if chunk["type"] == "audio":
                            f.write(chunk["data"])
                        elif chunk["type"] == "SentenceBoundary":
                            boundaries.append([chunk["offset"] / 1e7, chunk["duration"] / 1e7, chunk["text"]])
                assert tmp.stat().st_size > 15000, f"tiny audio {tmp.stat().st_size}"
                # Clean old cached versions for same chapter id
                for old in AUDIO_DIR.glob(f"{ch['id']}_*"):
                    if old not in (mp3_path, meta_path, tmp):
                        old.unlink(missing_ok=True)
                tmp.replace(mp3_path)
                dur = mp3_duration(mp3_path)
                if dur <= 1.0 and boundaries:
                    dur = round(boundaries[-1][0] + boundaries[-1][1], 2)
                meta_path.write_text(json.dumps(dict(duration=dur, boundaries=boundaries), ensure_ascii=False), encoding="utf-8")
                return mp3_path, meta_path, True
            except Exception as e:
                tmp.unlink(missing_ok=True)
                if attempt == 2:
                    print(f"FAIL TTS {ch['id']}: {type(e).__name__} {str(e)[:60]}", flush=True)
                    return None, None, False
                await asyncio.sleep(1.5 * (attempt + 1))


def render_index_html(total_count: int, total_dur_sec: float):
    mins = int(total_dur_sec // 60)
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MianSi · AI Agent 面试图解 99 讲</title>
<link rel="stylesheet" href="assets/player.css">
</head>
<body class="paused">

<!-- ===== HOME / 99-CHAPTER CATALOG ===== -->
<div id="catalog-view">
  <nav class="cat-nav">
    <div class="cat-nav-inner">
      <div class="brand">
        <span class="brand-dot">MS</span>
        <span>Agent 面试图解<small>99 CHAPTERS · V3</small></span>
      </div>
      <div class="nav-actions">
        <button class="cmdk-trigger" id="btn-cmdk"><span>搜索知识点 / 面试题</span><kbd>Ctrl K</kbd></button>
        <button class="nav-pill" id="btn-random">🎲 随机抽一题</button>
      </div>
    </div>
  </nav>

  <section class="hero">
    <div>
      <div class="hero-kicker">● HTML 动态图解 · 感性 + 理性 + 代码 + TTS</div>
      <h1>AI Agent 面试图解 99 讲</h1>
      <p class="hero-comment">
        // 8 大专题 × {total_count} 章 · 总时长约 {mins} 分钟 · 晓晓中文配音<br>
        // 每章先用生活例子让你秒懂，再讲公式原理、跑真 Python、最后给带代码的面试主答与两轮追问
      </p>
      <div class="hero-ctas">
        <button class="btn-hero" id="btn-start-learn">▶ 继续 / 开始学习</button>
        <a class="btn-ghost" href="#cat-toolbar-anchor" style="text-decoration:none">浏览全部 99 章 ↓</a>
        <a class="btn-ghost" href="牛客80题对照.md" target="_blank" style="text-decoration:none">牛客对照表 ↗</a>
      </div>
      <div class="hero-progress">
        <div class="prog-track"><div class="prog-fill" id="hero-prog-fill"></div></div>
        <span id="hero-prog-text">已学 0 / {total_count} 章</span>
      </div>
    </div>

    <div class="hero-toy">
      <div class="toy-head">
        <b>交互预览 · ReAct 最小闭环</b>
        <span class="toy-badge">点下一步看状态流转</span>
      </div>
      <div class="toy-steps" id="toy-steps"></div>
      <div class="toy-code" id="toy-code"></div>
      <div class="toy-foot">
        <span id="toy-msg"></span>
        <div class="toy-btns">
          <button id="toy-reset">重置</button>
          <button id="toy-next">下一步 →</button>
        </div>
      </div>
    </div>
  </section>

  <div class="cat-toolbar" id="cat-toolbar-anchor">
    <div class="toolbar-box">
      <div class="track-tabs" id="track-tabs"></div>
      <div class="filter-right">
        <input id="search-input" class="search-input" type="search" placeholder="搜索章号 / 关键词（如 GQA）">
        <button class="filter-chip" id="filter-star">★ 待复习</button>
        <button class="filter-chip" id="filter-todo">未学</button>
      </div>
    </div>
  </div>

  <section class="cat-grid" id="cat-grid"></section>
</div>

<!-- ===== FULL-VIEWPORT HTML-AS-VIDEO PLAYER ===== -->
<div id="player-view" hidden>
  <div class="stage-wrap">
    <div id="stage">
      <div class="stage-hud">
        <div class="hud-left">
          <button class="hud-btn" id="hud-back">← 99 章目录</button>
          <span class="hud-badge" id="hud-badge">L01 · 1 / 99</span>
          <span class="hud-track" id="hud-track"></span>
        </div>
        <div class="hud-right">
          <button class="hud-btn" id="hud-exam">模拟面试</button>
          <button class="hud-btn" id="hud-star">☆ 待复习</button>
          <button class="hud-btn" id="hud-notes">讲义</button>
          <button class="hud-btn" id="hud-dl">下载 .py</button>
        </div>
      </div>

      <div class="scene-head">
        <div class="scene-num" id="scene-num">1</div>
        <h2 class="scene-title" id="scene-title"></h2>
        <span class="scene-tag" id="scene-tag"></span>
      </div>

      <div class="scene-body" id="scene-body"></div>

      <div class="sub-wrap"><div id="subtitle"></div></div>

      <!-- Opening Poster Overlay -->
      <div id="poster">
        <div class="poster-box">
          <span class="poster-kicker" id="poster-kicker"></span>
          <h1 id="poster-title"></h1>
          <p class="poster-q" id="poster-q"></p>
          <div class="poster-meta" id="poster-meta"></div>
          <div>
            <button class="poster-go" id="poster-go">▶ 开始播放讲解</button>
            <button class="poster-back" id="poster-back">返回目录</button>
          </div>
        </div>
      </div>
    </div>
  </div>

  <footer class="cinema-bar">
    <div class="scene-pills" id="scene-pills"></div>
    <div class="seek-row">
      <input id="seek" type="range" min="0" max="1000" value="0" aria-label="播放进度">
      <div class="seek-ticks" id="seek-ticks"></div>
    </div>
    <div class="ctrl-row">
      <div class="ctrl-left">
        <button class="ctrl-btn" id="prev-ch" title="上一章">⏮ 上章</button>
        <button class="ctrl-btn primary" id="play-btn">▶ 播放</button>
        <button class="ctrl-btn" id="next-ch" title="下一章">下章 ⏭</button>
        <span id="clock">0:00 / 0:00</span>
      </div>
      <div class="ctrl-right">
        <select class="ctrl-sel" id="speed-sel" aria-label="播放速度">
          <option value="0.8">0.8×</option>
          <option value="1" selected>1.0×</option>
          <option value="1.25">1.25×</option>
          <option value="1.5">1.5×</option>
          <option value="1.8">1.8×</option>
          <option value="2">2.0×</option>
        </select>
        <button class="ctrl-btn" id="mute-btn" title="静音">🔊</button>
        <button class="ctrl-btn" id="auto-btn">连播 ✓</button>
        <button class="ctrl-btn" id="fs-btn" title="全屏 F">⛶</button>
      </div>
    </div>
  </footer>
</div>

<!-- Notes Dialog -->
<dialog id="notes-modal">
  <div class="modal-head">
    <b id="notes-title">完整讲义</b>
    <button class="modal-close" id="notes-close">关闭 ×</button>
  </div>
  <div class="modal-body" id="notes-body"></div>
</dialog>

<!-- Ctrl+K Command Palette -->
<dialog id="cmdk-modal">
  <input id="cmdk-input" class="cmdk-input" placeholder="输入章号、技术词或问题关键词（如 RoPE / Text2SQL / ERP 问答）…">
  <div class="cmdk-list" id="cmdk-list"></div>
  <div style="padding:8px 16px;font:12px var(--mono);color:#64748b;display:flex;justify-content:space-between;border-top:1px solid rgba(255,255,255,.08)">
    <span>↑↓ 浏览 · 点击直达播放</span>
    <button id="cmdk-close" style="color:#93a0bf">Esc 关闭</button>
  </div>
</dialog>

<script src="data/chapters.js"></script>
<script src="assets/diagrams.js"></script>
<script src="assets/app.js"></script>
</body>
</html>
"""


def main():
    skip_tts = "--no-tts" in sys.argv
    only_tts = "--tts-only" in sys.argv
    AUDIO_DIR.mkdir(exist_ok=True)
    DATA_DIR.mkdir(exist_ok=True)
    PY_DIR.mkdir(exist_ok=True)

    chapters = load_all()
    assert len(chapters) == 99, f"Expected 99 chapters, got {len(chapters)}"

    # Validate + compute real Python snapshots + save standalone .py files (outside event loop!)
    snap_map = {}
    segs_map = {}
    for ch in chapters:
        snap_map[ch["id"]] = validate_chapter(ch, ch["track"])
        segs_map[ch["id"]] = build_segments(ch)
        if not only_tts:
            (PY_DIR / f"{ch['id']}.py").write_text(
                f"# {ch['id']} {ch['title']}\n# {ch['question']}\n\n{ch['code_demo']['code'].strip()}\n",
                encoding="utf-8",
            )
    print(f"Validated all {len(chapters)} chapters and exported python/*.py", flush=True)

    # Synthesize TTS in parallel
    audio_info = {}
    if not skip_tts:
        async def run_all_tts():
            sem = asyncio.Semaphore(5)
            done = 0
            new_cnt = 0
            async def run_one(ch):
                nonlocal done, new_cnt
                mp3, meta, created = await synth_one(ch, segs_map[ch["id"]], sem)
                done += 1
                if created:
                    new_cnt += 1
                if created or done % 20 == 0 or done == len(chapters):
                    print(f"[TTS {done}/{len(chapters)}] {ch['id']} {'NEW' if created else 'CACHED'} (new={new_cnt})", flush=True)
                audio_info[ch["id"]] = (mp3, meta)
            await asyncio.gather(*(run_one(ch) for ch in chapters))
        asyncio.run(run_all_tts())

    # Assemble data/chapters.js
    out_chapters = []
    total_dur = 0.0
    for ch in chapters:
        segs = segs_map[ch["id"]]
        mp3, meta = audio_info.get(ch["id"], (None, None))
        if mp3 and meta and meta.exists():
            m = json.loads(meta.read_text(encoding="utf-8"))
            dur = m["duration"]
            boundaries = m["boundaries"]
            audio_rel = f"audio/{mp3.name}"
        else:
            # Check if any existing cached file matches this chapter id
            hits = sorted(AUDIO_DIR.glob(f"{ch['id']}_*.mp3"))
            metas = sorted(AUDIO_DIR.glob(f"{ch['id']}_*.json"))
            if hits and metas:
                m = json.loads(metas[0].read_text(encoding="utf-8"))
                dur = m["duration"]
                boundaries = m["boundaries"]
                audio_rel = f"audio/{hits[0].name}"
            else:
                # Estimated reading duration (~4.2 chars/sec)
                est = max(60.0, round(sum(len(s["say"]) for s in segs) / 4.2, 1))
                dur = est
                boundaries = []
                audio_rel = ""
        tl, st = align_timeline(segs, boundaries, dur)
        total_dur += dur
        rec = dict(ch)
        rec["snap_values"] = snap_map[ch["id"]]
        rec["duration"] = dur
        rec["audio"] = audio_rel
        rec["timeline"] = tl
        rec["scene_times"] = st
        out_chapters.append(rec)

    tracks_js = [{"name": name, "short": TRACK_SHORT[name], "count": cnt} for name, _, cnt in TRACK_TARGETS]
    js_payload = (
        f"window.MIANSI_TRACKS = {json.dumps(tracks_js, ensure_ascii=False)};\n"
        f"window.MIANSI_DATA = {json.dumps(out_chapters, ensure_ascii=False)};\n"
    )
    (DATA_DIR / "chapters.js").write_text(js_payload, encoding="utf-8")
    (ROOT / "index.html").write_text(render_index_html(len(out_chapters), total_dur), encoding="utf-8")

    voiced = sum(1 for c in out_chapters if c["audio"])
    print(f"BUILT index.html + data/chapters.js | chapters={len(out_chapters)} | voiced={voiced}/99 | total_min={total_dur/60:.1f}", flush=True)


if __name__ == "__main__":
    main()
