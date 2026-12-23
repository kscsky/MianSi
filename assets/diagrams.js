/* MianSi v3 — 32 Animated SVG Diagrams (Paper & Ink Whiteboard Style) */
(function () {
  const INK = '#1b2233', HI = '#ffd84d', HI2 = '#fff2b2', ACC = '#f0643c';
  const TEAL = '#0f766e', MINT = '#daf0eb', BLUE = '#2563eb', BSOFT = '#dbeafe';
  const PAPER = '#fffdf6', DIM = '#64748b';

  const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const R = (x, y, w, h, fill = PAPER, stroke = INK, rx = 10, sw = 2.2) =>
    `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
  const T = (x, y, s, size = 15, weight = 700, fill = INK, anchor = 'middle') =>
    `<text x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" fill="${fill}" text-anchor="${anchor}">${esc(s)}</text>`;
  const C = (cx, cy, r, fill = PAPER, stroke = INK, sw = 2.2) =>
    `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
  const L = (x1, y1, x2, y2, stroke = INK, dash = false, arrow = true, sw = 2.2) =>
    `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${sw}" ${dash ? 'class="flow-dash"' : ''} ${arrow ? 'marker-end="url(#mArrow)"' : ''}/>`;
  const P = (d, stroke = INK, dash = false, arrow = true, sw = 2.2) =>
    `<path d="${d}" fill="none" stroke="${stroke}" stroke-width="${sw}" ${dash ? 'class="flow-dash"' : ''} ${arrow ? 'marker-end="url(#mArrow)"' : ''}/>`;
  const box = (x, y, w, h, title, sub = '', on = false, fill = '') => {
    const bg = fill || (on ? HI : PAPER);
    const sh = on ? `<rect x="${x + 4}" y="${y + 4}" width="${w}" height="${h}" rx="12" fill="${INK}"/>` : '';
    return sh + R(x, y, w, h, bg, INK, 12, on ? 2.6 : 2) +
      T(x + w / 2, y + h / 2 + (sub ? -4 : 5), title, 15, 800, INK) +
      (sub ? T(x + w / 2, y + h / 2 + 16, sub, 12, 500, on ? INK : DIM) : '');
  };
  const bar = (x, y, w, h, label, pct, on = false, val = '') => {
    const fw = Math.max(4, w * Math.min(1, Math.max(0, pct)));
    return T(x - 10, y + h / 2 + 5, label, 13.5, 700, INK, 'end') +
      R(x, y, w, h, '#e8e2d3', '#b9b2a1', 7, 1.5) +
      R(x, y, fw, h, on ? ACC : TEAL, INK, 7, 1.6) +
      (val ? T(x + w + 10, y + h / 2 + 5, val, 13, 800, on ? ACC : INK, 'start') : '');
  };

  function wrap(inner, note = '') {
    return `<svg viewBox="0 0 860 310" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <marker id="mArrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">
          <path d="M0 0.8 L8 4.5 L0 8.2 Z" fill="${INK}"/>
        </marker>
      </defs>
      ${inner}
      ${note ? `<rect x="130" y="264" width="600" height="32" rx="16" fill="${HI2}" stroke="${INK}" stroke-width="1.6"/>` + T(430, 285, note, 13, 700, INK) : ''}
    </svg>`;
  }

  function render(type, opt = 0, ch = {}) {
    const opts = ch.diagram_opts || ['步骤 A', '步骤 B', '步骤 C'];
    const labels = (ch.theory && ch.theory.points) ? ch.theory.points.slice(0, 4).map(x => x.split(/[：:，,]/)[0].slice(0, 10)) : opts;
    switch (type) {
      case 'transformer': {
        const mode = opt % 3;
        const inner =
          box(30, 118, 120, 62, 'Token ID', '词嵌入+RoPE', mode === 0) +
          L(150, 149, 195, 149, INK, true) +
          box(198, 94, 150, 110, 'RMSNorm', 'Pre-Norm', mode === 2, mode === 2 ? HI : BSOFT) +
          L(348, 149, 392, 149, INK, true) +
          box(395, 76, 150, 66, 'Causal Attn', 'Q·K^T/√d · V', mode === 0, mode === 0 ? HI : MINT) +
          box(395, 160, 150, 66, 'SwiGLU FFN', '门控前馈', mode === 0, PAPER) +
          P('M175 149 V45 H578 V149', ACC, mode === 1, true, 2.8) +
          T(375, 38, '残差直通 x + Sublayer(Norm(x))', 13, 800, ACC) +
          L(545, 109, 595, 145, INK, true) + L(545, 193, 595, 155, INK, true) +
          box(598, 118, 110, 62, '× N 层', 'Decoder', false, '#fef3c7') +
          L(708, 149, 742, 149, INK, true) +
          box(745, 118, 90, 62, 'LM Head', 'Softmax', false, MINT);
        return wrap(inner, ['Pre-RMSNorm + Causal Attn + SwiGLU 组成现代 Decoder Block', '残差旁路让梯度直接穿透深层，避免退化', 'Pre-Norm 相比 Post-Norm 主干更干净、训练更稳'][mode]);
      }
      case 'attention': {
        const w = opt === 0 ? [0.5, 0.5] : opt === 1 ? [0.85, 0.15] : [0.99, 0.01];
        const out = (10 * w[0] + 2 * w[1]).toFixed(2);
        const inner =
          box(40, 100, 155, 78, 'Query "它"', 'd_k = 128', opt === 2, HI2) +
          L(195, 139, 270, 74, INK, true) + L(195, 139, 270, 200, INK, true) +
          box(274, 38, 185, 70, 'Key: 猫 · V=10', `权重 ${(w[0] * 100).toFixed(0)}%`, w[0] > 0.7, MINT) +
          box(274, 166, 185, 70, 'Key: 墙 · V=2', `权重 ${(w[1] * 100).toFixed(0)}%`, opt === 0, PAPER) +
          L(459, 73, 555, 132, INK, true) + L(459, 201, 555, 146, INK, true) +
          box(560, 96, 250, 86, `加权输出 = ${out}`, opt === 2 ? '未除 √d_k → 梯度饱和' : 'Softmax(Q·K^T / √d_k)', opt === 2, opt === 2 ? '#fed7aa' : HI);
        return wrap(inner, '除以 √d_k 把点积方差拉回 1，避免 Softmax 进入梯度接近 0 的饱和区');
      }
      case 'attention_heads': {
        const kv = [8, 2, 1][opt % 3];
        const names = ['MHA · 8 个 KV 头', 'GQA · 2 组 KV 头', 'MQA · 1 个 KV 头'];
        const mem = ['100% 显存（基线）', '25% 显存（省 75%）', '12.5% 显存（略掉点）'];
        let s = T(150, 34, 'Query 头（8 个）', 14, 800, INK) + T(580, 34, names[opt % 3], 14, 800, ACC);
        for (let i = 0; i < 8; i++) {
          const y = 50 + i * 25;
          const g = Math.floor((i * kv) / 8);
          const ky = kv === 8 ? y : kv === 2 ? 78 + g * 102 : 128;
          s += R(80, y, 140, 19, BSOFT, INK, 5, 1.4) + T(150, y + 14, `Q${i + 1}`, 11, 700, INK);
          s += L(220, y + 10, 498, ky + 10, g % 2 ? TEAL : ACC, false, true, 1.6);
        }
        for (let g = 0; g < kv; g++) {
          const ky = kv === 8 ? 50 + g * 25 : kv === 2 ? 78 + g * 102 : 128;
          const kh = kv === 8 ? 19 : kv === 2 ? 52 : 70;
          s += R(502, ky, 220, kh, kv === 2 ? HI : MINT, INK, 8, 2) +
            T(612, ky + kh / 2 + 5, `${kv === 8 ? '独立' : '共享'} K${g + 1} / V${g + 1}`, 12.5, 800, INK);
        }
        return wrap(s, `${names[opt % 3]}  ·  KV Cache 占用：${mem[opt % 3]}`);
      }
      case 'rope': {
        const d = [1, 3, 6][opt % 3];
        const a1 = 0.6, a2 = a1 + d * 0.35;
        const cx = 250, cy = 140, rad = 82;
        const x1 = cx + rad * Math.cos(-a1), y1 = cy + rad * Math.sin(-a1);
        const x2 = cx + rad * Math.cos(-a2), y2 = cy + rad * Math.sin(-a2);
        const s =
          C(cx, cy, rad, PAPER, INK, 2.2) +
          L(cx - 105, cy, cx + 105, cy, '#cbd5e1', false, false, 1.4) +
          L(cx, cy - 105, cx, cy + 105, '#cbd5e1', false, false, 1.4) +
          L(cx, cy, x1, y1, BLUE, false, true, 3) + T(x1 + 14, y1 - 6, 'q (pos m)', 12.5, 800, BLUE, 'start') +
          L(cx, cy, x2, y2, ACC, false, true, 3) + T(x2 - 8, y2 - 12, `k (pos m+${d})`, 12.5, 800, ACC, 'end') +
          box(470, 56, 330, 74, '⟨R_m q, R_n k⟩ = qᵀ R_{n-m} k', '绝对旋转 → 内积仅剩相对距离', true, HI2) +
          box(470, 152, 330, 78, opt === 2 ? 'YaRN / NTK-aware 外推' : `当前相对距离 Δ = ${d}`, opt === 2 ? '拉大 base，分频段插值扩到 128K' : '整体平移 m 不改变两者夹角', opt === 2, MINT);
        return wrap(s, '两根表针同步旋转时夹角不变 —— 这就是 RoPE 的相对位置不变性');
      }
      case 'flash_attn': {
        const mode = opt % 3;
        const s =
          box(34, 48, 220, 178, 'HBM 慢显存', mode === 0 ? '频繁读写 n×n 大表' : '仅存输入输出 & logsumexp', mode === 0, mode === 0 ? '#fed7aa' : '#e2e8f0') +
          L(254, 108, 345, 108, mode === 0 ? ACC : TEAL, true, true, 2.8) +
          L(345, 162, 254, 162, mode === 0 ? ACC : TEAL, true, true, 2.8) +
          box(348, 48, 250, 178, 'SRAM 高速片上缓存', mode === 1 ? 'Tiling 小块驻留案板' : 'Online Softmax 滚动合并', mode !== 0, mode !== 0 ? HI : MINT) +
          box(634, 62, 195, 68, 'O_i 分块累加', 'e^(m-m_new) 缩放修正', mode === 2, BSOFT) +
          box(634, 148, 195, 68, '显存复杂度 O(n)', '不落盘 n×n 中间矩阵', true, MINT);
        return wrap(s, ['标准实现卡死在 HBM 带宽', 'Tiling 分块把 Q/K/V 小块搬入 SRAM', 'Online Softmax 与全局 Softmax 数学严格等价'][mode]);
      }
      case 'kv_cache': {
        const mode = opt % 3;
        let s = T(430, 34, ['无缓存：每步重算全历史', 'KV Cache：历史 KV 复用，只算新词', 'Prefix Cache：多请求共享系统前缀'][mode], 15, 800, INK);
        for (let i = 0; i < 6; i++) {
          const x = 70 + i * 120;
          const prefix = i < 3;
          const fill = mode === 0 ? '#fed7aa' : mode === 2 && prefix ? HI : i < 5 ? MINT : BSOFT;
          s += R(x, 76, 102, 58, fill, INK, 10, 2) + T(x + 51, 102, prefix ? `Sys ${i + 1}` : `Tok ${i + 1}`, 13, 800) +
            T(x + 51, 122, mode === 0 ? '重算' : mode === 2 && prefix ? '共享复用' : i < 5 ? '命中KV' : '新计算', 11, 600, DIM);
        }
        s += box(140, 166, 580, 72, mode === 0 ? '计算量 ~ O(n³)' : mode === 1 ? '计算量 ~ O(n²) · 仅存 K/V 不存 Q' : 'TTFT 大幅下降 · 注意多租户缓存隔离', '新词只需 q_t × 全部历史 K，再加权 V', true, mode === 0 ? '#fee2e2' : HI2);
        return wrap(s, '因果掩码保证历史 K/V 永久不变，是 KV Cache 成立的根本前提');
      }
      case 'prefill_decode': {
        const mode = opt % 3;
        const s =
          box(36, 70, 230, 146, 'Prefill 预填充', 'Compute-bound · GEMM', mode === 0, mode === 0 ? HI : BSOFT) +
          T(151, 192, '决定 TTFT 首字延迟', 12, 800, ACC) +
          L(266, 143, 355, 143, INK, true, true, 2.8) +
          box(358, 70, 150, 146, mode === 2 ? 'RDMA 传 KV' : 'KV Cache', mode === 2 ? 'PD 分离解耦' : '单机共用显存', mode === 2, mode === 2 ? HI : '#fef3c7') +
          L(508, 143, 596, 143, INK, true, true, 2.8) +
          box(599, 70, 226, 146, 'Decode 逐字解码', 'Memory-bound · GEMV', mode === 1, mode === 1 ? HI : MINT) +
          T(712, 192, '决定 TPOT 出字间隔', 12, 800, TEAL);
        return wrap(s, '长 Prefill 阻塞 Decode 尾延迟 → 线上大流量用 Chunked Prefill 或 PD 分离');
      }
      case 'sampling': {
        const Tval = [0.5, 1.0, 2.0][opt % 3];
        const logits = [3.0, 2.0, 0.5, -0.5];
        const ex = logits.map(z => Math.exp(z / Tval));
        const sum = ex.reduce((a, b) => a + b, 0);
        const ps = ex.map(e => e / sum);
        const names = ['A 最高分', 'B 次高分', 'C 较冷门', 'D 噪声词'];
        let s = '';
        ps.forEach((p, i) => s += bar(170, 48 + i * 48, 520, 32, names[i], p, i === 0 || (opt === 2 && i < 3), (p * 100).toFixed(1) + '%'));
        return wrap(s, `Temperature = ${Tval} · Top-P 截断长尾噪声；注意 T=0 只提高确定性，不保证答案正确`);
      }
      case 'lora': {
        const r = [4, 8, 32][opt % 3];
        const q = opt === 2;
        const s =
          box(50, 62, 230, 150, q ? 'W₀ (4-bit NF4)' : 'W₀ (冻结底座)', '4096 × 4096 · 不更新梯度', q, q ? BSOFT : '#e2e8f0') +
          T(320, 146, '+', 38, 900, ACC) +
          box(360, 74, 175, 126, `矩阵 B`, `4096 × ${r} (全0初始化)`, true, HI) +
          T(565, 146, '×', 34, 900, INK) +
          box(595, 92, 195, 90, `矩阵 A`, `${r} × 4096 (高斯初始化)`, true, MINT);
        return wrap(s, `新增参数 = 2 × 4096 × ${r} = ${(8192 * r).toLocaleString()} · 推理可合并 W₀ + (α/r)BA 零额外延迟`);
      }
      case 'rlhf_dpo': {
        const dpo = opt !== 0;
        const s = !dpo
          ? box(34, 96, 160, 82, 'SFT 模型', '初始策略', false, BSOFT) + L(194, 137, 240, 137, INK, true) +
            box(242, 96, 170, 82, 'Reward Model', '学人类打分', true, '#fed7aa') + L(412, 137, 458, 137, INK, true) +
            box(460, 96, 180, 82, 'PPO 在线 RL', '4 模型驻留', true, HI) + L(640, 137, 686, 137, INK, true) +
            box(688, 96, 140, 82, 'KL 惩罚', '防钻空子', false, MINT)
          : box(40, 90, 200, 94, '偏好对数据', '(x, y_win, y_lose)', false, BSOFT) +
            L(240, 118, 320, 90, TEAL, true) + L(240, 156, 320, 184, ACC, true) +
            box(324, 52, 230, 72, '策略模型 π_θ', '拉高 y_win / 压低 y_lose', true, HI) +
            box(324, 148, 230, 72, '参考模型 π_ref', '冻结参数做 KL 锚点', false, '#e2e8f0') +
            L(554, 88, 622, 128, INK, true) + L(554, 184, 622, 146, INK, true) +
            box(624, 94, 198, 86, 'DPO 二分类损失', '无需 RM 与 Critic', true, MINT);
        return wrap(s, dpo ? 'DPO 用闭式解把 RLHF 化简为 2 模型成对偏好损失，训练更稳省显存' : '经典 RLHF 需同时驻留 Actor / Ref / RM / Critic 四个模型');
      }
      case 'hallucination': {
        const s =
          box(30, 96, 165, 84, '用户提问', '高风险/新知识', opt === 0, '#fed7aa') + L(195, 138, 235, 138, INK, true) +
          box(238, 96, 175, 84, 'RAG 接地检索', '带版本与出处', opt === 1, BSOFT) + L(413, 138, 453, 138, INK, true) +
          box(456, 96, 175, 84, '引用/数字核验', '规则 + NLI 校验', opt === 2, HI) + L(631, 138, 671, 138, INK, true) +
          box(674, 56, 156, 68, '有证据 → 放行', '标注 [D1] 出处', false, MINT) +
          box(674, 152, 156, 68, '无证据 → 拒答', '转人工核实', opt === 2, '#fee2e2');
        return wrap(s, '治幻觉靠组合拳：RAG 给真资料 → 强制带引用 → 程序核验 → 低置信转人工');
      }
      case 'bm25': {
        const k1 = [0.5, 1.5, 3.0][opt % 3];
        let s = R(90, 44, 680, 196, PAPER, '#cbd5e1', 10, 1.5);
        s += T(430, 32, `词频饱和曲线（TF-IDF 线性暴涨 vs BM25 k1 = ${k1}）`, 14, 800);
        let pLin = 'M 110 220', pBm = 'M 110 220';
        for (let tf = 1; tf <= 12; tf++) {
          const x = 110 + tf * 52;
          const yLin = 220 - Math.min(160, tf * 18);
          const yBm = 220 - (tf * (k1 + 1)) / (tf + k1) * 58;
          pLin += ` L ${x} ${yLin}`;
          pBm += ` L ${x} ${yBm}`;
        }
        s += P(pLin, ACC, false, false, 2.8) + T(735, 76, 'TF-IDF', 12, 800, ACC, 'end');
        s += P(pBm, TEAL, false, false, 3.2) + T(735, 148, `BM25 (k1=${k1})`, 12, 800, TEAL, 'end');
        s += T(430, 234, '词频 tf（从 0 到 12 次）', 12, 600, DIM);
        return wrap(s, 'BM25 用 k1 实现词频饱和（堆砌关键词不再无限加分），用 b 做文档长度归一化');
      }
      case 'hnsw': {
        const s =
          R(50, 42, 760, 56, '#fef3c7', INK, 10, 1.8) + T(95, 75, 'Layer 2', 12, 800, ACC) +
          R(50, 114, 760, 56, BSOFT, INK, 10, 1.8) + T(95, 147, 'Layer 1', 12, 800, BLUE) +
          R(50, 186, 760, 56, MINT, INK, 10, 1.8) + T(95, 219, 'Layer 0', 12, 800, TEAL);
        const l2 = [180, 430, 680], l1 = [180, 310, 430, 560, 680], l0 = [150, 230, 310, 390, 470, 550, 630, 710];
        let g = s;
        l2.forEach((x, i) => { if (i) g += L(l2[i - 1], 70, x, 70, ACC, opt === 0, false, 2.2); g += C(x, 70, 10, i === 1 ? HI : PAPER, INK); });
        l1.forEach((x, i) => { if (i) g += L(l1[i - 1], 142, x, 142, BLUE, false, false, 1.8); g += C(x, 142, 9, i === 3 ? HI : PAPER, INK); });
        l0.forEach((x, i) => { if (i) g += L(l0[i - 1], 214, x, 214, TEAL, false, false, 1.6); g += C(x, 214, 9, i === 5 ? ACC : PAPER, INK); });
        g += P('M 180 80 L 430 132 L 560 152 L 550 205', ACC, true, true, 3);
        return wrap(g, '多层跳表思想：高层跨大步粗定位 → 底层密图精搜近邻（ef_search 调召回与耗时）');
      }
      case 'graph_rag': {
        const g =
          box(36, 94, 155, 86, '原始文档库', '跨文档关系多', false, BSOFT) + L(191, 137, 240, 137, INK, true) +
          box(242, 52, 220, 170, '知识图谱', '实体 · 关系 · 社区', opt === 0, HI2) +
          C(305, 130, 18, HI) + T(305, 135, 'A', 12, 800) +
          C(402, 118, 18, MINT) + T(402, 123, 'B', 12, 800) +
          C(360, 182, 18, '#fed7aa') + T(360, 187, 'C', 12, 800) +
          L(323, 127, 384, 120, INK, false, false, 1.8) + L(317, 143, 347, 170, INK, false, false, 1.8) +
          L(462, 98, 528, 86, INK, true) + L(462, 176, 528, 188, INK, true) +
          box(530, 48, 290, 76, 'Global Search 全局问答', 'Leiden 社区摘要 Map-Reduce', opt === 1, opt === 1 ? HI : MINT) +
          box(530, 148, 290, 76, 'Local Search 局部多跳', '实体邻域 + 原文 Chunk', opt === 2, opt === 2 ? HI : BSOFT);
        return wrap(g, '传统 RAG 擅长找细节片段，GraphRAG 擅长跨文档关联与宏观总结');
      }
      case 'paged_attn': {
        let g = T(175, 36, '逻辑 KV 块（请求视图）', 14, 800) + T(430, 36, '页表映射', 14, 800, ACC) + T(680, 36, '物理显存池（非连续）', 14, 800, TEAL);
        const logic = ['Req A · 0', 'Req A · 1', 'Req B · 0', '共享前缀'];
        const phys = [3, 0, 5, 2];
        logic.forEach((name, i) => {
          const y = 58 + i * 48;
          g += R(60, y, 220, 36, i === 3 ? HI : i < 2 ? BSOFT : MINT, INK, 8, 2) + T(170, y + 23, name, 13, 800);
          const py = 58 + phys[i] * 32;
          g += P(`M 280 ${y + 18} C 390 ${y + 18} 470 ${py + 13} 562 ${py + 13}`, i === 3 ? ACC : INK, true, true, 2.2);
        });
        for (let p = 0; p < 6; p++) {
          const y = 58 + p * 32;
          const used = phys.includes(p);
          g += R(566, y, 230, 26, p === 2 ? HI : used ? MINT : '#e8e2d3', INK, 6, 1.8) +
            T(681, y + 18, `Block #${p} ${p === 2 ? '(Copy-on-Write)' : used ? '(已占用)' : '(空闲)'}`, 12, 700, used ? INK : DIM);
        }
        return wrap(g, 'PagedAttention 借鉴操作系统虚拟分页：非连续存储消除碎片，支持前缀块零拷贝共享');
      }
      case 'circuit_breaker': {
        const s =
          box(50, 96, 200, 90, 'Closed 正常', '统计滑窗错误率', opt === 0, opt === 0 ? MINT : PAPER) +
          L(250, 141, 326, 141, ACC, true, true, 2.6) + T(288, 128, '超阈值', 12, 800, ACC) +
          box(330, 96, 200, 90, 'Open 熔断', '直接走降级兜底', opt === 1, opt === 1 ? '#fed7aa' : PAPER) +
          L(530, 141, 606, 141, INK, true, true, 2.6) + T(568, 128, '冷却后', 12, 800, INK) +
          box(610, 96, 200, 90, 'Half-Open 半开', '放少量探测流量', opt === 2, opt === 2 ? HI : PAPER) +
          P('M 710 96 V 48 H 150 V 96', TEAL, true, true, 2.4) + T(430, 40, '探测成功 → 恢复 Closed；失败 → 重回 Open', 12.5, 700, TEAL);
        return wrap(s, '重试扛偶发抖动，熔断防雪崩放大 —— 二者按依赖维度配合使用');
      }
      case 'memory_db': {
        const s =
          box(42, 48, 220, 82, '短期会话状态', 'Redis / Checkpoint', opt === 0, opt === 0 ? HI : BSOFT) +
          box(42, 152, 220, 82, '工作记忆窗口', '当前轮 Prompt', false, '#fef3c7') +
          L(262, 89, 326, 128, INK, true) + L(262, 193, 326, 152, INK, true) +
          box(328, 60, 260, 160, '长期记忆表 (PG)', 'tenant_id · user_id\nfact_key · version\nembedding · expires_at', opt === 1, MINT) +
          L(588, 140, 646, 140, INK, true) +
          box(648, 86, 178, 108, '读取双过滤', '1. 权限与有效期\n2. 语义向量召回', opt === 2, opt === 2 ? HI : PAPER);
        return wrap(s, '先按租户+主体+有效期做硬过滤，再做语义检索 —— 绝不能跨租户串记忆');
      }
      case 'multi_agent': {
        const s =
          box(310, 34, 240, 62, 'Supervisor / 编排器', '拆任务 · 路由 · 验收', true, HI) +
          L(360, 96, 160, 148, INK, true) + L(430, 96, 430, 148, INK, true) + L(500, 96, 700, 148, INK, true) +
          box(60, 152, 200, 74, 'Worker A · 规划/检索', '结构化交接单', opt === 0, BSOFT) +
          box(330, 152, 200, 74, 'Worker B · 编码/执行', '只拿必要上下文', opt === 1, MINT) +
          box(600, 152, 200, 74, 'Verifier · 核验/人工', '实测通过才推进', opt === 2, '#fed7aa');
        return wrap(s, '多 Agent 协作核心是“结构化交接单 + 独立核验”，避免聊天式上下文腐烂');
      }
      case 'mcp_arch': {
        const s =
          box(34, 96, 175, 84, '大模型 (LLM)', '提议工具名 + 参数', opt === 0, BSOFT) +
          L(209, 138, 286, 138, INK, true) + T(247, 124, 'Function Call', 11.5, 700) +
          box(290, 84, 245, 108, 'MCP Client / 应用', 'Schema校验 + 权限注入\n绝不信任模型 tenant_id', opt === 1, HI) +
          L(535, 138, 612, 138, INK, true) + T(574, 124, 'tools/call', 11.5, 700) +
          box(616, 96, 208, 84, 'MCP Server', 'Tools / Resources / Prompts', opt === 2, MINT);
        return wrap(s, '模型只负责“提议调用”，应用层负责“校验授权”，MCP Server 负责“受控执行”');
      }
      case 'sse_stream': {
        let s = box(34, 96, 160, 84, 'LLM 推理引擎', '逐 Token 吐出', false, BSOFT) +
          L(194, 138, 254, 138, INK, true) +
          box(258, 86, 220, 104, 'SSE 网关层', '事件序号 · 审核缓冲\n取消信号传播', true, HI) +
          L(478, 138, 558, 138, ACC, true, true, 2.8);
        for (let i = 0; i < 3; i++) {
          s += R(562 + i * 90, 102, 78, 72, i === 2 ? MINT : PAPER, INK, 10, 2) +
            T(601 + i * 90, 134, `id: ${i + 1}`, 13, 800) +
            T(601 + i * 90, 155, ['text', 'tool', 'done'][i], 11.5, 600, DIM);
        }
        return wrap(s, 'SSE 基于 HTTP 长连接：断线凭 Last-Event-ID 续传，点停止必须把取消传到上游');
      }
      case 'sandbox': {
        const s =
          R(180, 44, 500, 194, '#fef2f2', ACC, 16, 2.6) + T(430, 72, '隔离沙箱（容器 / microVM / 禁网）', 14, 800, ACC) +
          box(214, 96, 190, 76, '未受信生成代码', '非特权身份运行', true, HI) +
          L(404, 134, 456, 134, INK, true) +
          box(460, 96, 190, 76, '资源配额限制', 'CPU/内存/超时硬停', false, MINT) +
          box(260, 188, 340, 36, '不持有长期凭证 · 敏感操作走受控 API', '', false, '#fff') +
          box(24, 104, 128, 66, '输入校验', '防注入', false, BSOFT) + L(152, 137, 180, 137, INK, true) +
          box(708, 104, 128, 66, '输出脱敏', '审计留痕', false, BSOFT) + L(680, 137, 708, 137, INK, true);
        return wrap(s, '永远把模型生成的代码和外部工具返回值当作不可信输入，由运行时强隔离');
      }
      case 'metrics': {
        const vals = opt === 0 ? [0.45, 0.72, 0.91] : opt === 1 ? [0.85, 0.68, 0.95] : [0.92, 0.88, 0.97];
        const names = ch.tags && ch.tags.length >= 3 ? ch.tags.slice(0, 3) : ['召回 / 命中', '排序 / 忠实', '端到端达标'];
        let s = T(430, 36, '量化指标对比视图（教学示例）', 14.5, 800);
        names.forEach((n, i) => s += bar(210, 70 + i * 58, 490, 36, n, vals[i], i === opt % 3, (vals[i] * 100).toFixed(0) + '%'));
        return wrap(s, '指标必须明确分母与口径 —— 离线评测集回归 + 线上 P95 分位监控双闭环');
      }
      case 'k8s_deploy': {
        const s =
          box(30, 96, 135, 82, 'Ingress / LB', 'TLS · 限流', false, BSOFT) + L(165, 137, 210, 137, INK, true) +
          box(212, 54, 195, 166, 'API Pod × N', '无状态 FastAPI\nHPA 按 QPS 扩缩', opt === 0, MINT) +
          L(407, 137, 452, 137, INK, true) +
          box(454, 54, 215, 166, 'GPU 推理 Pod', 'vLLM / 探针就绪\n显存水位监控', opt === 1, HI) +
          L(669, 137, 710, 137, INK, true) +
          box(712, 74, 120, 126, 'PG / Redis\nLangfuse', '状态持久化', opt === 2, '#fef3c7');
        return wrap(s, '无状态网关与有状态 GPU 推理分离部署，配套 Readiness 探针与滚动灰度发布');
      }
      case 'queue_sched': {
        const s =
          box(34, 92, 150, 88, '高突发请求', '削峰入队', false, '#fed7aa') + L(184, 136, 232, 136, INK, true) +
          box(236, 48, 220, 76, '高优队列 (权重 2)', '付费 / 交互式', opt === 0, HI) +
          box(236, 146, 220, 76, '普通队列 (权重 1)', '防饥饿保底', opt === 1, BSOFT) +
          L(456, 86, 514, 124, INK, true) + L(456, 184, 514, 148, INK, true) +
          box(516, 92, 165, 88, 'Worker 池', '信号量控并发', opt === 2, MINT) +
          L(681, 136, 720, 136, INK, true) +
          box(722, 92, 108, 88, '幂等落库', 'ACK 确认', false, PAPER);
        return wrap(s, '有界队列 + 加权公平调度防饿死，成功持久化再 ACK 避免重启丢任务');
      }
      case 'cache_layer': {
        const s =
          box(34, 94, 150, 84, '查询请求', '带租户+版本', false, BSOFT) + L(184, 136, 230, 136, INK, true) +
          box(234, 50, 195, 72, 'L1 精确缓存', '规范化键 O(1)', opt === 0, HI) +
          box(234, 146, 195, 72, 'L2 语义缓存', '向量阈值+否定词核验', opt === 1, MINT) +
          L(429, 86, 488, 126, INK, true) + L(429, 182, 488, 146, INK, true) +
          box(492, 94, 175, 84, '版本校验网关', '新版本切换键', opt === 2, '#fef3c7') +
          L(667, 136, 706, 136, INK, true) +
          box(708, 94, 122, 84, '回源检索', 'Singleflight', false, PAPER);
        return wrap(s, '缓存键必须包含租户、权限与知识版本 —— 删除和权限撤销优先硬阻断');
      }
      case 'loop': {
        const s =
          box(72, 60, 185, 76, '1. 推理/诊断', '识别缺口', opt === 0, opt === 0 ? HI : BSOFT) +
          L(257, 98, 332, 98, INK, true) +
          box(336, 60, 185, 76, '2. 执行/修订', '受控调用', opt === 1, opt === 1 ? HI : MINT) +
          L(521, 98, 596, 98, INK, true) +
          box(600, 60, 185, 76, '3. 观察/验收', '外部证据核验', opt === 2, opt === 2 ? HI : '#fef3c7') +
          P('M 692 136 V 178 H 164 V 136', ACC, true, true, 2.5) +
          box(260, 190, 340, 48, '退出条件：证据充足 / 重复无增量 / 预算耗尽', '', false, '#fee2e2');
        return wrap(s, '所有 Agent 循环都必须由外层程序强制设置最大轮次、超时预算与去重条件');
      }
      case 'tree_dag': {
        const s =
          box(36, 102, 165, 74, '总目标分解', 'Plan DAG', true, HI) +
          L(201, 124, 278, 80, INK, true) + L(201, 154, 278, 192, INK, true) +
          box(282, 46, 200, 68, '子任务 A（并行）', '无前置依赖', opt !== 2, BSOFT) +
          box(282, 158, 200, 68, '子任务 B（并行）', '无前置依赖', opt !== 2, BSOFT) +
          L(482, 80, 560, 124, INK, true) + L(482, 192, 560, 152, INK, true) +
          box(564, 102, 250, 74, '汇总节点 C', '等待 A、B 全部就绪', opt === 2, MINT);
        return wrap(s, '用 DAG 拓扑排序调度就绪节点：无依赖并行提速，依赖满足才往下走');
      }
      case 'state_machine': {
        const s =
          box(36, 98, 155, 78, '初始化/意图', '写入 State', opt === 0, BSOFT) + L(191, 137, 232, 137, INK, true) +
          box(236, 98, 170, 78, '核心执行节点', 'Checkpoint 落库', opt === 1, HI) + L(406, 137, 452, 137, INK, true) +
          box(456, 52, 180, 68, '人工审批 HITL', '暂停等待确认', opt === 2, '#fed7aa') +
          box(456, 152, 180, 68, '条件分支完成', '幂等写入副作用', false, MINT) +
          L(636, 86, 688, 124, INK, true) + L(636, 186, 688, 148, INK, true) +
          box(690, 98, 138, 78, '终态/回放', '带版本号', false, PAPER);
        return wrap(s, '状态持久化到 Checkpoint，人工确认与恢复都带预期版本号，杜绝重复副作用');
      }
      case 'rag_pipeline': {
        const s =
          box(26, 96, 140, 82, '查询/改写', '保留错误码', opt === 0, BSOFT) + L(166, 137, 200, 137, INK, true) +
          box(204, 48, 175, 74, 'BM25 关键词', '精确词/错误码', opt === 1, HI2) +
          box(204, 148, 175, 74, '向量 ANN 召回', '语义相似匹配', opt === 1, BSOFT) +
          L(379, 85, 420, 124, INK, true) + L(379, 185, 420, 148, INK, true) +
          box(424, 96, 135, 82, 'RRF 融合', '去重合并', true, HI) + L(559, 137, 590, 137, INK, true) +
          box(594, 96, 125, 82, 'Rerank', '交叉编码重排', opt === 2, '#fed7aa') + L(719, 137, 748, 137, INK, true) +
          box(752, 96, 86, 82, '生成', '带引用', false, MINT);
        return wrap(s, '先用混合检索求全（召回），再用 Rerank 求准（重排），最后带证据生成');
      }
      case 'sys_arch': {
        const s =
          box(26, 96, 132, 82, '接入层', '鉴权 · 限流', false, BSOFT) + L(158, 137, 194, 137, INK, true) +
          box(198, 48, 185, 74, '缓存与路由', '语义缓存 · 多模型', opt === 0, HI2) +
          box(198, 148, 185, 74, '编排与队列', 'Checkpoint · 削峰', opt === 1, '#fef3c7') +
          L(383, 85, 430, 124, INK, true) + L(383, 185, 430, 148, INK, true) +
          box(434, 96, 185, 82, '检索 / 工具 / 沙箱', '权限强隔离', opt === 2, MINT) + L(619, 137, 658, 137, INK, true) +
          box(662, 96, 168, 82, '模型推理 + 监控', 'Langfuse · P95', true, HI);
        return wrap(s, '企业级 Agent 系统设计五层骨架：接入治理 → 路由缓存 → 编排持久化 → 工具安全 → 可观测闭环');
      }
      default: { // flow / compare
        const items = labels.length >= 3 ? labels : ['问题约束', '核心机制', '代码校验', '兜底验证'];
        const n = Math.min(4, items.length);
        const w = 780 / n;
        let g = '';
        for (let i = 0; i < n; i++) {
          const x = 40 + i * w;
          if (i) g += L(x - 14, 138, x + 6, 138, INK, true);
          g += box(x + 8, 92, w - 26, 92, items[i], `步骤 0${i + 1}`, i === (opt % n), i === (opt % n) ? HI : (i % 2 ? MINT : BSOFT));
        }
        return wrap(g, ch.title || '核心流程与权衡对照');
      }
    }
  }

  window.MianSiDiagrams = { render };
})();
