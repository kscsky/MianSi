# -*- coding: utf-8 -*-
"""专题 1：大模型基础原理（15 章：L01–L15）"""

CHAPTERS = [
    {
        "id": "L01",
        "title": "Transformer 完整结构",
        "question": "Transformer 由哪些核心模块组成，数据流是怎么走的？",
        "tags": ["Transformer", "RMSNorm", "SwiGLU"],
        "diagram": "transformer",
        "diagram_opts": ["完整数据流", "残差连接", "Pre-Norm vs Post-Norm"],
        "nowcoder": "大模型架构高频必问",
        "intuition": {
            "headline": "像一条装配流水线：先看清谁和谁有关，再独立深加工",
            "analogy": "把读一句话想象成开编辑会。第一步大家先坐在一起互相交流（Self-Attention），弄清“它”指代谁、“但是”转折了什么；第二步每个词回到自己工位做深度改写（FFN）。为了怕改着改着把原意改丢，每一步都保留一份草稿直接叠加上去（残差连接），并把音量统一调到一个舒适范围（LayerNorm/RMSNorm）。",
            "speech": "先感性理解 Transformer。把读一句话想成编辑部开会：每个词先拿一份草稿，第一步围成一圈互相交流，这就是自注意力，负责弄清代词和上下文关系；第二步各自回工位独立加工，这就是前馈网络 FFN。怕多层改写把原意改丢，每层外面都拉一条旁路把输入加回去，这就是残差连接；再把数值尺度稳住，就是归一化。现代大模型比如 LLaMA 和 Qwen，基本都是只留解码器 Decoder-only，把这套模块叠几十层。",
        },
        "theory": {
            "headline": "Decoder-only 四件套：Attention + FFN + Residual + Pre-Norm",
            "points": [
                "Embedding + 位置编码（现代用 RoPE）：把 token ID 变成向量并注入顺序信息",
                "Pre-RMSNorm + Causal Self-Attention：只关注当前及左侧 token，防止信息泄漏",
                "残差连接 x + Sublayer(Norm(x))：缓解梯度消失，让百层网络也能稳定训练",
                "SwiGLU FFN：gate 门控 × up 投影后再 down 投影，存储大量事实与推理映射",
            ],
            "formula": "h = x + Attn(RMSNorm(x)) ;  y = h + FFN_SwiGLU(RMSNorm(h))",
            "speech": "从理性原理看，现代主流 Decoder-only Transformer 每层有四个关键设计。第一，用 Pre-Norm 把 RMSNorm 放在子层前面，梯度通路更直，训练更稳。第二，因果自注意力加下三角掩码，保证第 i 个词只能看到 1 到 i 的词。第三，残差连接让信息直接穿透深层。第四，前馈网络从传统 ReLU 升级为 SwiGLU，用门控相乘提升表达力，而且去掉偏置项简化参数。最后接一个 LM Head 把隐藏向量投射到词表大小，用 Softmax 预测下一个 token。",
        },
        "code_demo": {
            "title": "L01_transformer_block.py",
            "code": (
                "def rms_norm(x, eps=1e-6):\n"
                "    ms = sum(v * v for v in x) / len(x)\n"
                "    scale = (ms + eps) ** -0.5\n"
                "    return [round(v * scale, 3) for v in x]\n"
                "\n"
                "x = [2.0, 4.0, 4.0, 2.0]\n"
                "nx = rms_norm(x)\n"
                "attn_out = [0.2, -0.1, 0.3, -0.2]\n"
                "h = [round(a + b, 3) for a, b in zip(x, attn_out)]\n"
                "ffn_out = [0.1 * v for v in rms_norm(h)]\n"
                "y = [round(a + b, 3) for a, b in zip(h, ffn_out)]\n"
                "print(y)"
            ),
            "steps": [
                (1, 4, "RMSNorm 缩放", "rms_norm([2.0, 4.0, 4.0, 2.0])", "先看 RMSNorm：只按均方根缩放，不再减均值，比传统 LayerNorm 更省计算"),
                (6, 7, "输入归一化", "nx", "对四维输入向量做归一化，四个数被拉到接近单位尺度"),
                (8, 9, "注意力残差", "h", "注意力输出叠加回原始输入 x，这就是残差连接，防止深层丢信息"),
                (10, 12, "FFN 残差输出", "y", "再做一次归一化、前馈变换和残差相加，得到本层输出，送往下一层"),
            ],
        },
        "answer": {
            "headline": "按“输入→注意→前馈→输出”讲清主干，用 Pre-Norm+残差收尾",
            "speech": "面试答 Transformer 结构，我按一条数据流讲：输入先经词嵌入和 RoPE 位置编码进入 N 个相同的 Decoder Block；每个 Block 里是两次 Pre-RMSNorm 加残差连接，第一次套在 Causal Self-Attention 上做跨词信息汇聚，第二次套在 SwiGLU 前馈网络上做单位置特征加工；最后再过一次 Norm 和线性 LM Head 预测下一个词的概率分布。看右边的核心代码，其实就是 h 等于 x 加注意力，y 等于 h 加前馈，非常清晰。",
            "points": [
                "先点明现代大模型多为 Decoder-only + 因果掩码",
                "说清 Pre-RMSNorm、残差连接、SwiGLU 三处演进",
                "落地到代码：两行残差公式就能把骨架讲清楚",
            ],
            "code": (
                "# 一个 Decoder Block 的极简骨架\n"
                "def block(x, mask):\n"
                "    h = x + self.attn(self.norm1(x), mask)\n"
                "    y = h + self.ffn(self.norm2(h))\n"
                "    return y"
            ),
        },
        "follow1": {
            "q": "为什么现代大模型普遍用 Pre-Norm 而不是原始论文的 Post-Norm？",
            "a": "Post-Norm 把归一化放在残差之后，反向传播时主干梯度会被 Norm 层反复缩放，深层容易梯度爆炸或消失，必须配合精细的 Warmup。Pre-Norm 把 Norm 挪进子层支路，残差主路是一条干净的恒等映射，梯度直通底层，训练几十上百层都更稳定。",
            "code": (
                "# Post-Norm（易训练不稳）\n"
                "y = norm(x + sublayer(x))\n"
                "# Pre-Norm（残差直通，主流选择）\n"
                "y = x + sublayer(norm(x))"
            ),
        },
        "follow2": {
            "q": "RMSNorm 相比 LayerNorm 少了什么，为什么效果差不多还更快？",
            "a": "LayerNorm 同时做去均值（减 mean）和方差缩放，RMSNorm 去掉了减均值操作，只用均方根做重缩放，省去一次均值统计和向量减法，在 GPU 上减少访存开销，经验上在大模型预训练中收敛质量几乎无损。",
            "code": (
                "ln  = (x - x.mean()) / sqrt(var + eps)\n"
                "rms = x / sqrt((x ** 2).mean() + eps)"
            ),
        },
    },
    {
        "id": "L02",
        "title": "Self-Attention 与缩放点积",
        "question": "模型是怎么算出“它”指代哪个词，为什么要除以根号 d_k？",
        "tags": ["Attention", "Softmax", "Scaling"],
        "diagram": "attention",
        "diagram_opts": ["等权分配", "偏向关键词", "无缩放饱和"],
        "nowcoder": "手撕 Self-Attention 必考",
        "intuition": {
            "headline": "像在图书馆找书：拿借书条对目录，按匹配度摘抄内容",
            "analogy": "句子是“猫追老鼠，它摔倒了”。“它”先拿一张问题纸条 Query 问：谁是能摔倒的名词？每个词亮出自己的标签 Key：“猫”和“老鼠”最匹配。算出匹配分数后变成百分比权重，再去把对应词的内容 Value 按比例抄过来汇总，于是“它”的向量里就装进了“猫”和“老鼠”的语义。",
            "speech": "感性上，自注意力就像查图书馆。当前词拿着问题纸条 Query，去跟每个词的索引标签 Key 做配对，谁最像就给谁高分；再用 Softmax 把分数归一化成加权比例，最后按比例把每个词的正文内容 Value 加在一起。比如“猫追老鼠，它摔倒了”，“它”对“猫”和“老鼠”的权重高，于是上下文语义就聚拢过来了。",
        },
        "theory": {
            "headline": "Q·K^T 度量相似度，√d_k 防止 Softmax 梯度消失",
            "points": [
                "三组线性投影：Q = xWq, K = xWk, V = xWv，各自学会“问什么/有什么标签/输出什么”",
                "不除以 √d_k 时，点积方差随维度 d_k 线性放大，Softmax 趋近 one-hot，梯度接近 0",
                "因果掩码把未来位置 score 置为 -∞，Softmax 后权重严格为 0",
            ],
            "formula": "Attn(Q,K,V) = softmax(Q·K^T / √d_k + Mask) · V",
            "speech": "理性看公式就是 Q 乘 K 转置，除以根号 d k，加上掩码，做 Softmax 再乘 V。为什么要除以根号 d k？假设 Q 和 K 的分量都是均值为零、方差为一的独立变量，那么点积的方差就是 d k。维度一大，比如一百二十八，分数就会很大，Softmax 会被推到极端饱和区，接近零和一，反向传播梯度几乎消失。除以根号 d k 恰好把方差拉回一。",
        },
        "code_demo": {
            "title": "L02_scaled_attention.py",
            "code": (
                "from math import exp, sqrt\n"
                "q = [1.0, 2.0]\n"
                "keys = [[1.0, 1.5], [0.0, 0.2]]\n"
                "vals = [10.0, 2.0]\n"
                "d = len(q)\n"
                "scores = [round(sum(a*b for a,b in zip(q,k))/sqrt(d), 3) for k in keys]\n"
                "mx = max(scores)\n"
                "exps = [exp(s - mx) for s in scores]\n"
                "weights = [round(e / sum(exps), 3) for e in exps]\n"
                "out = round(sum(w * v for w, v in zip(weights, vals)), 3)\n"
                "print(weights, out)"
            ),
            "steps": [
                (1, 5, "查询与键值", "d", "先定义查询向量 q、两个候选键 keys、对应值 vals，维度 d 等于 2"),
                (6, 6, "缩放点积打分", "scores", "逐个计算 q 和 k 的点积并除以根号 2，得到缩放后的相似度分数"),
                (7, 9, "稳定 Softmax", "weights", "先减去最大值防指数溢出，再归一化成加起来等于 1 的注意力权重"),
                (10, 11, "加权求和输出", "out", "用权重去乘对应的值并求和，输出更偏向高匹配的第一个词"),
            ],
        },
        "answer": {
            "headline": "三步公式 + 方差缩放原因 + 数值稳定 Softmax",
            "speech": "Self-Attention 本质是内容寻址：把输入线性投影成 Q、K、V，先用 Q 和 K 转置算相关性分数，除以根号 d k 把点积方差稳在 1 左右防止 Softmax 饱和梯度消失，加上因果 Mask 屏蔽未来词，归一化后对 V 加权求和。右边代码展示了带减最大值防溢出的完整手写流程。",
            "points": [
                "说清 Q/K/V 各自语义角色与矩阵形状",
                "定量说明除以 √d_k 的方差推导",
                "提一嘴减 max 防 exp 溢出的工程细节",
            ],
            "code": (
                "scores = (q @ k.T) / sqrt(d_k)\n"
                "scores = scores.masked_fill(mask == 0, -1e9)\n"
                "weights = softmax(scores - scores.max(dim=-1, keepdim=True))\n"
                "out = weights @ v"
            ),
        },
        "follow1": {
            "q": "为什么不直接用一套矩阵而要分别投影出 Q、K、V？",
            "a": "直接用原始 x 做点积会产生对称矩阵，自己和自己永远相似度最高，缺乏“非对称关注”能力。分开投影后，Query 可以学语法依存提问，Key 学词性/实体标签，Value 只携带真正要传递的语义，表达自由度高很多。",
            "code": (
                "# 对称点积限制表达\n"
                "x @ x.T   # 自身权重天然偏高\n"
                "# 非对称投影解耦\n"
                "(x @ Wq) @ (x @ Wk).T"
            ),
        },
        "follow2": {
            "q": "计算长度 n 的自注意力，时间和显存复杂度是多少？",
            "a": "Q·K^T 产出 n×n 的注意力矩阵，因此标准实现的时间复杂度和显存复杂度都是 O(n²·d) 和 O(n²)。序列长度翻倍，计算量变四倍，这也是后续要引入 FlashAttention、滑窗和稀疏注意力的根本原因。",
            "code": (
                "# shape: q,k,v = (n, d)\n"
                "S = q @ k.T   # 产生 (n, n) 中间矩阵 -> O(n^2) 显存"
            ),
        },
    },
    {
        "id": "L03",
        "title": "Multi-Head Attention 多头注意力",
        "question": "为什么要拆成多个头，直接用一个大维度头不行吗？",
        "tags": ["MHA", "多头注意力", "子空间"],
        "diagram": "attention_heads",
        "diagram_opts": ["1 个大头", "4 个专职头", "拼接投影 Wo"],
        "nowcoder": "Transformer 核心原理题",
        "intuition": {
            "headline": "像一个 8 人专家团读合同，每人只盯自己最擅长的维度",
            "analogy": "让一个人同时检查错别字、日期冲突、违约金额和指代关系，容易顾此失彼，最后注意力权重会被平均稀释。拆成多个头就像派 8 个专员：有人专看主谓宾，有人专盯代词指代，有人专看前后数字，最后把大家的结论拼在一起开会汇总（W_o）。",
            "speech": "感性理解多头注意力：一份长合同只让一个人看，很容易漏掉细节。拆成八个头就是八个专员各盯各的：一号专看语法主谓宾，二号专找代词指代，三号专对金额和日期。每个专员拿到的关注分布互相独立，最后再把八份报告拼在一起做一次汇总投影。",
        },
        "theory": {
            "headline": "总计算量几乎不变，表达能力从单一分布升级为多子空间并行",
            "points": [
                "将 d_model 均分为 H 个头，每头维度 d_head = d_model / H",
                "单头只能产生一种权重分布，易出现关注点互相竞争稀释",
                "多头拼接 Concat 后乘 W_o 完成跨头信息融合，总参数量仍接近 4·d_model²",
            ],
            "formula": "MHA(X) = Concat(head_1, ..., head_H) · W_o,  d_k = d_model / H",
            "speech": "理性看，多头注意力把 d model 均分成 H 个子空间，每头维度是 d model 除以 H。虽然拆成了多头，但总参数量和计算量跟单头大维度几乎一致。关键收益在于：单个 Softmax 只能学一种注意力模式，而多个独立的 Softmax 可以同时关注局部语法和长距语义，最后通过拼接再乘 W o 完成跨头信息融合。",
        },
        "code_demo": {
            "title": "L03_multi_head_split.py",
            "code": (
                "x = [1, 2, 3, 4, 5, 6, 7, 8]\n"
                "num_heads = 4\n"
                "d_head = len(x) // num_heads\n"
                "heads = [x[i*d_head:(i+1)*d_head] for i in range(num_heads)]\n"
                "# 模拟每个头独立缩放处理\n"
                "proc = [[v * (idx + 1) for v in h] for idx, h in enumerate(heads)]\n"
                "merged = [v for h in proc for v in h]\n"
                "params_mha = 4 * len(x) * len(x)\n"
                "print(d_head, merged, params_mha)"
            ),
            "steps": [
                (1, 3, "拆分头维度", "d_head", "总维度 8 拆成 4 个头，每个头的维度 d_head 恰好是 2"),
                (4, 4, "子空间视图", "heads", "向量被切分为 4 组独立子空间，互不干扰"),
                (6, 6, "并行独立计算", "proc", "每个头独立做注意力与权重聚焦，可以并发执行"),
                (7, 9, "拼接与参数量", "merged", "再拼回 8 维向量送入 W_o 融合，总参数量仍是 4d²"),
            ],
        },
        "answer": {
            "headline": "单头易稀释、多头并行子空间，参数量不变但表达更丰富",
            "speech": "多头注意力的核心不是堆参数，而是把 d_model 拆成 H 个独立子空间并行算 Attention。单头只有一个 Softmax 分布，很难同时捕捉语法位置、代词指代和长程语义；多头让不同头专注不同模式，最后 Concat 再过 W_o 矩阵做跨头混合，总计算量跟单头差不多。代码里就是 reshape 切分维度、各自算注意力，再 transpose 拼回去。",
            "points": [
                "强调切分维度后参数量与总算力基本不变",
                "说明不同头学习不同关系模式（局部/长距/指代）",
                "用 reshape+transpose 讲清工程实现形状变换",
            ],
            "code": (
                "# (B, T, D) -> (B, H, T, d_k)\n"
                "q = Wq(x).view(B, T, H, d_k).transpose(1, 2)\n"
                "attn = softmax(q @ k.transpose(-2,-1) / sqrt(d_k)) @ v\n"
                "out = Wo(attn.transpose(1, 2).contiguous().view(B, T, D))"
            ),
        },
        "follow1": {
            "q": "多头里的某些头在推理时真的有用吗，能不能剪枝？",
            "a": "研究发现部分注意力头存在冗余（比如总盯第一个词的 attention sink 头或重复局部头），但强行剪掉太多头会在长文本或复杂推理任务上掉点。工业界更倾向保留足够 Q 头、压缩 KV 头（GQA），既保表达又省显存。",
            "code": (
                "# 冗余头评估思路：屏蔽第 h 个头看评测集损失增量\n"
                "delta = eval_loss(disable_head=h) - base_loss"
            ),
        },
        "follow2": {
            "q": "W_o 投影矩阵能不能省掉？",
            "a": "不能。如果省掉 W_o，各头只是把各自算出的切片拼在一起，头与头之间的特征永远无法在同一个隐藏维度上互相交互，表达力会明显下降。W_o 负责把 H 个子空间的观察结果重新线性组合成统一表征。",
            "code": (
                "# 没有 Wo：各头通道孤立\n"
                "out = concat(heads)       # 仅拼接\n"
                "# 有 Wo：跨头特征混合\n"
                "out = concat(heads) @ Wo"
            ),
        },
    },
    {
        "id": "L04",
        "title": "MHA、MQA、GQA 对比与显存账本",
        "question": "为什么要从 MHA 演进到 MQA 和 GQA？",
        "tags": ["MHA", "MQA", "GQA", "KV Cache"],
        "diagram": "attention_heads",
        "diagram_opts": ["MHA 一一对应", "GQA 分组共享", "MQA 全部共享"],
        "nowcoder": "2025-2026 大模型一面必考",
        "intuition": {
            "headline": "32 个记者采访：每人各记一本笔记，还是每 4 人共用一本？",
            "analogy": "MHA 是 32 个记者每人独自带一本厚厚的会议纪要（KV Cache），显存很快爆满；MQA 极端一点，32 个人全共用 1 本纪要，最省纸但细节容易漏；GQA 是折中方案：每 4 个记者分成一组共用 1 本纪要，总共只要 8 本，既省了 75% 的纸，又几乎不影响采访质量。",
            "speech": "先感性看这三兄弟。把三十个查询头想成三十个记者，KV Cache 就是会议纪要本。MHA 是每人一本，写得最全但背包重得走不动；MQA 是所有人共用一本，背包超轻但容易漏掉不同视角；GQA 就是折中：每组四个人共用一本笔记，背包瞬间轻了四分之三，报道质量却几乎不掉。这也是 LLaMA-3 和 Qwen 系列的默认选择。",
        },
        "theory": {
            "headline": "GQA 在精度与 KV Cache 显存带宽间取得最佳平衡",
            "points": [
                "MHA：H_kv = H_q，表达力最强，但长上下文 Decode 阶段 KV 显存带宽瓶颈最重",
                "MQA：H_kv = 1，显存降为 1/H_q，但易损失多视角特征、训练偶发不稳定",
                "GQA：1 < H_kv < H_q，每组 H_q/H_kv 个 Q 头共享一套 KV，兼容 FlashAttention",
            ],
            "formula": "KV显存 = 2 × L × H_kv × d_h × seq_len × batch × bytes",
            "speech": "从理性账本看，推理 Decode 阶段是显存带宽受限。KV Cache 大小正比于 KV 头数 H kv。假设 32 层、每头 128 维、序列 8192、FP16 两字节：MHA 有 32 个 KV 头，单条请求就要 2 GiB；改成 8 组的 GQA，立刻降到 512 MiB，省下四分之三；MQA 降到 64 MiB，但精度损失更明显。所以 GQA 成了当前开源大模型的黄金折中。",
        },
        "code_demo": {
            "title": "L04_gqa_memory.py",
            "code": (
                "def kv_mib(layers, kv_heads, d_head, seq_len, bytes_per=2):\n"
                "    total_bytes = 2 * layers * kv_heads * d_head * seq_len * bytes_per\n"
                "    return round(total_bytes / (1024 ** 2), 1)\n"
                "\n"
                "mha = kv_mib(32, 32, 128, 8192)\n"
                "gqa = kv_mib(32, 8, 128, 8192)\n"
                "mqa = kv_mib(32, 1, 128, 8192)\n"
                "ratio = round(1 - gqa / mha, 2)\n"
                "print(mha, gqa, mqa, ratio)"
            ),
            "steps": [
                (1, 3, "显存公式函数", "kv_mib(1, 1, 1, 1)", "公式前面乘 2 是因为同时缓存 Key 和 Value，最后除以 1024 平方转成 MiB"),
                (5, 5, "MHA 32头占用", "mha", "32 层、32 个 KV 头、8K 长度在 FP16 下单条序列就要吃掉 2 GiB"),
                (6, 7, "GQA 与 MQA 对比", "(gqa, mqa)", "GQA 8 组降到 512 MiB，MQA 单头降到 64 MiB"),
                (8, 9, "节省比例", "ratio", "GQA 直接砍掉 75% 的 KV Cache 显存，并发上限立竿见影翻四倍"),
            ],
        },
        "answer": {
            "headline": "三句话对比 + 显存公式 + repeat_kv 实现锚点",
            "speech": "MHA 每个 Q 头独占一对 KV，效果最好但 KV Cache 最大；MQA 所有 Q 头共用一对 KV，最省显存但容易掉点；GQA 是折中，把 Q 头分成 G 组，组内共享 KV，像 LLaMA-3-8B 就是 32 个 Q 头配 8 个 KV 头，显存直接降 75%，效果基本追平 MHA。代码里核心就是把 K 和 V 沿头维度 repeat 或广播到与 Q 同形再做点积。",
            "points": [
                "清晰区分 H_q 与 H_kv 的映射关系",
                "给出单序列 KV 显存估算公式及 75% 压缩比例",
                "指出 GQA 核心价值在于提升 Decode 并发吞吐",
            ],
            "code": (
                "# K, V 形状 (B, H_kv, T, d_h) -> 广播匹配 H_q\n"
                "rep = H_q // H_kv\n"
                "k = k.repeat_interleave(rep, dim=1)\n"
                "v = v.repeat_interleave(rep, dim=1)\n"
                "out = sdpa(q, k, v)"
            ),
        },
        "follow1": {
            "q": "GQA 既然省显存，那它能直接减小训练好的 MHA 权重吗？",
            "a": "不能直接零成本切换，但可以通过 uptraining（均值池化每组的 KV 权重再做少量继续预训练）从 MHA 平滑转换到 GQA，通常只花原预训练约 5% 的算力就能恢复接近 MHA 的效果。",
            "code": (
                "# MHA -> GQA uptraining 权重初始化\n"
                "wk_gqa = wk_mha.view(G, H_q//G, d_h, D).mean(dim=1)"
            ),
        },
        "follow2": {
            "q": "除了 GQA，DeepSeek 提出的 MLA（多头潜在注意力）又进一步做了什么？",
            "a": "MLA 不止减少 KV 头数，而是把 K、V 一起低秩压缩成一个小潜在向量 c_kv 存进 Cache，推理时通过矩阵吸收技巧省掉解压开销，KV Cache 甚至能比 GQA 再小一个数量级。",
            "code": (
                "# 传统缓存 K 和 V；MLA 仅缓存压缩后的低秩向量 c_kv\n"
                "c_kv = x @ W_down_kv   # 维度远小于 H_kv * d_h"
            ),
        },
    },
    {
        "id": "L05",
        "title": "RoPE 旋转位置编码",
        "question": "什么是 RoPE？为什么它能用绝对编码的方式算出相对位置？",
        "tags": ["RoPE", "位置编码", "外推"],
        "diagram": "rope",
        "diagram_opts": ["相对距离 1", "相对距离 3", "YaRN 外推"],
        "nowcoder": "大模型位置编码绝对高频",
        "intuition": {
            "headline": "两根表针各自按位置转角度，夹角只取决于它们差了几格",
            "analogy": "把词向量想象成时钟上的表针。第 m 个词的指针顺时针转 m 格，第 n 个词转 n 格。你去量两根表针之间的夹角（点积），根本不用管现在是 3 点和 5 点，还是 8 点和 10 点，只要相差 2 格，夹角永远一模一样！这就是“用绝对旋转得到相对位置”。",
            "speech": "感性上把 RoPE 想成两根时钟表针。第 m 个词旋转 m 个角度，第 n 个词旋转 n 个角度。点积衡量的是两根指针的夹角，你会发现三点和五点的夹角，跟八点和十点的夹角完全一样，只取决于相对差值 m 减 n。既不用存巨大的相对位置偏置表，又能天然感知词间距。",
        },
        "theory": {
            "headline": "二维平面旋转正交变换：R(m)^T · R(n) = R(n - m)",
            "points": [
                "将向量每两维配成一对复数，乘以 e^(i·m·θ_j) 完成位置旋转",
                "仅作用在 Q 和 K 上，不旋转 V；内积结果天然只依赖相对距离 (n - m)",
                "低频维度周期长负责远程语义，高频维度周期短负责局部语法，配合 NTK/YaRN 可外推到 128K",
            ],
            "formula": "⟨R_m q, R_n k⟩ = q^T R_{n-m} k,   θ_j = base^(-2j/d)",
            "speech": "理性推导非常优美：二维旋转矩阵满足正交群性质，R m 的转置乘 R n 严格等于 R n 减 m。所以虽然我们在第 m 个词上只乘了绝对位置 m 的旋转矩阵，但 Q 和 K 做点积时，绝对位置自动消掉，只剩下相对距离 n 减 m。不同维度用不同频率的基数 base，高频看相邻词，低频看长距离。想把 4K 扩到 128K，就用 NTK 或 YaRN 调整 base 和频率缩放。",
        },
        "code_demo": {
            "title": "L05_rope_relative.py",
            "code": (
                "from math import cos, sin\n"
                "def rope2d(v, pos, theta=0.5):\n"
                "    a = pos * theta\n"
                "    return [v[0]*cos(a) - v[1]*sin(a), v[0]*sin(a) + v[1]*cos(a)]\n"
                "dot = lambda u, v: round(sum(a*b for a, b in zip(u, v)), 4)\n"
                "\n"
                "q, k = [1.0, 0.5], [0.6, 0.8]\n"
                "s_3_5 = dot(rope2d(q, 3), rope2d(k, 5))\n"
                "s_8_10 = dot(rope2d(q, 8), rope2d(k, 10))\n"
                "s_3_9 = dot(rope2d(q, 3), rope2d(k, 9))\n"
                "print(s_3_5, s_8_10, s_3_5 == s_8_10, s_3_9)"
            ),
            "steps": [
                (1, 4, "二维旋转函数", "rope2d([1.0, 0.5], 0)", "给定二维向量和位置 pos，乘上旋转角 pos * theta 完成坐标旋转"),
                (7, 8, "位置 3 和 5 内积", "s_3_5", "先把 q 转到位置 3、k 转到位置 5，再算两者点积"),
                (9, 9, "位置 8 和 10 内积", "s_8_10", "整体往后挪五格，转到位置 8 和 10 再算点积"),
                (10, 11, "相对位置不变性", "s_3_5 == s_8_10", "两次点积严格相等！改成位置 3 和 9，相对距离变了，结果才变"),
            ],
        },
        "answer": {
            "headline": "绝对旋转实现相对内积 + 远程衰减 + 长文本外推方法",
            "speech": "RoPE 把 Q 和 K 的每两维看成一个复数，按位置 m 乘上不同频率的旋转矩阵。因为旋转矩阵正交，R_m 转置乘 R_n 等于 R_(n-m)，所以点积里只剩相对位置。它还能无缝兼容 KV Cache 和 FlashAttention，不会破坏矩阵结构。要扩上下文时，常用增大 RoPE base、NTK-aware 缩放或 YaRN。右边代码十行就证明了位置 (3,5) 和 (8,10) 点积完全相等。",
            "points": [
                "明确只旋转 Q 和 K，不改变 V",
                "说明正交性质 R_m^T · R_n = R_(n-m)",
                "补充 base/NTK/YaRN 的长上下文外推手段",
            ],
            "code": (
                "def apply_rope(x, cos, sin):\n"
                "    x1, x2 = x[..., ::2], x[..., 1::2]\n"
                "    rx = torch.stack([x1*cos - x2*sin, x1*sin + x2*cos], dim=-1)\n"
                "    return rx.flatten(-2)"
            ),
        },
        "follow1": {
            "q": "直接把训练 4K 的模型拿去推理 32K 会发生什么？怎么外推？",
            "a": "模型从未见过超出 4K 范围的旋转角度组合，注意力分数分布崩溃导致乱码或遗忘。常见解法有：线性插值 PI（把位置压缩回训练区间）、NTK-aware 缩放（拉大 base 让低频放慢、高频保分辨）、YaRN（分频段插值并加温度修正）。",
            "code": (
                "# NTK-aware 核心：放大基数 base\n"
                "base_new = base * (scale ** (d / (d - 2)))"
            ),
        },
        "follow2": {
            "q": "为什么 RoPE 可以跟 KV Cache 完美配合？",
            "a": "因为每个历史 token 的 K 向量在进入 Cache 前已经完成了它自己位置 pos 的旋转，后续生成新 token 时，这些历史 K 不需要因为序列变长而重新旋转或重算。",
            "code": (
                "# Prefill/Decode 时仅对新位置 pos 的 k 旋转一次后入库\n"
                "k_rot = apply_rope(k, cos[pos], sin[pos])\n"
                "kv_cache.append(k_rot, v)"
            ),
        },
    },
    {
        "id": "L06",
        "title": "FlashAttention 分块优化",
        "question": "FlashAttention 明明没有减少计算量，为什么却快好几倍还省显存？",
        "tags": ["FlashAttention", "SRAM", "Tiling"],
        "diagram": "flash_attn",
        "diagram_opts": ["标准 HBM 往返", "分块 SRAM 驻留", "Online Softmax"],
        "nowcoder": "推理与底层优化高频题",
        "intuition": {
            "headline": "厨师炒菜别每切一根菜就跑一趟冷库，一次搬一筐放案板上",
            "analogy": "GPU 的 HBM 大显存像地下冷库，容量大但跑一趟特别慢；SRAM 像手边的小案板，特别快但放不下整桌菜。标准 Attention 每次都要把巨大的 n×n 成绩单搬回冷库写一次、再搬回案板做 Softmax、再搬回冷库。FlashAttention 把菜切成小块（Tiling），在案板上直接边算 Softmax 边汇总，从头到尾不让 n×n 大表进冷库。",
            "speech": "感性上把 HBM 显存想成很远的冷库，把 SRAM 片上缓存想成手边的案板。标准注意力之所以慢，不是算术难，而是频繁跑冷库：算出 n 乘 n 大矩阵写回冷库，读出来做 Softmax 再写回去。FlashAttention 用分块思想，把 Q、K、V 切成小块搬到案板上，边算边更新局部最大值和分母，压根不把那张 n 乘 n 的大表存回显存。",
        },
        "theory": {
            "headline": "IO-Aware 算子融合：显存从 O(n²) 降到 O(n)，瓶颈从访存转向计算",
            "points": [
                "Tiling 分块：将 Q、K、V 拆成适合 SRAM 大小的 Block 循环加载",
                "Online Softmax：维护滚动最大值 m 和归一化因子 l，合并新块时只需指数修正",
                "反向传播不存 n×n 注意力矩阵，仅存 logsumexp，重计算换 HBM IO 反而更快",
            ],
            "formula": "m_new = max(m, m_blk);  l_new = l·e^(m-m_new) + l_blk·e^(m_blk-m_new)",
            "speech": "理性看，FlashAttention 的精髓是 IO 感知与在线 Softmax。通过把整个注意力过程融合成一个 CUDA Kernel，不落盘 n 乘 n 中间矩阵，HBM 读写量大幅减少，显存复杂度从 O(n 平方) 降到 O(n)。Online Softmax 靠维护滚动最大值 m 和指数累加和 l，每来一块新数据就按差值指数修正旧结果，数值上跟全局 Softmax 严格等价。",
        },
        "code_demo": {
            "title": "L06_online_softmax.py",
            "code": (
                "from math import exp\n"
                "scores = [1.0, 3.0, 2.0, 4.0]\n"
                "# 标准全局 Softmax\n"
                "gm = max(scores)\n"
                "std_l = round(sum(exp(x - gm) for x in scores), 4)\n"
                "# 分两块 Online Softmax（不一次看到全序列）\n"
                "m, l = -1e9, 0.0\n"
                "for blk in (scores[:2], scores[2:]):\n"
                "    bm = max(blk)\n"
                "    nm = max(m, bm)\n"
                "    l = l * exp(m - nm) + sum(exp(x - nm) for x in blk)\n"
                "    m = nm\n"
                "print(std_l, round(l, 4), abs(std_l - l) < 1e-3)"
            ),
            "steps": [
                (1, 5, "标准全局基准", "std_l", "全局 Softmax 先看完四个分数得到最大值 4，算出归一化分母"),
                (7, 7, "初始化滚动变量", "(m, l)", "m 初始化为负无穷、l 初始化为零，模拟 SRAM 一次只装得下一小块"),
                (8, 12, "滚动更新 m 和 l", "round(l, 4)", "每来新块就更新最大值 nm，用 e^(m-nm) 修正旧分母再累加上新块"),
                (13, 13, "数学严格等价", "abs(std_l - l) < 1e-3", "最终分母与全局计算完全一致，但全程不需要保存整张分数矩阵"),
            ],
        },
        "answer": {
            "headline": "减少 HBM 读写 + Online Softmax + 反向重计算",
            "speech": "FlashAttention 是典型的 IO-Aware 算法：FLOPs 没少甚至因重计算略增，但长序列 Attention 真正卡在 HBM 显存带宽。它通过 Tiling 把 Q、K、V 切成小块放进高速 SRAM，用 Online Softmax 维护滚动最大值和分母实现分块等价计算，不写回 n×n 中间矩阵，显存从 O(n²) 降到 O(n)，速度通常提升 2 到 4 倍。代码核心就是那两行滚动缩放公式。",
            "points": [
                "明确瓶颈是 HBM 访存带宽而非 FLOPs",
                "讲出 Tiling 与 Online Softmax 两个关键原语",
                "补充反向传播用重计算换显存读写",
            ],
            "code": (
                "# Online Softmax 更新输出累加器 acc\n"
                "nm = max(m, blk_max)\n"
                "alpha = exp(m - nm)\n"
                "acc = acc * alpha + exp(blk_S - nm) @ V_blk\n"
                "l = l * alpha + exp(blk_S - nm).sum(-1)"
            ),
        },
        "follow1": {
            "q": "FlashAttention 是近似算法还是精确算法？",
            "a": "是严格数学等价的精确算法！仅因为浮点加法顺序改变会有极小舍入误差（1e-3~1e-5 级），不会像稀疏注意力或低秩近似那样损失长距离信息。",
            "code": (
                "# 精确性验证：仅存在浮点舍入差异\n"
                "assert torch.allclose(flash_out, ref_out, atol=1e-2)"
            ),
        },
        "follow2": {
            "q": "FlashAttention-2 和 -3 分别又优化了什么？",
            "a": "FA-2 优化了并行度（按序列长度和头维度拆分 Warp）和减少非矩阵乘运算，并把外循环改成 Q 块、内循环 K/V 块降低原子读写；FA-3 针对 Hopper GPU 引入异步 TMA、Warp 专门化以及 FP8 低精度流水线重叠。",
            "code": (
                "# FA-2 循环顺序：外循环 Q，内循环 K/V（每块仅写回一次 O）\n"
                "for q_blk in Q_blocks:\n"
                "    for kv_blk in KV_blocks: update(acc, q_blk, kv_blk)"
            ),
        },
    },
    {
        "id": "L07",
        "title": "KV Cache 与 Prefix Caching",
        "question": "为什么首字慢，后面吐字快？System Prompt 还能重复缓存吗？",
        "tags": ["KV Cache", "Prefix Cache", "TTFT"],
        "diagram": "kv_cache",
        "diagram_opts": ["无缓存全量重算", "开启 KV Cache", "前缀共享复用"],
        "nowcoder": "LLM 推理必考基础",
        "intuition": {
            "headline": "写作文时，每加一个新字不用把前 500 字重新默写一遍",
            "analogy": "没有 KV Cache，生成第 101 个字要把前 100 个字全部重新过一遍网络算 K 和 V，写完一篇文章累瘫。开启 KV Cache 就像把前 100 个字算好的笔记贴在白板上，新词只算自己那一行，直接去查白板就行。如果所有用户的开头都是同一段 2000 字的系统提示词，Prefix Caching 直接让大家共享同一份白板！",
            "speech": "感性上把自回归生成想成写长作文。没有缓存，每写一个新词都要把前面所有词重算一遍；开启 KV Cache 就是把算过的历史 K 和 V 存在白板上，每一步只算最新那个词。如果一千个请求开头都有同一段系统提示词，Prefix Caching 还能把这段公共前缀也缓存共享，首字延迟直接砍掉一大截。",
        },
        "theory": {
            "headline": "以显存换算力：Decode 每步从 O(n²) 降到 O(n)",
            "points": [
                "由于因果掩码，历史 token 的 K、V 不会随新 token 改变，天然可缓存",
                "Q 无需缓存，每步只需计算当前新 token 的 q_t 与全部历史 K_1..t 点积",
                "Prefix Caching 对相同前缀块做哈希匹配，大幅降低多轮对话与长 System Prompt 的 TTFT",
            ],
            "formula": "无缓存总计算 ~ O(n³) ;  有 KV Cache 总计算 ~ O(n²)",
            "speech": "理性分析，因为有因果掩码，历史位置看不到未来，所以它们的 K 和 V 算完一次就永久不变。注意 Q 不需要缓存，因为只有当前最新词需要发问。开启 KV Cache 后，生成 n 个词的总注意力计算量从 O(n 三次方) 降到 O(n 平方)，代价是持续占用显存。Prefix Caching 则是把相同前缀的物理块做哈希索引，实现跨请求复用。",
        },
        "code_demo": {
            "title": "L07_kv_cache_ops.py",
            "code": (
                "prompt = 100\n"
                "gen = 20\n"
                "# 无缓存：每吐 1 个新字都要重算整个历史长度\n"
                "no_cache = sum(prompt + t for t in range(gen))\n"
                "# 有 KV Cache：Prefill 算一次 prompt，Decode 每次只算 1\n"
                "with_cache = prompt + gen\n"
                "# Prefix Cache 命中 80 token 公共前缀\n"
                "prefix_cache = (prompt - 80) + gen\n"
                "speedup = round(no_cache / with_cache, 1)\n"
                "print(no_cache, with_cache, prefix_cache, speedup)"
            ),
            "steps": [
                (1, 2, "输入与生成长度", "prompt + gen", "假设提示词 100 个 token，需要连续生成 20 个新 token"),
                (4, 4, "无缓存重算量", "no_cache", "没有缓存的话，每步都重算全部上下文，累计要算 2190 个 token"),
                (6, 6, "开启 KV Cache", "with_cache", "Prefill 一次处理 100，后面 Decode 每次只算 1，合计只要 120"),
                (8, 10, "前缀复用与加速比", "(prefix_cache, speedup)", "计算量直接降为 1/18.2；若再命中 80 个公共前缀，只需要算 40"),
            ],
        },
        "answer": {
            "headline": "因果掩码保证历史不变 + 只存 KV 不存 Q + 前缀复用",
            "speech": "KV Cache 的本质是空间换时间。因为 Decoder 有因果掩码，历史 token 的 K、V 不受后续生成影响，所以每一步 Decode 只算新词的 Q、K、V，把 K、V 追加进缓存，再用新 Q 去查全部历史 KV，不用重算历史投影。注意 Q 不用缓存。如果多个请求共享 System Prompt 或多轮历史，再叠加 Prefix Caching 哈希复用块，能大幅降低首字延迟 TTFT。",
            "points": [
                "强调为什么不缓存 Q（历史位置不再发问）",
                "定量给出无缓存与有缓存的计算量对比",
                "顺带点出 KV Cache 过大带来的显存碎片问题引出 vLLM",
            ],
            "code": (
                "def decode_step(x_new, cache_k, cache_v):\n"
                "    q, k, v = proj_qkv(x_new)      # 仅计算 1 个 token\n"
                "    cache_k = concat(cache_k, k)\n"
                "    cache_v = concat(cache_v, v)\n"
                "    return attn(q, cache_k, cache_v), cache_k, cache_v"
            ),
        },
        "follow1": {
            "q": "为什么 KV Cache 只能缓存 K、V，而不能缓存注意力输出或 Q？",
            "a": "历史 token 的 Q 不会再和未来 token 交互（有因果掩码），且注意力输出是历史位置自己的结果，不会被新 token 直接复用；新 token 必须用自己的 Q 重新查询全部历史 K 来加权汇聚全部历史 V。",
            "code": (
                "# 新词只需要 q_t，不需要 q_1..q_{t-1}\n"
                "score_t = q_t @ K_all.T   # K_all 来自 cache"
            ),
        },
        "follow2": {
            "q": "多租户场景使用 Prefix Caching 会不会泄露隐私？",
            "a": "会！如果仅按文本内容哈希而不隔离租户或权限，可以通过首字延迟差异做侧信道探测（确认某租户是否刚发过相同敏感文本）。线上应将租户 ID 或权限域纳入缓存键，或仅对公共系统提示词共享。",
            "code": (
                "cache_key = sha256(f'{tenant_id}:{block_tokens}')"
            ),
        },
    },
    {
        "id": "L08",
        "title": "Prefill 与 Decode 两阶段特征",
        "question": "为什么推理优化要区分 Prefill 和 Decode？什么是 PD 分离？",
        "tags": ["Prefill", "Decode", "TTFT", "TPOT"],
        "diagram": "prefill_decode",
        "diagram_opts": ["Prefill 算力瓶颈", "Decode 带宽瓶颈", "PD 分离架构"],
        "nowcoder": "2025-2026 推理部署高频",
        "intuition": {
            "headline": "Prefill 是批改整份试卷，Decode 是一字一句打字",
            "analogy": "你把 5000 字长文档丢给大模型，Prefill 阶段像老师一口气并行阅读整篇文章，CPU/GPU 算力拉满，决定你多久看到第一个字（TTFT）。之后 Decode 阶段是一个字一个字往外吐，每吐一个字都要把整套几十 GB 的权重从显存搬一遍，算力几乎闲着、全在等搬运，决定出字速度（TPOT）。",
            "speech": "感性上看，大模型回答一次问题分成两段完全不同的活。第一段叫 Prefill 预填充，就像老师一口气把整篇长作文读完，可以高度并行，吃的是算力，决定首字延迟 TTFT；第二段叫 Decode 解码，是一个字一个字往外蹦，每吐一个字都得把模型权重和 KV Cache 重新读一遍，算力闲得很，卡死在显存带宽，决定出字间隔 TPOT。",
        },
        "theory": {
            "headline": "Compute-bound vs Memory-bound：算术强度相差上百倍",
            "points": [
                "Prefill：矩阵-矩阵乘（GEMM），算术强度高，主导 TTFT",
                "Decode：矩阵-向量乘（GEMV），每生成一个 token 需读完整权重+KV，主导 TPOT/吞吐",
                "PD 分离（Prefill-Decode Disaggregation）：长 Prefill 不再抢占正在吐字的 Decode 实例，消除尾延迟毛刺",
            ],
            "formula": "TTFT ≈ T_queue + T_prefill ;  TPOT ≈ (模型权重字节 + KV字节) / 显存带宽",
            "speech": "理性算一笔账：Prefill 是矩阵乘矩阵，一个权重被成千上万个输入 token 共享，是计算受限；Decode 是矩阵乘向量，每读一个参数只做一次乘加，是显存带宽受限。所以把它们混在同一批里跑，一个突发的 8K 长请求做 Prefill 会瞬间卡住其他正在 Decode 的用户的出字体验。PD 分离就是用两池机器各干各的，通过高速 RDMA/NVLink 传 KV Cache。",
        },
        "code_demo": {
            "title": "L08_pd_roofline.py",
            "code": (
                "params_b = 8          # 8B 模型，FP16 约 16 GB\n"
                "weight_gb = params_b * 2\n"
                "bw_gbps = 2000        # 显存带宽 2 TB/s\n"
                "# Decode 单请求理论最短每字延迟（只算读权重）\n"
                "min_tpot_ms = round(weight_gb / bw_gbps * 1000, 1)\n"
                "# 提高 batch_size 到 32，读一次权重服务 32 人\n"
                "batch = 32\n"
                "arith_intensity = batch  # FLOPs/byte 近似按 batch 线性上升\n"
                "print(weight_gb, min_tpot_ms, arith_intensity)"
            ),
            "steps": [
                (1, 3, "硬件与权重假设", "weight_gb", "8B 参数 FP16 约 16 GB，假设 GPU 显存带宽为 2000 GB/s"),
                (5, 5, "单请求理论 TPOT", "min_tpot_ms", "每吐 1 个字至少读完 16 GB 权重，理论下限约 8 毫秒，还没算 KV Cache"),
                (7, 8, "Batch 提升算术强度", "arith_intensity", "把 32 个请求拼批后，同样读一次权重服务 32 个人，算术强度涨 32 倍"),
                (9, 9, "吞吐与延迟权衡", "(min_tpot_ms, arith_intensity)", "这就是为什么 Decode 要靠 Continuous Batching 拉高显存利用率"),
            ],
        },
        "answer": {
            "headline": "讲清两阶段瓶颈差异、指标对应与 PD 分离收益",
            "speech": "Prefill 一次性并行处理全部输入 Prompt，属于计算密集型 GEMM，决定首字时间 TTFT；Decode 每次只算 1 个新 token，属于显存带宽密集型 GEMV，决定单字间隔 TPOT。优化 Prefill 靠 FlashAttention、Prefix Caching 和 Tensor 并行；优化 Decode 靠 GQA、量化和增大 Batch。线上大流量还可以做 PD 分离，防止长输入 Prefill 阻塞正在流式输出的 Decode 请求。",
            "points": [
                "精准对应 Prefill↔TTFT↔Compute-bound 与 Decode↔TPOT↔Memory-bound",
                "解释为什么增大 Batch 能显著提升 Decode 吞吐",
                "说出 PD 分离如何消除长输入导致的出字卡顿",
            ],
            "code": (
                "# 指标拆解\n"
                "ttft = first_token_ts - request_start_ts   # 主看 Prefill + 排队\n"
                "tpot = (end_ts - first_token_ts) / max(1, out_tokens - 1)"
            ),
        },
        "follow1": {
            "q": "Chunked Prefill（分块预填充）在不拆两池机器的情况下怎么缓解卡顿？",
            "a": "把超长 Prompt 的 Prefill 切成固定 token 数的小块（如 512），每块和正在运行的 Decode token 拼进同一个 batch 调度。这样长请求不再独占整卡几个百毫秒，Decode 的 TPOT 曲线变得平稳很多。",
            "code": (
                "# 单次调度预算 512 token = 20 个 decode + 492 个 prefill\n"
                "batch_tokens = decode_reqs + prefill_chunk[:512 - len(decode_reqs)]"
            ),
        },
        "follow2": {
            "q": "PD 分离最核心的工程瓶颈是什么？",
            "a": "KV Cache 的跨机传输带宽和调度均衡。一条长请求在 Prefill 实例算完几百 MB 的 KV 后，必须在毫秒级传给 Decode 实例，需要 InfiniBand/NVLink 和异步分层拷贝，否则传输开销会吃掉分离收益。",
            "code": (
                "transfer_ms = (kv_size_gb / net_bw_gbps) * 1000\n"
                "# 只有 transfer_ms << 避免的排队毛刺时 PD 分离才划算"
            ),
        },
    },
    {
        "id": "L09",
        "title": "采样参数与解码策略",
        "question": "把 Temperature 调成 0，模型就一定不会答错吗？",
        "tags": ["Temperature", "Top-P", "Top-K", "Decoding"],
        "diagram": "sampling",
        "diagram_opts": ["T=0.5 尖锐", "T=1.0 默认", "T=2.0 发散"],
        "nowcoder": "应用开发与 Agent 必问",
        "intuition": {
            "headline": "Temperature 控制“性格保守还是奔放”，Top-P 负责划掉离谱选项",
            "analogy": "模型预测下一个词就像转幸运大转盘。Temperature 调低，好答案的扇区变巨大、冷门词几乎没机会；调高，大家扇区变接近，回答更有创意但也更容易瞎编。Top-P=0.8 相当于把转盘按概率从大到小排好，只留前 80% 凑够数的扇区，把后面一堆离谱小词全贴上胶带不让转到。",
            "speech": "感性上把生成下一个词想成转大转盘。Temperature 调低，转盘上的最高分扇区变超大，说话稳妥死板；调高则更爱冒险，更有创意但也容易胡说。Top-P 比如零点八，就是按概率从高到低圈出一批主力候选，凑够八成概率就把尾巴剪掉。但是记住：就算 Temperature 设为零，模型最相信的那个答案也可能是错的。",
        },
        "theory": {
            "headline": "T 缩放 logits 改变分布熵，Top-K/Top-P 截断长尾噪声再归一化",
            "points": [
                "Temperature=0 等价于 Greedy 贪婪解码，每次只取 argmax，仍可能因知识错误产生幻觉",
                "Top-K 固定保留前 K 个词；Top-P（核采样）按累计概率动态保留候选集，适应分布尖锐/平坦变化",
                "工程上即使 T=0，浮点并行归约、MoE 路由和动态批处理仍可能导致极小概率输出波动",
            ],
            "formula": "p_i = exp(z_i / T) / Σ exp(z_j / T)",
            "speech": "理性看，Temperature 除在 Softmax 之前的 logits 上：T 越小分布越尖锐，T 趋近零退化成贪婪取最大值；T 越大分布越平坦。Top-K 是硬截前 K 个，Top-P 是动态核采样，凑够累计概率 p 就截断再重新归一化。特别要纠正一个误区：温度调零只是提高确定性，不提升事实正确率；而且由于 GPU 浮点归约非确定性，线上也做不到百分百逐字一致。",
        },
        "code_demo": {
            "title": "L09_sampling_temp.py",
            "code": (
                "from math import exp\n"
                "logits = [3.0, 2.0, 0.5]\n"
                "def sample_dist(logits, T=1.0, top_p=0.8):\n"
                "    scaled = [z / T for z in logits]\n"
                "    m = max(scaled)\n"
                "    ex = [exp(s - m) for s in scaled]\n"
                "    ps = sorted([round(e / sum(ex), 3) for e in ex], reverse=True)\n"
                "    acc, kept = 0.0, []\n"
                "    for p in ps:\n"
                "        kept.append(p); acc += p\n"
                "        if acc >= top_p: break\n"
                "    return ps, kept\n"
                "\n"
                "low_t = sample_dist(logits, T=0.5)\n"
                "high_t = sample_dist(logits, T=2.0)\n"
                "print(low_t, high_t)"
            ),
            "steps": [
                (1, 2, "原始 logits", "logits", "先定义三个候选词的原始得分，差距不算特别夸张"),
                (3, 12, "定义采样函数", "[round(z / 0.5, 1) for z in logits]", "温度越低，除以 T 后分数差距被急剧放大，随后做 Softmax 和核采样截断"),
                (13, 14, "T=0.5 尖锐分布", "low_t", "低温下最高分候选几乎独占八成以上概率，Top-P 只留下 1 个词"),
                (15, 16, "T=2.0 平坦分布", "high_t", "把温度拉高到 2.0，三个候选的概率瞬间拉平，保留更多候选词但也更易跑偏"),
            ],
        },
        "answer": {
            "headline": "先破除“T=0 不出错”误区，再按公式讲 T 与 Top-P 配合",
            "speech": "Temperature 设为 0 只代表贪婪取最高概率词，能提高稳定性和可复现性，但不能消除错误或幻觉——模型最笃定的词本身就可能是错的。实际工程里，分类/工具调用/Text2SQL 用低温度（0 到 0.2），文案创意才调高；同时不建议同时大幅调高 T 和放宽 Top-P。代码上就是在 Softmax 前除以 T，再按累计概率截断重归一化。",
            "points": [
                "确定性 ≠ 正确性",
                "区分 Top-K（固定数）与 Top-P（动态累计概率）",
                "给出 Agent/工具调用/创意写作各自推荐配置",
            ],
            "code": (
                "# 工具调用 / 结构化抽取：低温度保证稳\n"
                "client.chat.completions.create(..., temperature=0.0, top_p=1.0)\n"
                "# 创意头脑风暴：适度提高温度或 Top-P（二选一为主）\n"
                "client.chat.completions.create(..., temperature=0.8, top_p=0.9)"
            ),
        },
        "follow1": {
            "q": "先做 Temperature 还是先做 Top-P？顺序有区别吗？",
            "a": "通常先用 Temperature 缩放 logits 再做 Softmax 得到概率分布，再做 Top-K / Top-P 截断与重归一化。如果先截断再极高温缩放，被截掉的词仍为 0，剩下词概率被拉平，风格会更跳跃。",
            "code": (
                "probs = softmax(logits / T)   # 1. 先温度缩放\n"
                "probs = keep_top_p(probs, p)  # 2. 再核采样截断"
            ),
        },
        "follow2": {
            "q": "为什么设了 temperature=0 和固定 seed，线上有时返回还是不完全一样？",
            "a": "常见原因有三个：一是分布式 GPU 并行与动态 Batching 导致浮点加法顺序变化，logits 差 1e-5 就可能翻转 top-1；二是 MoE 模型专家容量截断受同批请求影响；三是服务端模型版本热更新。",
            "code": (
                "# 业务层不要依赖逐字完全复现，关键结果靠校验与版本记录\n"
                "record = {'model': resp.model, 'fingerprint': resp.system_fingerprint}"
            ),
        },
    },
    {
        "id": "L10",
        "title": "Prompt 与结构化输出",
        "question": "模型吐出了合法 JSON，业务系统就能直接执行吗？",
        "tags": ["Structured Output", "JSON Schema", "Pydantic"],
        "diagram": "flow",
        "diagram_opts": ["合法 JSON", "枚举越界", "权限越权"],
        "nowcoder": "Agent 工程开发高频",
        "intuition": {
            "headline": "填对表格格式不代表你有权批这笔报销单",
            "analogy": "员工交来一张填写工整、一笔不错、没有漏空的报销单（合法 JSON）。财务不能直接打钱，还得检查三件事：报销类型是不是公司允许的科目？金额是不是超过上限？申请人有没有权限报这一笔？大模型的 JSON 输出也是一样：格式对只是第一关，业务规则和权限才是红线。",
            "speech": "感性上把模型输出的 JSON 想成一张填得整整齐齐的申请表。格式合法只说明字没写串行，不代表内容靠谱。比如模型把退款金额填成九十九万、或者填了别人的订单号，JSON 语法完全正确，但业务直接执行就出大事。所以结构化输出必须过三道门：语法解析、Schema 枚举约束、还有后端业务权限校验。",
        },
        "theory": {
            "headline": "约束解码（Guided Decoding）保格式，应用层校验保语义与安全",
            "points": [
                "Prompt 约束只提高概率，不保证 100% 合法；生产优先用 Function Calling / JSON Schema 约束解码",
                "约束解码通过状态机/FSM 屏蔽非法 token 的 logits，确保 100% 符合语法树",
                "应用层仍需 Pydantic/业务规则核验数值范围、枚举值、引用存在性与租户归属",
            ],
            "formula": "执行准入 = 语法合法 ∧ Schema 合规 ∧ 业务/权限校验通过",
            "speech": "理性看分成两层。底层防格式坏掉，用 Grammar 或 JSON Schema 约束解码，在推理时把不符合语法的 token 的 logits 设成负无穷，做到百分百语法合法。但语法合法管不住语义错误和越权，所以业务层必须再用强类型模型校验字段类型、值域、枚举，并从服务端登录态注入租户和身份去校验资源归属。",
        },
        "code_demo": {
            "title": "L10_json_guard.py",
            "code": (
                "import json\n"
                "raw = '{\"action\":\"repair\",\"device\":\"M2\",\"days\":3}'\n"
                "ALLOWED_ACTIONS = {\"query\", \"repair\"}\n"
                "USER_DEVICES = {\"M1\"}\n"
                "data = json.loads(raw)\n"
                "schema_ok = data.get(\"action\") in ALLOWED_ACTIONS and isinstance(data.get(\"days\"), int)\n"
                "perm_ok = data.get(\"device\") in USER_DEVICES\n"
                "decision = \"EXECUTE\" if (schema_ok and perm_ok) else \"REJECT\"\n"
                "print(schema_ok, perm_ok, decision)"
            ),
            "steps": [
                (1, 5, "解析合法 JSON", "data", "json.loads 成功说明语法完全合法，拿到包含三个字段的字典"),
                (6, 6, "Schema 与类型校验", "schema_ok", "检查 action 在允许枚举内、days 是整数，这一关也通过了"),
                (7, 7, "服务端权限校验", "perm_ok", "核对设备归属，当前用户只拥有 M1，模型填了 M2，直接拦下"),
                (8, 9, "最终放行决策", "decision", "格式对且 Schema 对，依然拒绝执行！永远别信任模型提供的身份字段"),
            ],
        },
        "answer": {
            "headline": "合法 JSON ≠ 业务安全，底靠约束解码、顶靠应用校验",
            "speech": "绝对不能直接执行。我的做法是三层防线：第一层靠结构化输出或受限解码（CFG/JSON Schema FSM）确保 JSON 语法与字段类型 100% 合法；第二层用 Pydantic 校验枚举、数值范围和必填项；第三层永远用服务端授权上下文校验权限、资源归属和幂等状态，绝不采信模型输出里的 tenant_id 或审批标记。像右边代码里 M2 不属于用户，就算 JSON 完美也会被拦下。",
            "points": [
                "区分语法合法、Schema 合法、业务/权限合法三层",
                "能说出 Guided Decoding/Outlines/XGrammar 的核心原理（mask logits）",
                "强调身份字段必须由服务端注入",
            ],
            "code": (
                "req = RepairReq.model_validate_json(raw)   # 1+2 语法与Schema\n"
                "if req.device_id not in auth.owned_devices(user):\n"
                "    raise PermissionError('越权设备')     # 3 业务权限\n"
                "run_repair(tenant_id=auth.tenant_id, device_id=req.device_id)"
            ),
        },
        "follow1": {
            "q": "JSON Schema 约束解码会不会让模型回答质量变差？",
            "a": "如果强行在第一步就逼模型吐 JSON，不给它思考缓冲，复杂推理题准确率可能略降。常见技巧是：要么在 Schema 里加一个前置 reasoning 字段让模型先写分析再填结论，要么先自由推理再单独用一次轻量提取转 JSON。",
            "code": (
                "class Decision(BaseModel):\n"
                "    reasoning: str   # 放前面给模型思考空间\n"
                "    action: Literal['query', 'repair', 'escalate']"
            ),
        },
        "follow2": {
            "q": "模型偶尔字段缺了或者枚举写错，怎么设计自修复重试？",
            "a": "设置 1 次有限重试：把 Pydantic 的精确 ValidationError 回传给模型让它按报错修正；同时监控 schema_error_rate，超过阈值就说明 Prompt 或工具定义有歧义，需要改 Schema 而不是无限重试。",
            "code": (
                "try: return Model.model_validate_json(out)\n"
                "except ValidationError as e:\n"
                "    return retry_once(out, error=str(e))"
            ),
        },
    },
    {
        "id": "L11",
        "title": "Tokenizer、BPE 与 Token 成本",
        "question": "大模型为什么数不清 strawberry 里有几个 r？中文 Token 为什么更贵？",
        "tags": ["Tokenizer", "BPE", "Token成本"],
        "diagram": "compare",
        "diagram_opts": ["字符切分", "BPE 子词", "中文编码差异"],
        "nowcoder": "基础原理与成本优化常问",
        "intuition": {
            "headline": "像用乐高积木拼词，模型看到的是积木编号而不是单个字母",
            "analogy": "你把单词 strawberry 交给模型，它压根没看到 10 个单独的字母，而是被分词器压成了两三块大积木，比如 straw 和 berry，翻译成两个编号 18422 和 35109。让它数“这两块编号里有几个 r”，就像让你看两个邮政编码猜地名里有几个“州”字一样困难！",
            "speech": "感性上把 Tokenizer 想成把文字压成乐高积木编号。模型眼里根本没有一个个字母，它只看见编号。比如 strawberry 被压成 straw 和 berry 两块积木，让模型数里面有几个 r，它只能凭记忆猜。同样的道理，早期英文为主的词表对中文压得不够狠，一个汉字可能拆成两三个字节 token，所以费用和上下文占用都会更高。",
        },
        "theory": {
            "headline": "BPE 从高频字节对迭代合并，词表大小权衡序列长度与 Embedding 参数",
            "points": [
                "Byte-level BPE 从 256 个字节起步，不断合并语料中出现频次最高的相邻对直到达标词表",
                "词表越大（如 150K），单句 token 数越少（省 KV Cache/提速），但 Embedding/LM Head 越大",
                "新模型（Qwen/DeepSeek 等）扩充中文词表，把常见汉字词压到 0.6~1 个 token/字",
            ],
            "formula": "压缩率 = 原始字符数 / Token 总数 ;  成本 = 输入Tokens×单价 + 输出Tokens×单价",
            "speech": "理性看，现代大模型主流是 Byte-level BPE 算法：从二百五十六个基础字节开始，统计语料里哪一对相邻符号出现最多，就合并成新词加进词表，循环直到凑够十万到十五万词。没有未知词 OOV 问题，但会破坏字符边界。同时中文占比高的语料训练出的词表压缩率高得多，直接省下了 KV Cache 和推理账单。",
        },
        "code_demo": {
            "title": "L11_bpe_merge.py",
            "code": (
                "tokens = list(\"abababc\")\n"
                "def count_pairs(ts):\n"
                "    c = {}\n"
                "    for a, b in zip(ts, ts[1:]):\n"
                "        c[(a, b)] = c.get((a, b), 0) + 1\n"
                "    return c\n"
                "pairs = count_pairs(tokens)\n"
                "best = max(pairs, key=pairs.get)\n"
                "# 合并最高频字节对\n"
                "merged, i = [], 0\n"
                "while i < len(tokens):\n"
                "    if i + 1 < len(tokens) and (tokens[i], tokens[i+1]) == best:\n"
                "        merged.append(tokens[i] + tokens[i+1]); i += 2\n"
                "    else:\n"
                "        merged.append(tokens[i]); i += 1\n"
                "print(best, merged)"
            ),
            "steps": [
                (1, 1, "初始字符序列", "tokens", "把字符串拆成单字符列表，模拟 Byte-level 的初始词表"),
                (2, 7, "统计相邻符号对", "pairs", "统计每对相邻 token 出现次数，找到最常一起出现的组合"),
                (8, 8, "选出最高频合并对", "best", "a 和 b 连续出现了三次，胜出成为本轮要新建的词元"),
                (10, 16, "执行合并压缩", "merged", "序列从 7 个 token 压缩到 4 个，重复迭代就得到完整 BPE 词表"),
            ],
        },
        "answer": {
            "headline": "BPE 迭代合并规则 + 解释数字母/算术短板 + 词表大小权衡",
            "speech": "大模型不是按字符读文本，而是用 Byte-level BPE 等分词器把高频子词合并成整数 ID。像 strawberry 会被压成少数几个 ID，模型缺少显式字符级视图，所以数 r、反转字符串和精确对齐数字会天然弱。词表设计也是权衡：扩充词表能提升中文压缩率、省 KV Cache 和输出延迟，但会增大 Embedding 和 LM Head 的参数与 Softmax 开销。右边代码就是一次标准的 BPE 合并。",
            "points": [
                "讲清 BPE 贪心合并最高频 pair 的核心循环",
                "解释为什么词表对中文友好程度直接影响推理成本",
                "给出线上规避方案：精确计算和字符串校验交给代码工具",
            ],
            "code": (
                "# BPE 核心合并逻辑\n"
                "for _ in range(vocab_target - 256):\n"
                "    pair = most_frequent_pair(corpus)\n"
                "    corpus = merge_pair(corpus, pair)\n"
                "    vocab.add(pair)"
            ),
        },
        "follow1": {
            "q": "同一个问题问“12345”，为什么有些模型更容易算错多位数加法？",
            "a": "如果词表把 12345 切成“123”和“45”，而把 1234 切成“12”和“34”，数位就错开了，模型很难对齐个十百千万。改进方案是强制单数字切分（如 LLaMA-3 把每位数字独立编码）或调用代码解释器。",
            "code": (
                "# 不良切分: '12345' -> ['123', '45']\n"
                "# 友好切分: '12345' -> ['1','2','3','4','5'] 或直接调工具"
            ),
        },
        "follow2": {
            "q": "更换不同模型的 Tokenizer，Prompt 缓存和计费估算怎么处理？",
            "a": "绝不能用字数乘固定系数或 A 模型的 tokenizer 去精准结算 B 模型的账单。必须按目标模型自带的 tokenizer 做离线预估，最终计费以供应商 API 返回的 usage 字段为准。",
            "code": (
                "est = len(model_tokenizer.encode(prompt)) * 1.1  # 仅做预算拦截\n"
                "bill = api_resp.usage.prompt_tokens              # 以账单为准"
            ),
        },
    },
    {
        "id": "L12",
        "title": "SFT 监督微调与数据配比",
        "question": "预训练完了为什么还要做 SFT？SFT 数据怎么洗、loss 怎么算？",
        "tags": ["SFT", "Loss Mask", "灾难性遗忘"],
        "diagram": "flow",
        "diagram_opts": ["预训练续写", "SFT 对话模板", "Loss Masking"],
        "nowcoder": "后训练 Post-Training 必考",
        "intuition": {
            "headline": "预训练读遍图书馆却不会按要求答卷，SFT 是刷历年标准真题",
            "analogy": "刚毕业的博士读过十万本书（预训练），你问他“帮我总结三点”，他可能顺着往下续写另一篇论文！SFT 就像请他刷一万套高质量标准问答卷，教他“看到指令就停下来按格式回答”。注意老师判卷只批改“答案部分”（Response），不会去罚他抄错题目（Prompt）！",
            "speech": "感性上，预训练模型像读完整个图书馆的书生，只会顺着句子往下续写，不懂听指令。SFT 监督微调就是给他刷一万套高质量标准问答卷，教会他按格式、守边界地回答问题。关键细节是：算损失时只看模型写出的回答部分，把提问部分屏蔽掉，别让模型把力气花在背诵用户的问题上。",
        },
        "theory": {
            "headline": "SFT 激发已有知识而非灌输新事实，质量远重于数量，需防灾难性遗忘",
            "points": [
                "Loss Mask：将 Prompt/System 部分的 label 设为 -100，仅对 Assistant 输出计算交叉熵",
                "数据配比：少量高质量多样化数据（如数万条）往往胜过百万条低质噪声，混入 5%-10% 通用数据防遗忘",
                "新事实优先用 RAG，SFT 主要负责指令遵循、输出风格、领域推理格式和拒答边界",
            ],
            "formula": "L_SFT = -(1/N_resp) Σ_{t ∈ response} log P(y_t | x, y_{<t})",
            "speech": "理性看，SFT 在后训练里叫行为对齐与格式激发，通常用不到 1% 的预训练算力。三个工程重点：第一，用 Chat Template 把角色拼好，用 label 负一百屏蔽用户指令只算回答 loss；第二，数据宁精勿滥，去重、清洗、过滤幻觉样本；第三，混合一定比例通用数据并调小学习率，防止灾难性遗忘。",
        },
        "code_demo": {
            "title": "L12_sft_loss_mask.py",
            "code": (
                "tokens = [\"<sys>\", \"<user>\", \"hi\", \"<asst>\", \"hello\", \"!\"]\n"
                "resp_start = tokens.index(\"<asst>\") + 1\n"
                "labels = [-100] * resp_start + tokens[resp_start:]\n"
                "supervised = [t for t in labels if t != -100]\n"
                "ratio = round(len(supervised) / len(tokens), 2)\n"
                "print(labels, supervised, ratio)"
            ),
            "steps": [
                (1, 2, "定位回答起点", "resp_start", "先找到 <asst> 角色标记，真正的模型输出从下一位开始"),
                (3, 3, "构建 Loss Mask", "labels", "系统提示与用户输入全填 -100，PyTorch CrossEntropy 会自动忽略它们"),
                (4, 4, "有效监督词元", "supervised", "只有 hello 和 ! 这两个回答 token 真正参与梯度回传"),
                (5, 6, "监督占比", "ratio", "这一条里只有约 33% 的词元算 loss，多轮长对话里 mask 更关键"),
            ],
        },
        "answer": {
            "headline": "SFT 定位（激发行而不是灌知识）+ Loss Mask + 数据与遗忘治理",
            "speech": "SFT 是把基座模型的续写能力转化为指令遵循能力。落地时我会强调三点：第一是只对 Assistant 回答部分算 loss，Prompt 部分设为 -100；第二是数据质量远大于数量，要严格去重、校验答案和覆盖拒答边界；第三是控制学习率、混入通用数据防灾难性遗忘。代码里用 -100 做 label mask 就是最核心的细节。",
            "points": [
                "明确区分 RAG（补新知识）与 SFT（学格式与行为）",
                "讲清 label = -100 的 CrossEntropy 忽略机制",
                "给出防灾难性遗忘的具体措施（低 LR/通用数据混配/早停）",
            ],
            "code": (
                "labels = input_ids.clone()\n"
                "labels[:prompt_len] = -100   # 屏蔽 Prompt，不回传梯度\n"
                "loss = F.cross_entropy(logits[:, :-1], labels[:, 1:], ignore_index=-100)"
            ),
        },
        "follow1": {
            "q": "SFT 之后模型本来会做的数学题或通用聊天反而变差了怎么办？",
            "a": "这就是灾难性遗忘。常见原因：领域数据太单一、学习率太高、训练 epoch 过多（超过 2-3 轮易过拟合）。解决方法：混入 10%~20% 通用高质量指令数据、降低 LR、采用 LoRA 或做模型权重融合（Model Merge）。",
            "code": (
                "# 数据混配示例：避免 100% 垂直格式覆盖通用能力\n"
                "dataset = domain_data * 0.8 + general_replay_data * 0.2"
            ),
        },
        "follow2": {
            "q": "为什么多轮对话中有些框架会把前面所有 Assistant 回答都算 loss？",
            "a": "这样可以提升样本利用率（一条长对话拆出多轮监督信号），前提是前几轮回答质量本身可靠；如果是用户真实日志且历史回复有瑕疵，只对最后一轮经人工确认的优质回复算 loss 更安全。",
            "code": (
                "# 仅最后一轮优质回复计 loss（噪声日志更安全）\n"
                "mask_all_except(last_assistant_span)"
            ),
        },
    },
    {
        "id": "L13",
        "title": "LoRA 与 QLoRA 参数高效微调",
        "question": "显存装不下全量微调，LoRA 和 QLoRA 为什么能省 90% 显存？",
        "tags": ["LoRA", "QLoRA", "NF4", "PEFT"],
        "diagram": "lora",
        "diagram_opts": ["秩 r=4", "秩 r=8", "QLoRA 4-bit"],
        "nowcoder": "大模型微调必考八股",
        "intuition": {
            "headline": "给一本 1000 页字典加改动，不重印全书，只夹几张薄便签",
            "analogy": "全量微调像每次修订都要把一整本厚重的精装字典重新排版印刷（梯度和优化器状态直接吃掉数倍显存）。LoRA 把原书封存不动（冻结权重），只在旁边夹一对超薄的透明便签纸 A 和 B，改动全写在便签上。QLoRA 更狠：先把原书缩印成袖珍 4-bit 版放进书包，翻页时再临时放大阅读，单张消费级显卡就能微调几十 B 模型。",
            "speech": "感性上把大模型权重想成一本厚字典。全量微调每次都要重印整本书，显存爆炸；LoRA 是把原书锁起来不动，只在旁边挂两个超薄的小矩阵 A 和 B 专门记录改动，部署时还能合回原书零延迟！QLoRA 再加一步：把冻结的原书压成四比特袖珍版，单张 24G 显卡就能微调几十 B 的模型。",
        },
        "theory": {
            "headline": "低秩分解 ΔW = B·A 将参数量从 d² 降到 2·d·r；QLoRA 再叠加 NF4+双重量化",
            "points": [
                "初始化 A 用高斯随机，B 用全 0，确保训练起步 ΔW = 0 不破坏原模型能力",
                "推理时可直接合并 W_new = W + (α/r)·B·A，零额外推理延迟；也可多租户动态挂卸",
                "QLoRA 三大法宝：4-bit NF4（正态分布信息论最优量化）、双重量化 DQ、分页优化器 Paged Optimizer",
            ],
            "formula": "h = W_0 x + (α / r) · B A x ,  新增参数 = 2·d·r ≪ d²",
            "speech": "理性看，LoRA 假设微调带来的权重变化矩阵是低秩的，所以用 d 乘 r 的 B 和 r 乘 d 的 A 相乘近似 ΔW。原权重 4096 乘 4096 有 1600 万参数，取秩 r 等于 8，新增参数只有 6.5 万，不到千分之四。QLoRA 则把冻结的原权重用 4-bit NF4 量化、再对量化常数做双重量化、配合分页优化器防显存尖峰。",
        },
        "code_demo": {
            "title": "L13_lora_params.py",
            "code": (
                "d = 4096\n"
                "r = 8\n"
                "full_params = d * d\n"
                "lora_params = d * r + r * d\n"
                "ratio_pct = round(lora_params / full_params * 100, 3)\n"
                "# QLoRA 4-bit vs FP16 冻结底座显存(单矩阵 MiB)\n"
                "fp16_mb = round(full_params * 2 / (1024 ** 2), 1)\n"
                "nf4_mb = round(full_params * 0.5 / (1024 ** 2), 1)\n"
                "print(full_params, lora_params, ratio_pct, fp16_mb, nf4_mb)"
            ),
            "steps": [
                (1, 3, "原始全连接层", "full_params", "一个 4096×4096 的线性层有 1677 万个参数"),
                (4, 5, "LoRA 低秩参数量", "(lora_params, ratio_pct)", "取秩 r=8，A 和 B 加起来才 65536 个参数，只占原层的 0.391%"),
                (7, 7, "FP16 底座占用", "fp16_mb", "冻结的 FP16 原权重单层占 32 MiB"),
                (8, 9, "QLoRA NF4 压缩", "nf4_mb", "4-bit 量化后直接压到 8 MiB，再省四分之三显存"),
            ],
        },
        "answer": {
            "headline": "低秩分解+零初始化+合并零延迟，QLoRA 再叠三件套",
            "speech": "LoRA 基于权重增量低秩假设，冻结原权重 W，只训练两个小矩阵 A、B，把参数和对应的优化器状态砍掉 99% 以上；A 高斯初始化、B 全零初始化保证训练开始无损，推理前能 W += (α/r)BA 零开销合并。QLoRA 在此基础上加了 NF4 4-bit 量化、双重量化和分页优化器，大幅降低底座显存，代价是反量化会略微拖慢训练速度。",
            "points": [
                "解释为什么 B 初始化为 0（保证初始等价于原模型）",
                "讲清推理时可合并（零延迟）也能多适配器热切换",
                "准确报出 QLoRA 三个技术点：NF4、Double Quant、Paged Optimizer",
            ],
            "code": (
                "class LoRALinear(nn.Module):\n"
                "    def __init__(self, base, r=8, alpha=16):\n"
                "        self.base = base; base.weight.requires_grad = False\n"
                "        self.A = nn.Parameter(torch.randn(r, base.in_features) * 0.01)\n"
                "        self.B = nn.Parameter(torch.zeros(base.out_features, r))\n"
                "        self.scale = alpha / r\n"
                "    def forward(self, x):\n"
                "        return self.base(x) + (x @ self.A.T @ self.B.T) * self.scale"
            ),
        },
        "follow1": {
            "q": "LoRA 的 A 和 B 如果都初始化成全 0 会怎样？",
            "a": "会出现对称性锁死（梯度全 0）：反向传播时 dL/dA 依赖 B，dL/dB 依赖 A，两个都为 0 时第一步梯度全为 0，参数永远更新不动。所以必须一个非零（高斯）、一个为零。",
            "code": (
                "# 若 A=0 且 B=0 -> grad_A = 0, grad_B = 0（死锁）\n"
                "# 正确：A~N(0,σ²), B=0 -> 初始 ΔW=0 且 grad_B != 0"
            ),
        },
        "follow2": {
            "q": "实际工程中 LoRA 应该挂在哪些层？秩 r 怎么选？",
            "a": "早期只挂 Q、V，后来实验表明挂齐所有线性层（Q、K、V、O + gate/up/down）效果最接近全量微调；r 通常从 8 或 16 起步，数据量大或任务复杂再提到 32/64，同时 α 常设为 r 的 1 到 2 倍。",
            "code": (
                "target_modules = ['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj']"
            ),
        },
    },
    {
        "id": "L14",
        "title": "DPO 与 RLHF 对齐原理",
        "question": "有了 SFT 为什么还要做 RLHF 或 DPO？它们核心区别是什么？",
        "tags": ["RLHF", "PPO", "DPO", "对齐"],
        "diagram": "rlhf_dpo",
        "diagram_opts": ["RLHF 三阶段", "DPO 一步优化", "KL 散度约束"],
        "nowcoder": "对齐算法必考对比",
        "intuition": {
            "headline": "SFT 只教“好答案长什么样”，DPO 还教“千万别写成差答案那样”",
            "analogy": "SFT 只给你看满分范文，你还是容易踩中“看着通顺却瞎编或废话连篇”的坑。RLHF 像请个裁判老师（奖励模型）先学会打分，再陪你练强化学习（PPO），还要系根橡皮筋（KL 惩罚）防你为了骗高分把人话都说乱。DPO 更聪明：直接把“好答案 vs 差答案”两篇作文放一起比，一步拉大好答案概率、压低差答案概率，连裁判老师都省了！",
            "speech": "感性上，SFT 只给模型看满分范文，没告诉它“哪些回答很讨人厌”。RLHF 先训练一个裁判员叫奖励模型，再用 PPO 边生成边打分强化，还要绑根叫 KL 散度的皮筋防它钻空子刷分。DPO 把这个复杂流程化繁为简：直接拿着一对好答案和差答案，拉高好答案相对参考模型的概率，压低差答案的概率，省掉奖励模型，训练稳得多。",
        },
        "theory": {
            "headline": "DPO 利用最优策略闭式解，把 RL 目标等价化简为二分类偏好损失",
            "points": [
                "RLHF 经典三步：SFT → 训练 Reward Model（Bradley-Terry 损失）→ PPO 在线强化学习（4 模型显存重）",
                "PPO 需要同时维护 Actor、Ref、Reward、Critic 四个模型，超参敏感易崩溃",
                "DPO 离线直接用偏好对 (x, y_w, y_l) 优化，仅需 Policy 和冻结 Reference 两个模型",
            ],
            "formula": "L_DPO = -log σ( β · [ log(π(y_w)/π_ref(y_w)) - log(π(y_l)/π_ref(y_l)) ] )",
            "speech": "理性看，PPO 的难点在于同时驻留策略、参考、奖励、价值四个模型，显存爆炸且 Reward Hacking 频发。DPO 推导出带 KL 约束的 RL 目标存在解析解，能把隐式奖励直接写成策略和参考模型的对数概率比，于是整个对齐过程变成优雅的成对二分类交叉熵。代价是离线偏好数据分布固定，不如在线 PPO/GRPO 探索充分。",
        },
        "code_demo": {
            "title": "L14_dpo_loss.py",
            "code": (
                "from math import exp, log\n"
                "def dpo_loss(lp_w, lref_w, lp_l, lref_l, beta=0.1):\n"
                "    margin = (lp_w - lref_w) - (lp_l - lref_l)\n"
                "    return round(log(1 + exp(-beta * margin)), 4), round(margin, 3)\n"
                "\n"
                "# 初始策略等于参考模型：margin=0, loss=ln(2)\n"
                "l0, m0 = dpo_loss(-10.0, -10.0, -12.0, -12.0)\n"
                "# 好答案相对提升，差答案相对下降\n"
                "l1, m1 = dpo_loss(-8.0, -10.0, -15.0, -12.0)\n"
                "print((l0, m0), (l1, m1))"
            ),
            "steps": [
                (1, 4, "DPO 损失函数", "dpo_loss(-10, -10, -12, -12)", "margin 衡量好答案相对参考模型的涨幅，减去差答案的涨幅"),
                (7, 7, "训练起点状态", "(l0, m0)", "刚从 SFT 出发时策略等于参考模型，margin=0，loss 恰好等于 ln2≈0.693"),
                (9, 9, "偏好拉大后", "(l1, m1)", "好答案提高 2、差答案压低 3，margin 变成 5，损失降到 0.474"),
                (10, 10, "β 控制保守度", "l0 > l1", "β 越大越怕偏离参考模型，类似 KL 惩罚橡皮筋越紧"),
            ],
        },
        "answer": {
            "headline": "SFT 只学正样本，对齐加负反馈；DPO 省掉 RM/Critic 更稳更省显存",
            "speech": "SFT 只能教模型模仿正样本，解决不了“哪个更好、哪个该拒答”。RLHF 通过奖励模型加 PPO 引入偏好反馈，但需要四个模型、训练极其不稳定。DPO 利用 KL 约束 RL 的闭式解，省掉显式 Reward Model 和 Critic，直接用成对的好坏样本最大化隐式奖励差，只需策略和参考两个模型。右边代码里的 margin 就是好答案相对参考模型的提升减去差答案的提升。",
            "points": [
                "精准说出 PPO 需驻留 4 个模型（Actor/Ref/RM/Critic）",
                "说清 DPO 里 β 的角色等价于 KL 惩罚系数",
                "补充局限：离线 DPO 容易同时压低好坏答案绝对概率，后续演化出 SimPO/GRPO",
            ],
            "code": (
                "log_ratio_w = policy_logp(y_w) - ref_logp(y_w)\n"
                "log_ratio_l = policy_logp(y_l) - ref_logp(y_l)\n"
                "loss = -F.logsigmoid(beta * (log_ratio_w - log_ratio_l))"
            ),
        },
        "follow1": {
            "q": "什么是 Reward Hacking（奖励劫持）？怎么防？",
            "a": "策略模型钻奖励模型的漏洞，比如靠把回答写得特别长、堆满礼貌套话和列表来骗高分，但真实有用性反而下降。防护手段：加 KL 散度惩罚、限制长度或长度归一化、定期用新采样数据重训 RM，或用规则可验证奖励（RLVR/GRPO）。",
            "code": (
                "# 奖励惩罚示例：扣除偏离参考模型的 KL\n"
                "r_total = r_model(x, y) - beta * kl_div(policy, ref)"
            ),
        },
        "follow2": {
            "q": "GRPO（DeepSeek-R1 用到的）相比 PPO 又省掉了什么？",
            "a": "GRPO 省掉了庞大的 Critic 价值网络，改为对同一个问题采样一组回答（比如 G=8 条），直接用组内奖励的均值和标准差算相对优势，大幅降低强化学习显存开销。",
            "code": (
                "# 组内相对优势替代 Critic\n"
                "adv = (rewards - rewards.mean()) / (rewards.std() + 1e-6)"
            ),
        },
    },
    {
        "id": "L15",
        "title": "大模型幻觉原因与系统治理",
        "question": "大模型为什么会产生一本正经的幻觉？工程上怎么系统解决？",
        "tags": ["Hallucination", "Grounding", "核验"],
        "diagram": "hallucination",
        "diagram_opts": ["幻觉成因", "RAG+引用", "规则校验拒答"],
        "nowcoder": "大模型与应用必考综合题",
        "intuition": {
            "headline": "像一个最怕交白卷的考生：没背过，也会按语感把空填得像模像样",
            "analogy": "大模型从小接受的训练就是“不管遇到什么上文，必须流畅接出下一个词”。它没有天生的“我不知道”按钮，遇到训练语料过时、冷门数字或提示词诱导时，会挑统计上最顺口的词编出一本正经的假答案。治幻觉不能只靠喊口号让它“别编”，得给它开卷资料（RAG）、要求标注出处（Citation）、加独立校验员，并允许它交白卷转人工。",
            "speech": "感性上把大模型想成一个最怕交白卷的学霸。它的本质是概率续写，只要没见过或记忆模糊，就会顺着最通顺的语感把空编满。治理幻觉要靠组合拳：第一，开卷考试上 RAG 给真资料；第二，要求每句关键结论挂出处编号；第三，用规则或独立校验器核查数字、日期和实体；第四，置信度不够就允许拒答转人工。",
        },
        "theory": {
            "headline": "事实性幻觉（编造事实）与忠实性幻觉（偏离给定材料）需分层治理",
            "points": [
                "数据与训练层：语料过时/冲突、压缩记忆丢失细节、SFT 盲目鼓励回答而非拒答",
                "推理与采样层：上下文过长导致中间迷失（Lost in the Middle）、高温度放大低概率噪声",
                "工程治理闭环：RAG 接地 → 强制引用 → 程序/NLI 核验 → 置信度门控与 HITL 转人工",
            ],
            "formula": "放行率 = 同时满足(有来源 ∧ 实体一致 ∧ 置信达标)的回答占比",
            "speech": "理性上把幻觉分成两类：事实性幻觉是违背客观世界知识，忠实性幻觉是模型违背了你喂给它的 RAG 资料。工程治本不能单靠改一句 Prompt，要建四道防线：检索阶段保证高召回与去噪；生成阶段降低温度并强制输出引用 ID；输出后用程序检查金额、日期、错误码和引用是否真实存在；低置信度或无证据时走拒答和人工核实。",
        },
        "code_demo": {
            "title": "L15_hallucination_guard.py",
            "code": (
                "docs = {\"D1\": \"退款需在7天内提交\", \"D2\": \"运费由平台承担\"}\n"
                "claims = [\n"
                "    {\"text\": \"7天内可退款\", \"cite\": \"D1\", \"num\": \"7天\"},\n"
                "    {\"text\": \"支持30天无理由\", \"cite\": \"D9\", \"num\": \"30天\"},\n"
                "]\n"
                "verified, blocked = [], []\n"
                "for c in claims:\n"
                "    src = docs.get(c[\"cite\"])\n"
                "    if src and c[\"num\"] in src:\n"
                "        verified.append(c[\"text\"])\n"
                "    else:\n"
                "        blocked.append(c[\"text\"])\n"
                "print(verified, blocked)"
            ),
            "steps": [
                (1, 6, "证据与待审断言", "len(claims)", "给定两份权威文档，模型输出两条带引用编号和关键数字的断言"),
                (7, 12, "核验引用与数字", "blocked", "遍历核验：D1 匹配成功放行；第二条伪造了 D9 和 30 天，被当场拦截"),
                (13, 13, "最终放行集合", "verified", "只把经证据支撑的结论展示给用户，无证据断言直接丢弃或转人工"),
                (1, 13, "放行率统计", "f'{len(verified)}/{len(claims)}'", "两条断言仅放行一条，有效把幻觉拦在用户看到之前"),
            ],
        },
        "answer": {
            "headline": "先分清成因（概率续写/数据/采样），再给“数据-生成-核验-兜底”四层方案",
            "speech": "幻觉本质源于自回归概率预测缺乏真实性约束，分成违背事实和违背上下文两类。工程上我做四层治理：第一，RAG 接地并先过滤过期/冲突文档；第二，调低温度、Prompt 显式允许“信息不足”并强制输出引用编号；第三，后置核验检查引用 ID、关键数字和实体是否在原文中出现；第四，结合置信度阈值和评测集持续监控忠实度指标，低置信直接转人工。右边代码就展示了引用与数字核验。",
            "points": [
                "区分事实性幻觉 vs 忠实性幻觉",
                "列出数据/训练/解码/上下文四个根因",
                "给出可执行后置核验与拒答兜底流程",
            ],
            "code": (
                "for claim in output.claims:\n"
                "    src = retrieved_docs.get(claim.doc_id)\n"
                "    if not src or not verify_entities(claim, src):\n"
                "        return escalate_to_human(reason='ungrounded_claim')"
            ),
        },
        "follow1": {
            "q": "加了 RAG 就一定没有幻觉了吗？",
            "a": "不能！RAG 主要缓解知识缺失导致的事实性幻觉，但还会引入新风险：检索错了旧文档（垃圾进垃圾出）、模型忽略文档靠参数记忆作答（忠实性幻觉）、把两段冲突材料强行拼凑。所以必须配套重排、引用核验和 Faithfulness 评测。",
            "code": (
                "# RAGAS 忠实度核心思路：拆解回答断言 -> 逐条判上下文是否蕴含\n"
                "faithfulness = supported_claims / max(1, total_claims)"
            ),
        },
        "follow2": {
            "q": "没有外部资料时，怎样低成本检测模型可能在瞎编？",
            "a": "可以用 SelfCheckGPT / 自洽性采样：对同一问题高温采样 3~5 次，如果模型真知道答案，几次输出事实高度一致；如果开始瞎编，几次给出的日期、人名或数字就会互相打架，直接触发警告或转人工。",
            "code": (
                "answers = [llm(q, temperature=0.7) for _ in range(3)]\n"
                "if not facts_consistent(answers):\n"
                "    return {'flag': 'low_confidence'}"
            ),
        },
    },
]
