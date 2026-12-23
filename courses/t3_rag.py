# -*- coding: utf-8 -*-
"""专题 3：RAG 检索增强（15 章：R01–R15）"""

CHAPTERS = [
    {
        "id": "R01",
        "title": "文档解析、版面还原与表格处理",
        "question": "PDF、扫描件和复杂表格进入 RAG 前，为什么解析质量决定一半效果？",
        "tags": ["文档解析", "Layout", "表格处理"],
        "diagram": "rag_pipeline",
        "diagram_opts": ["版面检测 OCR", "阅读顺序还原", "表格结构化"],
        "nowcoder": "RAG 实战第一坑高频题",
        "intuition": {
            "headline": "Garbage In, Garbage Out：把两栏报纸横着读成乱码，再强的模型也答不对",
            "analogy": "你把一份左右双栏排版、中间夹着财报表格的 PDF，交给只会从左到右抽文字的傻瓜工具，它会把左栏第一行和右栏第一行硬拼成一句话，把表头和数字彻底撕散。这就像把菜谱撕碎扔进锅里让厨师照着做。文档解析的任务，就是先认出哪块是标题、哪块是双栏正文、哪块是表格，再按人眼阅读顺序还原成干净的 Markdown。",
            "speech": "感性上，RAG 的上限一半卡在文档解析。很多团队上来就调 Prompt 和向量模型，结果答案总错，回头一看原始 PDF 切出来的文本早乱套了：双栏横着拼、页眉页脚插在段落中间、表格数字全丢了表头。所以第一步必须做好版面还原，把文档变成结构清晰的 Markdown 或 JSON。",
        },
        "theory": {
            "headline": "Layout Analysis → 阅读顺序重构 → 表格转 HTML/Markdown + 上下文标题绑定",
            "points": [
                "三类文档分流：原生电子 PDF（pdfplumber/PyMuPDF）vs 扫描件/复杂版面（MinerU/Docling/VLM）",
                "去噪重点：识别并剔除重复页眉、页脚、页码、水印，避免切块后污染语义向量",
                "表格处理原则：保留完整行列结构（Markdown 或 HTML 处理合并单元格），并附带表名/上级标题作为元数据",
            ],
            "formula": "CleanDoc = Order(RemoveNoise(LayoutParse(raw_pdf))) -> [HeadingPath, Text/TableBlock]",
            "speech": "理性做文档解析管线要分三层。先分流：干净的原生 PDF 走轻量提取，扫描件、公式、多栏复杂排版走版面检测模型加 OCR 或多模态解析。其次做阅读顺序重构，剥离每页重复的页眉页脚和水印。第三专门治表格：跨页表要做表头补齐合并，复杂合并单元格用 HTML table 比普通竖线 Markdown 更保真，并且给表格挂上章节标题路径。",
        },
        "code_demo": {
            "title": "R01_table_row_serialize.py",
            "code": (
                "title = '2026 Q1 各大区营收表（单位：万元）'\n"
                "headers = ['大区', '营收', '同比']\n"
                "rows = [['华东', '1200', '+18%'], ['华南', '950', '+11%']]\n"
                "def serialize_table(title, headers, rows):\n"
                "    out = []\n"
                "    for r in rows:\n"
                "        pairs = ', '.join(f'{h}:{v}' for h, v in zip(headers, r))\n"
                "        out.append(f'[{title}] {pairs}')\n"
                "    return out\n"
                "def strip_edge_noise(lines, noise={'页脚-机密'}):\n"
                "    return [x for x in lines if x not in noise]\n"
                "raw_lines = ['华东大区增长领先', '页脚-机密', '华南保持稳健']\n"
                "clean = strip_edge_noise(raw_lines)\n"
                "table_chunks = serialize_table(title, headers, rows)\n"
                "print(clean, table_chunks)"
            ),
            "steps": [
                (1, 3, "原始表格要素", "headers", "表格脱离表头和标题后，单独一个 '1200' 没有任何检索语义"),
                (4, 9, "自包含行序列化", "serialize_table(title, headers, [['华北', '600', '+5%']])", "把表名和列名拼进每一行，确保任意单行被召回后都自带完整语境"),
                (10, 13, "剔除页眉页脚噪声", "clean", "高频重复出现的页脚机密标识在切块前直接过滤掉"),
                (14, 15, "产出可检索块", "table_chunks", "每条表格记录既是完整的中文陈述句，又保留了精确数值和单位"),
            ],
        },
        "answer": {
            "headline": "先分流文档类型，再讲去噪/顺序重构，重点展开表格与跨页处理",
            "speech": "文档解析是 RAG 效果的地基。我的做法是先分流：原生单栏电子文档用轻量解析器，扫描件、双栏、带公式和嵌套表格的复杂文档走版面分析加 OCR 或多模态解析器统一转成带层级结构的 Markdown/HTML。中间做两项关键清洗：剔除重复页眉页脚和水印，还原正确阅读顺序。针对表格，我会保留整表结构、处理跨页续表补齐表头、对合并单元格用 HTML，同时为每个表格块绑定上级标题路径并可追加一行自然语言摘要提升召回。",
            "points": [
                "区分简单电子 PDF 与复杂扫描件，按成本选解析器",
                "跨页表合并 + 合并单元格 HTML 保真 + 表头/单位/标题绑定",
                "用自然语言行序列化或表格摘要桥接语义检索与精确数字查询",
            ],
            "code": (
                "# 对超大表格同时存两种表示：检索用摘要/序列化行，生成用完整 HTML/Markdown\n"
                "chunk = {\n"
                "    'embed_text': f'{section_path}\\n表摘要：{llm_table_summary(html)}',\n"
                "    'payload': html_table,\n"
                "}"
            ),
        },
        "follow1": {
            "q": "财报里动辄几十行的跨页大表，切块时直接从中间腰斩怎么办？",
            "a": "两个组合拳：第一在解析期通过检测连续两页同列宽表格自动拼接成一张逻辑表；第二如果表太大必须切分，强制按完整行边界切分，并且在每个子块顶部重复注入表名、单位和完整表头行，绝不产出没有表头的孤立数字块。",
            "code": (
                "def split_table_rows(title, header, rows, batch=10):\n"
                "    return [\n"
                "        '\\n'.join([title, header] + rows[i:i+batch])\n"
                "        for i in range(0, len(rows), batch)\n"
                "    ]"
            ),
        },
        "follow2": {
            "q": "文档里的流程图、架构图和柱状图里的关键数字怎么进 RAG？",
            "a": "纯 OCR 对图表坐标关系无能为力。生产中会对检测出的 Figure 区域裁图，调用多模态大模型生成结构化文字描述（例如趋势、图例、关键极值、流程图步骤），并把原图 OSS 链接挂在 metadata 里，前端回答时还能图文并茂回显原图。",
            "code": (
                "desc = vlm_describe(crop_img, '提取图表标题、坐标轴、关键数值或流程步骤')\n"
                "doc_block = {'type': 'figure', 'text': desc, 'img_url': oss_url}"
            ),
        },
    },
    {
        "id": "R02",
        "title": "文档切片策略与父子文档召回",
        "question": "Chunk 切太大还是切太小各有啥问题？父子文档召回（Parent-Child）怎么解？",
        "tags": ["Chunking", "Parent-Child", "Small-to-Big"],
        "diagram": "rag_pipeline",
        "diagram_opts": ["固定长度切分", "语义/结构切分", "父子双粒度"],
        "nowcoder": "RAG 面试必问基础",
        "intuition": {
            "headline": "像字典的索引条和正文页：用精准小词条去搜，搜到后把整段搬给模型读",
            "analogy": "把整本法律条文直接揉成一个向量，就像把一本书压缩成一句话标题，细节全糊了（大块稀释语义）；如果切得太碎，每块只有半句话“违约金按 5% 计算”，模型搜到了却不知道说的是哪种违约（小块丢上下文）。父子文档召回特别聪明：搜的时候用小块精确匹配，真正喂给大模型回答时把所属的大块完整交上去。",
            "speech": "感性上，切片大小天生是个矛盾：切太小，句子支离破碎缺上下文；切太大，无关内容太多把向量语义稀释了。父子文档召回就是鱼和熊掌兼得——用精细的小块做索引保证检索精准，搜中以后顺藤摸瓜把对应的完整父段落拿出来喂给大模型。",
        },
        "theory": {
            "headline": "Small-to-Big 解耦：检索粒度（小）与生成上下文粒度（大）不必相同",
            "points": [
                "切片演进梯度：固定字符/Token（带 overlap） → 递归结构切分（标题/段落/句号） → 语义切分",
                "Overlap 作用：防关键实体或因果跨界断裂，通常设为 chunk_size 的 10%~15%",
                "Contextual Prefix / Parent-Child：给每个子块挂 parent_id 和章节面包屑，召回后按 parent 去重聚合",
            ],
            "formula": "Retrieve(child_chunks, q) -> Unique(parent_id) -> Context(parent_chunks)",
            "speech": "理性看，切片最关键的认知是“检索粒度和生成粒度可以解耦”。先按标题和自然段做结构化递归切分，把文本切成 800 到 1500 字的父块保完整语境，再把父块切细成 200 到 300 字的子块做向量化，保留 parent_id 关联。检索时查子块保证向量聚焦，命中后映射到父块并去重，同时补上章节面包屑标题，召回率和生成完整度都会大幅提升。",
        },
        "code_demo": {
            "title": "R02_parent_child_chunk.py",
            "code": (
                "parents = {\n"
                "    'P1': '【退货政策】商品签收 7 天内可无理由退货。定制商品及拆封贴身衣物除外。',\n"
                "    'P2': '【运费说明】质量问题由商家承担运费；无理由退货由买家承担首重运费。',\n"
                "}\n"
                "children = [\n"
                "    {'id': 'c1', 'pid': 'P1', 'text': '商品签收 7 天内可无理由退货'},\n"
                "    {'id': 'c2', 'pid': 'P1', 'text': '定制商品及拆封贴身衣物除外'},\n"
                "    {'id': 'c3', 'pid': 'P2', 'text': '质量问题由商家承担运费'},\n"
                "]\n"
                "hits = [c for c in children if '无理由' in c['text'] or '除外' in c['text']]\n"
                "parent_ids = list(dict.fromkeys(c['pid'] for c in hits))\n"
                "context = [parents[pid] for pid in parent_ids]\n"
                "print([c['id'] for c in hits], parent_ids, context)"
            ),
            "steps": [
                (1, 4, "完整父段落库", "list(parents.keys())", "父块存完整的政策条款，保留前提、例外和标题语境"),
                (5, 9, "精细子块索引", "len(children)", "子块只聚焦单一语义点，每个子块都带着指向父块的 pid"),
                (10, 10, "子块精准命中", "[c['id'] for c in hits]", "用户问退货条件时同时命中 c1 和 c2 两个聚焦子块"),
                (11, 13, "去重回溯父块", "context", "按 pid 去重后只取一次 P1 全文喂给模型，既不缺例外条件也不重复占窗"),
            ],
        },
        "answer": {
            "headline": "点明大块稀释/小块断义的两难，用递归结构切分 + 父子召回解耦收口",
            "speech": "切片太大会稀释向量语义、混入噪声浪费窗口，切太小会丢失主语和例外条件。工程上我不会一刀切死固定字符，而是先按文档结构（标题、段落、表格、列表）做递归切分，配合 10% 到 15% 的重叠防止跨界断义；更关键的是做 Parent-Child 解耦：用 200~300 字的小子块（甚至加上章节路径前缀）去做向量索引保证高精准度，命中后通过 parent_id 回查并去重，把完整的父段落或前后邻居窗口送给 LLM 生成。",
            "points": [
                "先按结构边界切（标题>段落>句子），再按 Token 兜底",
                "Overlap 经验值 10%~15%，避免重复度过高浪费索引",
                "父子召回核心：小块算向量 + 父块做生成 + 按 parent_id 去重防重复",
            ],
            "code": (
                "# Anthropic Contextual Retrieval 思路：子块嵌入前拼上文档与章节路径\n"
                "embed_input = f'文档:{doc_title} > 章节:{heading_path}\\n{child_text}'\n"
                "vec = embed(embed_input)\n"
                "index.upsert(id=child_id, vector=vec, meta={'parent_id': pid})"
            ),
        },
        "follow1": {
            "q": "一个子块开头写着“它需要 10 天内提交申请”，去掉上下文根本不知道“它”是谁怎么办？",
            "a": "这就是典型的指代丢失问题。最佳实践是 Anthropic 提出的 Contextual Retrieval：入库向量化前，先用轻量模型结合所在文档摘要，给每个子块生成一两句简短的语境前缀（如“本段出自XX报销规范，说明境外差旅发票报销期限”），拼在子块前面再算 Embedding 和 BM25。",
            "code": (
                "prefix = fast_llm(f'文档背景:{doc_head}\\n请用1句话说明本片段上下文:{chunk}')\n"
                "indexed_text = f'{prefix}\\n{chunk}'"
            ),
        },
        "follow2": {
            "q": "有没有一种自动确定切片边界的“语义切分”，为什么生产未必都用它？",
            "a": "语义切分是算相邻句向量相似度，在相似度骤降点（拐点）切开。虽然理论上更符合话题边界，但在生产里成本高（入库要把每句话都算一次 Embedding）、阈值难统一调、且对结构清晰的文档（如 Markdown/制度手册）效果往往还不如标题层级切分稳定。",
            "code": (
                "sims = [cosine(emb[i], emb[i+1]) for i in range(len(emb)-1)]\n"
                "splits = [i+1 for i, s in enumerate(sims) if s < threshold]"
            ),
        },
    },
    {
        "id": "R03",
        "title": "语料去噪、清洗与近重复消重",
        "question": "知识库里存在大量网页模板噪声和高度相似的旧版本文档，怎么清洗消重？",
        "tags": ["数据清洗", "MinHash", "SimHash"],
        "diagram": "compare",
        "diagram_opts": ["精确哈希去重", "SimHash/MinHash", "版本新鲜度裁决"],
        "nowcoder": "RAG 数据治理高频追问",
        "intuition": {
            "headline": "像整理手机相册：删掉模糊截图，连拍十张只留最清晰最新的一张",
            "analogy": "你拍了一张风景连拍十次，又存了一堆“点击关注领福利”的垃圾弹窗截图。如果不清理，搜“去年旅游”时前十名全是一模一样的连拍照片，把其他景点全挤出去了。RAG 语料库一样，如果不做近重复消重，Top-5 召回结果全是被抄来抄去的同一段废话，真正有用的信息根本挤不进来。",
            "speech": "感性上，语料不去重最直接的后果就是“霸屏”。比如公司 Wiki 里同一份规范被复制了五份、网页抓取每篇都带同样的版权声明，搜 Top-5 回来的全是一个内容，直接浪费上下文还可能把旧版答案顶上来。我们要像整理相册一样：去模板噪声、去精确重复、再去高度相似的近重复。",
        },
        "theory": {
            "headline": "三级清洗漏斗：规则去噪 → 精确指纹（SHA256） → 近重复消重（MinHash+LSH / SimHash）",
            "points": [
                "规则与质量过滤：去 HTML 标签、统一编码/全半角、剔除低信息密度片段（导航栏、免责声明、乱码）",
                "精确去重用 SHA256；近重复去重在百万级不能两两 O(n²) 比较，需用 MinHash+LSH 或 SimHash 分桶",
                "保留裁决原则（Survivor Selection）：同簇重复文档优先保留最新版本、权威来源、排版完整的一份",
            ],
            "formula": "Jaccard(A, B) = |Shingles(A) ∩ Shingles(B)| / |Shingles(A) ∪ Shingles(B)|",
            "speech": "理性做清洗要搭三级漏斗。第一级用正则和启发式规则剥离 HTML、统一繁简与全半角，过滤低文字密度的模板碎块。第二级归一化空白后算 SHA256 做精确去重。第三级面对只改了几个字的搬运稿和旧版文档，先做词元 Shingling，再用 MinHash 估计 Jaccard 相似度，配合 LSH 把 O n 方降到近似线性。同一簇重复稿务必按“更新时间新、权威度高”来决定留哪一份。",
        },
        "code_demo": {
            "title": "R03_near_dedup.py",
            "code": (
                "def shingles(text, k=3):\n"
                "    t = ''.join(text.split())\n"
                "    return {t[i:i+k] for i in range(max(1, len(t)-k+1))}\n"
                "def jaccard(a, b):\n"
                "    sa, sb = shingles(a), shingles(b)\n"
                "    return round(len(sa & sb) / len(sa | sb), 3)\n"
                "docs = [\n"
                "    {'id': 'v1', 'ts': 2024, 'text': '年假按司龄计算满一年享受五天带薪年假'},\n"
                "    {'id': 'v2', 'ts': 2026, 'text': '年假按司龄计算满一年享受五天带薪年假。'},\n"
                "    {'id': 'other', 'ts': 2025, 'text': '差旅住宿一线城市每日上限六百元'},\n"
                "]\n"
                "sim_12 = jaccard(docs[0]['text'], docs[1]['text'])\n"
                "sim_13 = jaccard(docs[0]['text'], docs[2]['text'])\n"
                "kept = [d['id'] for d in sorted(docs, key=lambda x: -x['ts']) if d['id'] != 'v1']\n"
                "print(sim_12, sim_13, kept)"
            ),
            "steps": [
                (1, 3, "字符级 Shingling", "sorted(shingles('年假按司龄'))", "把连续文本切成长度为 3 的滑窗片段集合，对小幅改写非常鲁棒"),
                (4, 6, "Jaccard 相似度", "jaccard('今天天气好', '今天天气好。')", "用交并比刻画文本重合度，只差一个句号依然接近 1.0"),
                (12, 13, "检测近重复对", "(sim_12, sim_13)", "v1 与 v2 重合度高达 0.889 触发消重，与差旅规则几乎为零"),
                (14, 15, "择优保留新版", "kept", "同簇近重复按时间戳裁决，丢弃旧版 v1 保留新版 v2 和无关规则"),
            ],
        },
        "answer": {
            "headline": "按“规则清洗 → 精确哈希 → MinHash+LSH 近重复 → 择优保留”四步答",
            "speech": "我按四步治理语料：先用规则和版面特征去掉 HTML 残留、重复页眉页脚、乱码和低信息密度模板块；再用规范化文本的 SHA256 剔除完全相同的副本；接着针对微改和搬运稿，用 MinHash 加 LSH 或 SimHash 在近似线性时间内聚类近重复文档（Jaccard 阈值通常设 0.8 左右）；最后非常关键的一步是裁决留谁，按更新时间、权威等级和正文完整性保留唯一主本，防止旧政策把新政策挤出 Top-K。",
            "points": [
                "强调为何不用两两比较：百万文档 O(n²) 会算爆",
                "区分近重复（MinHash+LSH 删副本）vs 新旧冲突（保留最新权威版）",
                "召回阶段也可辅以 MMR（最大边际相关性）增加结果多样性",
            ],
            "code": (
                "# LSH 思路：把 MinHash 签名切成 b 个 band，任一 band 碰撞即列为候选对\n"
                "def lsh_buckets(sig, bands=16, rows=4):\n"
                "    return [(i, tuple(sig[i*rows:(i+1)*rows])) for i in range(bands)]"
            ),
        },
        "follow1": {
            "q": "SimHash 和 MinHash 各自更适合什么场景？",
            "a": "SimHash 把文档压成一个 64 位定长指纹，用汉明距离（如 ≤3）判定相似，内存极小，非常适合超大规模网页去重和爬虫判重；MinHash 直接无偏估计 Jaccard 相似度，配合 LSH 对段落级、知识库短文档的局部重合检测更精准。",
            "code": (
                "# SimHash 汉明距离：异或后数 1 的个数\n"
                "hamming = (fp_a ^ fp_b).bit_count()\n"
                "is_dup = hamming <= 3"
            ),
        },
        "follow2": {
            "q": "消重之后，用户搜某个宽泛问题 Top-5 还是感觉内容太相似怎么办？",
            "a": "因为不同文档可能讲的是同一句话的不同表述（语义重复而非字面重复）。这时可在检索后段加入 MMR（Maximal Marginal Relevance）重排或按 doc_id 限流（每个文档最多出 1~2 块），强行兼顾相关性与多样性。",
            "code": (
                "# MMR: λ 控制相关性，(1-λ) 惩罚与已选集合过于相似的候选\n"
                "mmr = lam * sim(q, d) - (1 - lam) * max(sim(d, s) for s in selected)"
            ),
        },
    },
    {
        "id": "R04",
        "title": "Embedding 向量原理与距离度量",
        "question": "余弦相似度、点积和欧氏距离有什么区别，Embedding 归一化后它们等价吗？",
        "tags": ["Embedding", "Cosine", "L2/IP"],
        "diagram": "compare",
        "diagram_opts": ["欧氏距离 L2", "余弦夹角 Cosine", "点积 Inner Product"],
        "nowcoder": "向量检索理论必考",
        "intuition": {
            "headline": "像把所有词搬进一座大商场：意思是“家具”的放同层，夹角越小越像",
            "analogy": "Embedding 就是给每段话发一个高维 GPS 坐标。“怎么退款”和“退钱流程”虽然没几个相同的字，但模型把它们放到紧挨着的两个门牌号。量两个地址近不近有三种尺子：欧氏距离是直线拉皮尺；余弦相似度只看两个方向夹角（不管走多远）；点积既看方向又看长度。只要大家统一站到半径为 1 的圆圈上（归一化），三把尺子的排名就一模一样。",
            "speech": "感性上，Embedding 就是把文字翻译成语义地图上的坐标，意思越接近距离越近。度量的尺子有三把：欧氏距离量直线距离，余弦相似度只看方向夹角，点积既看夹角又受向量长度影响。记住一个超级好用的结论：一旦所有向量都做完 L2 归一化，点积直接等于余弦相似度，欧氏距离平方也只差个常数，排序完全等价。",
        },
        "theory": {
            "headline": "L2 归一化下三者严格单调等价：‖x‖=‖y‖=1 时，dot = cos，L2² = 2 - 2·cos",
            "points": [
                "主流双塔文本 Embedding（BGE/OpenAI/Qwen-Emb）在对比学习训练时多采用 InfoNCE + 余弦相似度",
                "未归一化时点积受模长影响（高频词或长文本模长可能偏大），余弦相似度天然长度不变",
                "工程加速：入库前统一做 L2 归一化，在线直接选 Inner Product（IP）省去开方和除法开销",
            ],
            "formula": "cos(a,b) = a·b / (‖a‖‖b‖) ;   ‖a‖=‖b‖=1  ⇒  ‖a-b‖² = 2(1 - a·b)",
            "speech": "理性推导很简单：设向量 a 和 b 模长都是 1，那么 a 减 b 的模长平方展开就是 1 加 1 减 2 倍点积，等于 2 减 2 倍余弦。所以归一化后，余弦越大等价于点积越大，也等价于欧氏距离越小。工程里我们总是在入库前统一做 L2 归一化，索引直接选内积 IP，既保准确又省除法开方。",
        },
        "code_demo": {
            "title": "R04_vector_metrics.py",
            "code": (
                "from math import sqrt\n"
                "def l2_norm(v):\n"
                "    n = sqrt(sum(x*x for x in v))\n"
                "    return [x/n for x in v]\n"
                "def dot(a, b): return sum(x*y for x, y in zip(a, b))\n"
                "def l2_sq(a, b): return sum((x-y)**2 for x, y in zip(a, b))\n"
                "a, b = [3.0, 4.0], [6.0, 8.0]\n"
                "raw_dot, raw_l2 = dot(a, b), l2_sq(a, b)\n"
                "na, nb = l2_norm(a), l2_norm(b)\n"
                "norm_dot = round(dot(na, nb), 4)\n"
                "norm_l2_sq = round(l2_sq(na, nb), 4)\n"
                "check = round(2 - 2 * norm_dot, 4)\n"
                "print(raw_dot, raw_l2, norm_dot, norm_l2_sq, check)"
            ),
            "steps": [
                (1, 6, "定义归一化与度量", "l2_norm([3.0, 4.0])", "向量 [3, 4] 模长是 5，归一化后落在单位圆上"),
                (7, 8, "未归一化会误判", "(raw_dot, raw_l2)", "a 和 b 方向完全一致只是差两倍长度，未归一化的欧氏距离却高达 25"),
                (9, 11, "归一化后点积等于余弦", "(norm_dot, norm_l2_sq)", "归一化后两者完全重合，内积为 1.0，欧氏距离平方归零"),
                (12, 13, "验证恒等式", "norm_l2_sq == check", "L2² 与 2 - 2·dot 严格相等，工程中选 IP 算得最快"),
            ],
        },
        "answer": {
            "headline": "直接给出归一化等价结论 + 对比学习训练目标 + 选型/换模注意点",
            "speech": "余弦看方向、欧氏看直线距离、点积同时看方向和模长。最核心的结论是：只要向量预先做了 L2 归一化，三者的排序结果严格等价，满足 dot 等于 cos、L2 平方等于 2 减 2 倍 cos。工程上因为省掉了在线除以模长的开销，我都会在入库和查询时统一归一化，并把向量库的 metric 配成 Inner Product 或 Cosine。此外要注意：不同版本 Embedding 模型的向量空间完全不可比，换模型必须全量重算索引。",
            "points": [
                "给出定量关系式：‖a-b‖² = 2(1 - cos)",
                "点出查询前缀/非对称检索指令（如 BGE query instruction）",
                "提醒：绝不能把两种 Embedding 模型的向量混存在同一集合",
            ],
            "code": (
                "# 非对称检索：query 与 doc 区分前缀（视具体模型要求）\n"
                "q_vec = l2_norm(model.encode('Represent this sentence for searching: ' + query))\n"
                "d_vec = l2_norm(model.encode(chunk_text))\n"
                "score = dot(q_vec, d_vec)  # 等价于 cosine"
            ),
        },
        "follow1": {
            "q": "Embedding 维度从 1536 降到 512 真的会掉很多效果吗？什么是 Matryoshka（MRL）？",
            "a": "传统模型直接截断会崩，但支持 Matryoshka Representation Learning（俄罗斯套娃表征，如 OpenAI text-embedding-3、BGE-M3/Qwen3-Emb）的模型在训练时就约束前 256/512/1024 维各自独立可用。截取前 512 维并重新 L2 归一化，显存砍掉 2/3，常见任务召回率通常只降 1% 左右。",
            "code": (
                "def mrl_slice(vec, dim=512):\n"
                "    sub = vec[:dim]\n"
                "    n = sum(x*x for x in sub) ** 0.5\n"
                "    return [x / n for x in sub]  # 截断后必须重新归一化！"
            ),
        },
        "follow2": {
            "q": "为什么有时两个句子字面意思完全相反（“允许退款” vs “禁止退款”），余弦相似度却高达 0.92？",
            "a": "因为通用 Embedding 编码的是主题共现空间，两句话共享大量领域词（“退款”“订单”），在话题簇里挨得很近，对单个否定词极不敏感。因此 RAG 不能只靠向量得分阈值盲目放行，必须叠加 BM25/关键词校验以及 Cross-Encoder Rerank 精细判别。",
            "code": (
                "# 强语义反义干扰：必须靠 Reranker 做词级交叉注意力判断\n"
                "rerank_score = cross_encoder.predict([(query, doc)])"
            ),
        },
    },
    {
        "id": "R05",
        "title": "多语言与专业术语召回",
        "question": "中文问英文文档，或者用户搜缩写/型号 `ERR_5021`，纯向量召回总是失灵怎么办？",
        "tags": ["多语言", "专业术语", "领域适配"],
        "diagram": "rag_pipeline",
        "diagram_opts": ["术语同义词扩展", "多语言向量空间", "混合/微调适配"],
        "nowcoder": "企业垂直 RAG 高频题",
        "intuition": {
            "headline": "像跨国医院会诊：医学黑话要带翻译词典，病历编号得靠精准字面查",
            "analogy": "用户问“心梗怎么急救”，文档写的是英文“acute myocardial infarction”；或者运维查错误码 `ERR_5021`，通用向量模型没见过这串内部代号，把它当乱码胡乱放了个地方。解决之道很朴素：黑话缩写先查同义词词典做扩展，型号和错误码走字面精确检索，跨语言统一用多语言 Embedding 或把查询翻译成文档主语言。",
            "speech": "感性看，通用向量模型最怕两件事：一是中英文跨语言隔阂，二是公司内部黑话、型号和错误码。因为它在预训练时没见过你们的私有代号，很难把词对齐。实战里别迷信换一个更大的向量模型就全解决，而是把术语词典扩展、字面 BM25 检索和多语言对齐组合起来打。",
        },
        "theory": {
            "headline": "三管齐下：Query 术语归一化 + 字面/稀疏混合召回 + 领域 Embedding 微调/对比学习",
            "points": [
                "跨语言场景：选多语言对齐模型（BGE-M3 / E5-multilingual），高精需求可加 Query 翻译成双语并发搜",
                "私有术语/错误码：建企业 Glossary（简称↔全称↔英文名↔旧称），配自定义分词器防止错误码被切碎",
                "领域语义鸿沟：攒 5k~50k 条业务 (query, pos_doc, hard_neg_doc) 三元组微调 Embedding（InfoNCE Loss）",
            ],
            "formula": "q' = Expand(q, Glossary) ;  Recall = Hybrid(Dense_multi(q'), BM25_custom(q'))",
            "speech": "理性治这个问题按成本从低到高分三档。第一档零训练成本：建领域同义词表和自定义分词字典，确保 ERR_5021 不被切碎，并且把缩写展开成全称。第二档是架构级：换用多语言对齐的 Embedding，并且务必开启 BM25 字面检索接住冷门编号和型号。第三档是效果天花板：用线上点击日志或合成 QA 对挖掘难负样本，微调领域 Embedding 和 Reranker。",
        },
        "code_demo": {
            "title": "R05_glossary_expand.py",
            "code": (
                "glossary = {\n"
                "    'K8S': ['Kubernetes', '容器编排'],\n"
                "    '心肌梗死': ['心梗', 'acute myocardial infarction', 'AMI'],\n"
                "}\n"
                "def expand_query(q, glossary):\n"
                "    terms = [q]\n"
                "    for k, syns in glossary.items():\n"
                "        if k in q or any(s in q for s in syns):\n"
                "            terms.extend([k] + syns)\n"
                "    return list(dict.fromkeys(terms))\n"
                "q1 = expand_query('K8S 报 ERR_5021 怎么办', glossary)\n"
                "q2 = expand_query('心梗 急诊处理', glossary)\n"
                "has_code = 'ERR_5021' in q1[0]\n"
                "print(q1, q2, has_code)"
            ),
            "steps": [
                (1, 4, "领域同义词表", "list(glossary.keys())", "把内部缩写、中英文全称和俗称统一维护在热更新词表里"),
                (5, 10, "双向扩展逻辑", "expand_query('K8S 超时', glossary)", "不管用户搜全称还是简称，都自动补齐其他等价写法并去重"),
                (11, 12, "跨语言与黑话展开", "q2", "搜中文“心梗”自动带上英文 AMI 和学名，直接打通中英文文档"),
                (13, 14, "原词错误码保留", "has_code", "同时完整保留原始查询里的 ERR_5021 给 BM25 做字面精准锁定"),
            ],
        },
        "answer": {
            "headline": "低成本词典+分词+混合召回打底，跨语言双语查询，最后补微调路径",
            "speech": "纯通用向量最怕私有缩写、错误码和跨语言。我按投入产出比做三层：第一，维护可热更新的企业术语词典做 Query 同义词/中英文扩展，并在 BM25 分词器里保护型号和错误码（如 `ERR_5021`）不被标点切碎；第二，检索底座切换为 BGE-M3 等多语言对齐模型，并强制开启 Dense+BM25 混合召回；第三，如果业务沉淀了足够标注数据，再用难负样本（Hard Negatives）对 Embedding 和 Reranker 做 LoRA/全参对比学习微调。",
            "points": [
                "自定义 Tokenizer / 关键词 regex 提取：专治错误码、SKU、合同编号",
                "术语表支持双向映射（俗称↔标准名↔英文缩写）",
                "微调核心是挖“看起来很像但答不对”的 Hard Negatives",
            ],
            "code": (
                "import re\n"
                "def extract_exact_codes(q):\n"
                "    # 精确提取错误码、单号、版本号走字面强过滤或高权 BM25\n"
                "    return re.findall(r'\\b[A-Z]{2,}_\\d+\\b|\\bV\\d+\\.\\d+\\b', q)"
            ),
        },
        "follow1": {
            "q": "做同义词扩展时，如果“苹果”同时指水果和 Apple 公司，胡乱扩展把召回污染了怎么办？",
            "a": "不要盲目做全局无条件替换，而是在词表里带上 domain/tag 条件，或者结合 Query Rewrite 上下文做消歧后再扩写；另外把扩展词放进低权重 OR 分支，原始词保留更高权重，避免扩展词反客为主。",
            "code": (
                "# Elasticsearch/OpenSearch 查询权重倾斜\n"
                "query = f'({orig_q})^3 OR ({expanded_terms})^1'"
            ),
        },
        "follow2": {
            "q": "微调 Embedding 时，随机负样本和难负样本（Hard Negatives）效果差多少？",
            "a": "差非常多。随机负样本（比如搜“退货”拿“量子力学”做负例）模型闭着眼就能分开，学不到细粒度判别力；难负样本是先用初版检索召回 Top-50 里“不含答案但字面/话题很像”的文档，强迫模型区分真正答案和似是而非的干扰项，MRR/NDCG 提升最明显。",
            "code": (
                "# 难负样本挖掘流程\n"
                "cands = initial_retriever.search(q, top_k=50)\n"
                "hard_negs = [d for d in cands if d.id != pos_doc_id][:5]"
            ),
        },
    },
    {
        "id": "R06",
        "title": "TF-IDF 原理、局限与工程定位",
        "question": "都有大模型和向量了，面试为什么还要问 TF-IDF？它的局限是什么？",
        "tags": ["TF-IDF", "倒排索引", "稀疏检索"],
        "diagram": "bm25",
        "diagram_opts": ["词频 TF", "逆文档频率 IDF", "三大核心局限"],
        "nowcoder": "经典 IR 基础必考",
        "intuition": {
            "headline": "像猜关键词打分：“的”到处都有不值钱，“胰腺炎”罕见出现就是重点",
            "analogy": "判断一篇文章讲不讲“退款”，看两个事：第一，这篇文章里“退款”出现了几次（TF，词频越高越相关）；第二，全库一万篇文章里有多少篇也写了“退款”（IDF，越罕见越有区分度）。“的、是、我们”每篇都有，权重接近零；一个罕见专有名词出现一次就很有分量。",
            "speech": "感性上，TF-IDF 就是朴素的词频打分法：一个词在本篇文章里出现越多、在别的文章里越稀罕，它就越能代表这篇文章。虽然它很古老，但它是理解 BM25 和现代稀疏检索的必经台阶，而且在查冷门编号、做快速关键词过滤时依然便宜好用。",
        },
        "theory": {
            "headline": "TF(t,d) × IDF(t)：直观简洁，但存在词频线性爆炸、缺文档长度惩罚、无语义理解三大局限",
            "points": [
                "TF-IDF 公式：TF 衡量词在文档内重要性，IDF = log(N / (df + 1)) 压制高频停用词",
                "局限 1（无饱和）：同一个词出现 100 次得分是出现 10 次的 10 倍，容易被堆砌关键词作弊",
                "局限 2（无长度归一化）：长文档天然包含更多词，容易碾压短而精准的 FAQ 答案",
            ],
            "formula": "TFIDF(t,d) = TF(t,d) × log((N + 1) / (df(t) + 1)) + 1",
            "speech": "理性看 TF-IDF 的三个硬伤，正好就是 BM25 要修的东西。第一，词频没有饱和上限，堆砌一百个关键词得分就虚高十倍；第二，没有合理的文档长度归一化，长文档天然占便宜；第三，基于精确字面匹配，解决不了同义词和语义改写。但在倒排索引里它计算极快、零 GPU 成本、解释性强。",
        },
        "code_demo": {
            "title": "R06_tfidf_calc.py",
            "code": (
                "from math import log\n"
                "docs = [\n"
                "    ['退款', '订单', '的'],\n"
                "    ['退款', '退款', '退款', '流程', '的'],\n"
                "    ['发票', '报销', '的'],\n"
                "]\n"
                "N = len(docs)\n"
                "def idf(term):\n"
                "    df = sum(1 for d in docs if term in d)\n"
                "    return round(log((N + 1) / (df + 1)) + 1, 3)\n"
                "def tfidf(doc, term):\n"
                "    tf = doc.count(term) / len(doc)\n"
                "    return round(tf * idf(term), 3)\n"
                "w_stop, w_key = idf('的'), idf('退款')\n"
                "scores = [tfidf(d, '退款') for d in docs]\n"
                "print(w_stop, w_key, scores)"
            ),
            "steps": [
                (1, 6, "三篇示例文档", "len(docs)", "停用词“的”在三篇里全出现了，而“退款”只出现在前两篇"),
                (7, 10, "IDF 压制常见词", "idf('发票')", "越稀有的词 IDF 越高，只出现一次的“发票”区分度最高"),
                (11, 14, "对比停用词与关键词", "(w_stop, w_key)", "“的”的 IDF 仅 1.0，而“退款”高出不少，自动凸显主题词"),
                (15, 16, "文档相关性打分", "scores", "第二篇堆叠三次“退款”得分最高，第三篇不含该词严格得 0"),
            ],
        },
        "answer": {
            "headline": "讲透 TF/IDF 各自物理含义 + 点明三大局限顺滑过渡到 BM25",
            "speech": "TF-IDF 用两个直觉乘出关键词权重：TF 看词在当前文档是否高频核心，IDF 用对数逆文档频率压制“的、是”这类到处都有的常见词。它的工程定位是轻量、零 GPU、可解释的稀疏基线和标签抽取器，但不适合直接做主力 RAG 召回，原因有三点：一是原生词频线性增长无饱和，易被堆词欺骗；二是缺对文档长度的弹性惩罚，偏袒长文；三是纯字面不理解同义词。所以工业界关键词召回一般直接上它的升级版 BM25。",
            "points": [
                "物理含义：词内重要度（TF）× 全局区分度（IDF）",
                "三大局限：无 TF 饱和、长度偏置、无跨词语义",
                "工程定位：关键词提取、冷启动基线、为 BM25 铺垫",
            ],
            "code": (
                "# TF 线性无饱和 vs 对数/BM25 饱和\n"
                "tf_raw = count                     # 出现100次就是100倍\n"
                "tf_sublinear = 1 + math.log(count) # 边际收益递减"
            ),
        },
        "follow1": {
            "q": "倒排索引（Inverted Index）是怎么让 TF-IDF/BM25 在百万文档里毫秒级查完的？",
            "a": "正向存“文档→词列表”，扫描要 O(N)；倒排索引反过来存“词→[(doc_id, tf, pos), ...]”的有序列表（Posting List）。查询时只拉取 Query 里那几个词的 Posting List 做归并求交/打分，完全不用扫无关文档，所以耗时只和命中的文档数相关。",
            "code": (
                "inverted = {\n"
                "    '退款': [(0, 1), (1, 3)],\n"
                "    '发票': [(2, 1)],\n"
                "}\n"
                "hits = inverted.get('退款', [])  # O(1) 定位候选"
            ),
        },
        "follow2": {
            "q": "为什么 IDF 公式里一般都要加 `log` 和 `+1` 平滑？",
            "a": "加 `+1` 平滑（分母 df+1）是防止某个未见过的新词（df=0）导致除零崩溃，分子也加 1 保持对称；加 `log` 是防止超罕见词（例如全库只出现 1 次的错别字）的权重比常见核心词大一万倍，把概率空间压缩到平滑合理的量级。",
            "code": (
                "# 百万库下 df=1 vs df=10000\n"
                "# 不取log: 1000000 vs 100 (相差10000倍)\n"
                "# 取log:   13.8 vs 4.6    (平滑可控)"
            ),
        },
    },
    {
        "id": "R07",
        "title": "BM25 原理与计算公式",
        "question": "手写 BM25 公式，解释参数 k1 和 b 的物理意义及工程调参方向？",
        "tags": ["BM25", "k1 与 b", "稀疏检索"],
        "diagram": "bm25",
        "diagram_opts": ["TF 饱和曲线 k1", "长度归一化 b", "ES/OpenSearch 调参"],
        "nowcoder": "RAG 混合检索高频必考",
        "intuition": {
            "headline": "像吃包子：前两个最解饿，吃到第十个再吃也加不了多少分（边际递减）",
            "analogy": "TF-IDF 是个傻评委，文章里写十遍“退款”就给十倍分。BM25 聪明多了，加了两条人性化规矩：第一条（k1）叫“吃包子饱和”，一个词从 0 次变成 1 次涨分猛，从 5 次变成 10 次几乎不再涨，防堆词作弊；第二条（b）叫“公平秤”，一篇三千字长文里出现 1 次“退款”很正常，但二十字短标题里出现 1 次“退款”含金量高得多。",
            "speech": "感性记住 BM25，它就在 TF-IDF 基础上打了两个神仙补丁。第一是参数 k1 控制的词频饱和，像吃包子边际递减，词出现十次不会给十倍分；第二是参数 b 控制的文档长度归一化，避免三千字大长文靠字数多欺负短而精的答案。",
        },
        "theory": {
            "headline": "Okapi BM25：带饱和上限的词频项 + 相对平均文档长度的归一化分母",
            "points": [
                "k1（默认 1.2~1.5）：控制 TF 饱和速度。k1=0 退化为词出现与否（布尔 0/1）；k1 越大饱和越慢",
                "b（默认 0.75）：控制长度惩罚强度。b=0 完全不考虑文档长度；b=1 按长度比例严格归一化",
                "BM25 的 IDF 在极高频词（df > N/2）可能变负，Lucene/ES 实践常用 log(1 + (N-df+0.5)/(df+0.5)) 保非负",
            ],
            "formula": "BM25(q,d) = Σ IDF(t) · [f(t,d)·(k1+1)] / [f(t,d) + k1·(1 - b + b·|d|/avgdl)]",
            "speech": "理性看公式，分子是 f 乘 k1 加 1，分母是 f 加 k1 乘归一化长度因子。观察极限就能秒懂：当 f 趋向无穷大时，词频项收敛到上限 k1 加 1，绝不爆炸；当文档长度 |d| 等于全库平均长度 avgdl 时，长度因子刚好等于 1。b 控制长度惩罚力度，长短悬殊大的知识库通常保留 0.75，切块长度很均匀时可以适当把 b 调小到 0.3 到 0.5。",
        },
        "code_demo": {
            "title": "R07_bm25_demo.py",
            "code": (
                "from math import log\n"
                "def bm25_tf(f, dl, avgdl, k1=1.2, b=0.75):\n"
                "    norm = 1 - b + b * (dl / avgdl)\n"
                "    return round((f * (k1 + 1)) / (f + k1 * norm), 3)\n"
                "def bm25_idf(N, df):\n"
                "    return round(log(1 + (N - df + 0.5) / (df + 0.5)), 3)\n"
                "# 观察 TF 饱和：1 -> 3 -> 20 次\n"
                "sat = [bm25_tf(f, dl=100, avgdl=100) for f in (1, 3, 20)]\n"
                "# 观察长度惩罚：同出现 2 次，短文 vs 长文\n"
                "len_cmp = (bm25_tf(2, dl=40, avgdl=100), bm25_tf(2, dl=400, avgdl=100))\n"
                "idf_rare = bm25_idf(N=1000, df=5)\n"
                "print(sat, len_cmp, idf_rare)"
            ),
            "steps": [
                (1, 4, "BM25 饱和词频项", "bm25_tf(1, 100, 100)", "当文档长度等于平均长度 avgdl 时，分母长度因子刚好是 1"),
                (5, 6, "Lucene 非负 IDF", "bm25_idf(1000, 600)", "外层加 1 保证即使 df 超过半数文档，IDF 依然大于 0 不为负"),
                (7, 8, "验证饱和上限", "sat", "词频从 3 暴涨到 20（近 7 倍），分数只从 1.571 缓慢涨到 2.075，逼近上限 2.2"),
                (9, 12, "验证长度公平性", "len_cmp", "同样出现 2 次，40 字短文得分显著高于 400 字长文，精准打击水分"),
            ],
        },
        "answer": {
            "headline": "写清公式结构，用极限思维秒讲 k1（饱和）和 b（长度惩罚）与 RAG 调参",
            "speech": "BM25 是 TF-IDF 的工业级升级版，核心是在 TF 项引入两个关键参数。一是 k1 控制词频饱和：当词频 f 增大时，分数逐渐收敛到上限 k1+1，避免堆词作弊，k1=0 就退化成布尔匹配；二是 b 控制文档长度归一化，相对于全库平均长度 avgdl 惩罚过长文档、照顾短而精准的标题或 FAQ，b=0 则关闭长度惩罚。在 RAG 切块场景因为块长相对均匀，我一般会把 b 从默认 0.75 略微调低到 0.3~0.5，并配合中文分词器和 Lucene 非负 IDF 使用。",
            "points": [
                "用极限行为说清：f→∞ 收敛到 k1+1；|d|=avgdl 时长度因子=1",
                "说明 Lucene 非负 IDF 改良（防常见词负分）",
                "点出 RAG 均匀 Chunk 场景可适度降低 b 值的调参经验",
            ],
            "code": (
                "# Elasticsearch 自定义 BM25 参数\n"
                "'similarity': {\n"
                "    'rag_bm25': {'type': 'BM25', 'k1': 1.2, 'b': 0.4}\n"
                "}"
            ),
        },
        "follow1": {
            "q": "中文做 BM25 检索，最容易踩的工程坑是什么？",
            "a": "一是分词器选错：用默认 standard 分词会把中文切成一个个单字，导致“银行”和“行车”乱碰撞；二是新词/业务词切碎：必须挂 IK/Jieba + 业务自定义词典 + 保护数字字母型号；三是短字段和正文字段权重混一起，应该给 title 字段更高的 boost。",
            "code": (
                "# 多字段加权检索：标题命中权重大于正文\n"
                "query = {'multi_match': {'query': q, 'fields': ['title^3', 'section^2', 'body']}}"
            ),
        },
        "follow2": {
            "q": "如果 RAG 系统里已经有了 BGE-M3 这类自带稀疏权重（Lexical Weights）的模型，还要不要独立 BM25？",
            "a": "如果数据规模中小且不想多维护一个 ES 集群，用 BGE-M3 的 learned sparse（类似 SPLADE）能省掉一套组件；但如果强调绝对精确匹配（错误码、单号、刚新增的热词、强权限过滤），传统倒排 BM25 零幻觉、不受词表 OOV 影响，依然不可替代。",
            "code": (
                "# BGE-M3 可一次前向同时输出 dense + sparse + colbert\n"
                "out = bge_m3.encode(texts, return_dense=True, return_sparse=True)"
            ),
        },
    },
    {
        "id": "R08",
        "title": "混合检索与 RRF 倒数排名融合",
        "question": "Dense 向量分和 BM25 分数量纲完全不同，怎么融合？为什么大家偏爱 RRF？",
        "tags": ["Hybrid Search", "RRF", "分数融合"],
        "diagram": "rag_pipeline",
        "diagram_opts": ["BM25 稀疏召回", "Dense 向量召回", "RRF 排名融合"],
        "nowcoder": "RAG 架构必考核心题",
        "intuition": {
            "headline": "像十项全能赛：百米秒数和跳远米数不能直接相加，那就按名次积分",
            "analogy": "向量检索打出的分数在 0 到 1 之间，BM25 打出的分数可能是 2.5 到 38.7，直接加在一起就像把身高厘米数和考试分数相加，毫无道理。RRF（倒数排名融合）特别巧妙：它根本不看原始分数，只看每篇文档在各自榜单排第几名。第一名加 1/(60+1)，第二名加 1/(60+2)，两榜都靠前的文档自然冲到总榜第一。",
            "speech": "感性理解 RRF，就是别把秒表和米尺的数字硬加。Dense 向量分在零到一，BM25 没上界，量纲根本不对等。RRF 直接扔掉原始分数只看名次：谁排得靠前谁就多拿一点倒数积分。两边都进前十的文档会稳稳排最前面，只在一个榜单排第一的也不会被彻底埋没，既简单又极其抗异常值。",
        },
        "theory": {
            "headline": "RRF(d) = Σ w_i / (k + rank_i(d))：免校准、抗量纲漂移、对单路高分长尾稳健",
            "points": [
                "线性加权（α·norm(dense) + (1-α)·norm(bm25)）需做 Min-Max/Z-score 归一化，极易受异常高分和 Query 分布漂移影响",
                "RRF 常数 k（经验默认 60）：防止 rank=1（1/1）碾压 rank=2（1/2），让融合曲线更平滑",
                "缺点：丢弃了分值差距信息（例如 BM25 远超第二名的绝对匹配优势被抹平），因此后接 Rerank 效果最佳",
            ],
            "formula": "RRF(d) = Σ_{r ∈ R}  w_r / (k + rank_r(d)),   rank ≥ 1, k ≈ 60",
            "speech": "理性看，线性加权归一化需要在线统计分值分布，一旦某个词触发了超高的 BM25 分数，就会把其他文档压成零。RRF 完全绕开了分数校准，用 1 除以 k 加名次来累加得分。常数 k 默认取 60，目的是避免第一名比第二名权重翻倍，让“双榜共振”的优势自然浮现。它的唯一缺点是丢掉了分数间隔，所以在 RRF 初筛 Top-50 后再接 Cross-Encoder Rerank 是黄金搭档。",
        },
        "code_demo": {
            "title": "R08_rrf_fusion.py",
            "code": (
                "def rrf_fuse(rankings, weights=None, k=60):\n"
                "    weights = weights or [1.0] * len(rankings)\n"
                "    scores = {}\n"
                "    for rank_list, w in zip(rankings, weights):\n"
                "        for rank, doc_id in enumerate(rank_list, start=1):\n"
                "            scores[doc_id] = scores.get(doc_id, 0.0) + w / (k + rank)\n"
                "    return sorted(((d, round(s, 5)) for d, s in scores.items()), key=lambda x: -x[1])\n"
                "\n"
                "dense_rank = ['D1', 'D2', 'D3', 'D4']\n"
                "bm25_rank  = ['D3', 'D5', 'D1', 'D6']\n"
                "fused = rrf_fuse([dense_rank, bm25_rank], k=60)\n"
                "weighted = rrf_fuse([dense_rank, bm25_rank], weights=[0.7, 0.3], k=60)\n"
                "print(fused[:3], weighted[:3])"
            ),
            "steps": [
                (1, 7, "通用 RRF 融合函数", "rrf_fuse([['A', 'B'], ['B', 'A']], k=60)", "只需传入各自有序 doc_id 列表，完全不依赖原始分数尺度和分布"),
                (9, 10, "双路召回榜单", "(dense_rank[0], bm25_rank[0])", "向量榜第一是 D1，关键词榜第一是 D3，两路结果天然互补"),
                (11, 11, "等权融合共振", "fused[:3]", "D1（第1+第3）和 D3（第3+第1）双榜共振并列最高，压过单榜选手"),
                (12, 13, "带权偏好调节", "weighted[:3]", "根据业务需求调高语义权重 0.7 后，向量榜首 D1 顺理成章升到第一"),
            ],
        },
        "answer": {
            "headline": "讲清“为何不直接相加”→ RRF 公式与 k=60 作用 → 丢分差缺陷由 Rerank 兜底",
            "speech": "Dense 向量和 BM25 分数量纲完全不同，分布形状也差得很远，直接线性相加或 Min-Max 归一化极易被离群高分带偏。RRF 的聪明之处在于完全抛弃原始分，只按名次累加 w 除以 k 加 rank。常数 k 取 60 是为了平滑头部差距，让两路召回都靠前的文档稳稳胜出。当然 RRF 丢掉了原始分差信息，所以我的标准 RAG 链路是：BM25 + Dense 各自召回 Top-50 → RRF 融合取 Top-30 → 再交给 Cross-Encoder Rerank 精排取 Top-5。",
            "points": [
                "明确对比：线性加权（需校准）vs RRF（免校准、鲁棒）",
                "解释 k=60：平滑 rank=1 与 rank=2 的悬殊比例",
                "点出标准三段式：Hybrid → RRF → Rerank",
            ],
            "code": (
                "bm25_ids = bm25_search(q, top_k=50)\n"
                "vec_ids  = dense_search(q, top_k=50)\n"
                "cand_ids = [d for d, _ in rrf_fuse([bm25_ids, vec_ids], k=60)[:30]]\n"
                "top5     = reranker.rank(q, [docs[i] for i in cand_ids])[:5]"
            ),
        },
        "follow1": {
            "q": "什么时候需要用加权 DBSF/Min-Max 融合而不是等权 RRF？",
            "a": "当你确定某一路高度可信时——例如用户输入了精确错误码 `ERR_5021`，此时 BM25 第 1 名分数可能是第 2 名的 5 倍，RRF 会抹平这种碾压优势；可以在路由层动态识别精确代码后调高 BM25 的 RRF 权重 w，或者先走精确词过滤。",
            "code": (
                "has_code = bool(re.search(r'[A-Z]+_\\d+', q))\n"
                "weights = [0.3, 0.7] if has_code else [0.6, 0.4]  # [dense, bm25]"
            ),
        },
        "follow2": {
            "q": "如果同一篇文档在 Dense 排第 1，但根本没进 BM25 前 50 名，RRF 怎么计分？",
            "a": "没进某路 Top-K 候选的文档，在该路贡献为 0（不累加）。为了避免双路交集太少导致长尾丢失，每路初召的 Top-K 通常要放宽到最终需要的 5~10 倍（例如最终只要 5 块，每路各召 40~60 块再做 RRF）。",
            "code": (
                "# RRF 只累加命中榜单：未上榜贡献 0\n"
                "# 若只要 5 条，初召建议取 50 条扩大交集机会"
            ),
        },
    },
    {
        "id": "R09",
        "title": "HNSW 底层构建与搜索过程",
        "question": "向量库为什么能毫秒级查百万向量？讲讲 HNSW 的多层跳表图原理和三大参数？",
        "tags": ["HNSW", "ANN", "向量索引"],
        "diagram": "hnsw",
        "diagram_opts": ["多层小世界跳表", "自顶向下贪心", "M/efC/efS 权衡"],
        "nowcoder": "向量数据库底层必考",
        "intuition": {
            "headline": "像坐高铁再换地铁再步行：高层大跨步飞过去，底层精挑细选找门口",
            "analogy": "你要从北京去上海找一家奶茶店。傻瓜暴力搜索是迈着步子扫街全国（O(N)）。HNSW 建了一套立体交通网：最顶层是稀疏的航空/高铁网，一步跨半个中国迅速空降到上海附近；中层是地铁网快速逼近商圈；最底层是密集街道网，挨家挨户精搜最近的奶茶店，几毫秒就搞定。",
            "speech": "感性理解 HNSW，就是把“跳表”的思想搬到了多维图上。暴力搜一百万个向量得挨个算一百万次点积，太慢了。HNSW 盖了几层楼：顶层节点极少但跨度很大，负责大步空降逼近目标区域；越往下层节点越密，一步步缩小包围圈；到了最底层做小范围精搜，用极少的距离计算就能拿到接近精确的 Top-K。",
        },
        "theory": {
            "headline": "Hierarchical Navigable Small World：索引构建指数衰减选层 + 检索自顶向下贪心 + 底层 beam search",
            "points": [
                "M（默认 16~32）：每个节点每层最大出边数，M 越大连通性越好、召回越高，但内存占得越多",
                "efConstruction（默认 100~200）：建图时维护的动态候选集大小，决定索引质量与构建耗时",
                "efSearch（查询期可调，≥TopK）：底层搜索候选队列大小，直接控制延迟与召回率的在线旋钮",
            ],
            "formula": "Search_cost ≈ O(log N) ;   Level(x) = floor(-ln(U(0,1)) · m_L),  m_L = 1/ln(M)",
            "speech": "理性看 HNSW 检索分两阶段：高层（L 到 1）每层只维护 1 个当前最近点做贪心跳跃，逼近不了就下楼作为下一层起点；到达第 0 层后，展开大小为 efSearch 的优先队列做广度贪心搜索直到最优候选不再改善。调参就记三个：M 管图连边和内存，efConstruction 管建图质量，efSearch 是线上唯一随时可调的“速度—召回”旋钮。",
        },
        "code_demo": {
            "title": "R09_hnsw_greedy.py",
            "code": (
                "from math import log\n"
                "def assign_level(u, M=16):\n"
                "    return int(-log(u) * (1.0 / log(M)))\n"
                "layers = [\n"
                "    [0, 50, 100],                  # L2 稀疏高铁层\n"
                "    [0, 20, 40, 50, 70, 90, 100],  # L1 地铁层\n"
                "    list(range(0, 101, 5)),        # L0 密集街道层\n"
                "]\n"
                "def greedy_search(layers, target):\n"
                "    hops = []\n"
                "    for li, nodes in enumerate(layers):\n"
                "        cur = min(nodes, key=lambda x: abs(x - target))\n"
                "        hops.append((f'L{len(layers)-1-li}', cur))\n"
                "    return hops\n"
                "path = greedy_search(layers, target=68)\n"
                "lvl_sample = [assign_level(u) for u in (0.8, 0.05, 0.002)]\n"
                "print(path, lvl_sample)"
            ),
            "steps": [
                (1, 3, "指数衰减选层", "assign_level(0.01, 16)", "绝大多数节点只待在底层，极少数幸运节点升上高层当高速枢纽"),
                (4, 8, "三层图拓扑", "len(layers[2])", "越往高层节点越稀疏跨度越大，底层包含完整节点集合"),
                (9, 15, "自顶向下逼近", "path", "找 68 号目标：L2 落到 50，L1 跳到 70，L0 精准停在 70 附近，只跳了几步"),
                (16, 17, "高层节点稀缺性", "lvl_sample", "随机值 0.8/0.05/0.002 分别落入 L0/L1/L2，自然形成金字塔"),
            ],
        },
        "answer": {
            "headline": "高铁→地铁→步行类比 + 建图与搜索两阶段 + M/efConstruction/efSearch 三参数",
            "speech": "HNSW 本质是多维空间里的多层跳表图。构建时按指数衰减概率给节点分配最高层，越往上越稀疏负责长程跳跃，每层用邻居启发式选边保证各方向连通。查询时从最高层入口出发，高层做 ef=1 的贪心跳跃迅速逼近，到达第 0 层后展开大小为 efSearch 的动态队列做精搜，复杂度近似对数级。三大核心参数：M 控制最大邻居数（内存与召回），efConstruction 控制建图质量，efSearch 是在线随时可调的延迟与召回权衡旋钮。",
            "points": [
                "两阶段：上层贪心定位（ef=1）→ 底层队列精搜（ef=efSearch）",
                "三大旋钮：M（内存/度）、efConstruction（建图）、efSearch（查询）",
                "补充硬伤：原生不支持硬删除（标 Tombstone），大规模过滤需防召回坍缩",
            ],
            "code": (
                "# 常见向量库（Qdrant/Milvus/pgvector）调优配置\n"
                "hnsw_params = {\n"
                "    'M': 16,                # 常用 16~32，高维/高召回可增至 48\n"
                "    'ef_construct': 200,    # 离线建图只付一次成本\n"
                "    'ef_search': 128,       # 在线压测调参满足 P99 与 Recall@10\n"
                "}"
            ),
        },
        "follow1": {
            "q": "HNSW 最怕的“带元数据过滤查询（Filtered Search）”为什么有时召回率暴跌到 0？",
            "a": "因为 Post-filtering 是先在全图搜出 efSearch 个近邻再删掉不符合过滤条件（如 tenant_id）的节点。如果目标租户只占总库 1%，100 个近邻里可能 1 个都没有。工业界解法是：极高选择率切回暴力扫描/倒排，中等选择率用 ACORN/迭代扫描（Iterative Scan），大租户直接物理分库或建独立索引。",
            "code": (
                "# 工程自适应路由\n"
                "if filter_selectivity < 0.01:\n"
                "    return exact_scan_with_filter(q, filter_mask)\n"
                "return hnsw_iterative_search(q, filter_mask, ef=256)"
            ),
        },
        "follow2": {
            "q": "一千万条 1536 维 float32 向量光裸数据要多大内存，怎么省钱？",
            "a": "光裸向量就是 10M × 1536 × 4 字节 ≈ 61 GB，加上 HNSW 图邻接表大约 80~100 GB 内存。降本四招：MRL 降维（1536→512 省 2/3）、Scalar Quantization（int8 省 4 倍）、Product/Binary Quantization（PQ/BQ 省 8~32 倍，配少量全精度重排保召回）、以及 DiskANN 把图放 NVMe SSD。",
            "code": (
                "# 1000万条 1536维 float32 内存估算\n"
                "raw_gb = 10_000_000 * 1536 * 4 / (1024**3)  # ~57.2 GiB\n"
                "int8_gb = raw_gb / 4                       # ~14.3 GiB"
            ),
        },
    },
    {
        "id": "R10",
        "title": "Rerank 交叉编码器重排与延迟预算",
        "question": "为什么初召已经用了 Embedding，还要再加一层 Cross-Encoder Rerank？延迟怎么控？",
        "tags": ["Rerank", "Cross-Encoder", "Bi-Encoder"],
        "diagram": "rag_pipeline",
        "diagram_opts": ["Bi-Encoder 快召回", "Cross-Encoder 精排", "延迟预算裁剪"],
        "nowcoder": "RAG 提点神器高频题",
        "intuition": {
            "headline": "像 HR 招人：先按简历关键词海选 50 人，再请面试官逐个面对面深聊挑 5 人",
            "analogy": "双塔 Embedding（Bi-Encoder）像 HR 把每份简历提前压缩成一张标签卡片，搜的时候快速比对标签，优点是能一秒筛一百万份，缺点是没把具体问题和简历放一起细看。Cross-Encoder 重排就是面试官把问题和候选段落并排摊在桌上，每个字互相做交叉注意力，连“允许”还是“禁止”都能看得一清二楚，就是太慢了，只能给海选后的 30 个人用。",
            "speech": "感性上，召回和重排就是“海选加面试”。双塔向量提前把文档压成独立向量，检索飞快但看不到问题和文档之间的逐词交互，容易把话题相似但答不对的放进来。Cross-Encoder 把问题和段落拼在一起重跑一遍全注意力，判断极准但算力贵，所以只对前三十到五十个候选精排，挑出最稳的前五条。",
        },
        "theory": {
            "headline": "漏斗计算分工：Bi-Encoder O(1) 离线预编码全库 + Cross-Encoder O(K) 在线深交互精排",
            "points": [
                "Bi-Encoder 信息瓶颈：Query 和 Doc 彼此盲编码，压缩为单向量后丢失否定、数量、条件等细粒度交互",
                "Cross-Encoder 优势：将 [CLS] Q [SEP] D [SEP] 送入全层 Self-Attention，直接拟合相关性 logit",
                "延迟预算拆解：输入截断（512 tokens）、候选裁剪（Top 20~50）、批推理/FP16/ONNX、超预算降级跳过",
            ],
            "formula": "T_total = T_recall(5-20ms) + T_rerank(K, batch) + T_llm_ttft",
            "speech": "理性看，精排的收益来自交叉注意力消除“信息压缩瓶颈”。但它必须在线对每对 Query-Doc 实时前向计算，所以候选数 K 和文本长度直接决定延迟。生产上要把控预算：控制 K 在 20 到 50 之间、对送入重排的片段截断到 512 token、走 GPU batch 或量化推理（ONNX/TensorRT），还要设置硬超时和相关性阈值，如果重排超时就无缝退回 RRF 原序。",
        },
        "code_demo": {
            "title": "R10_rerank_budget.py",
            "code": (
                "def estimate_rerank_ms(k, avg_tokens=300, base_ms=15, ms_per_doc_100tok=0.8):\n"
                "    return round(base_ms + k * (avg_tokens / 100) * ms_per_doc_100tok, 1)\n"
                "def select_with_threshold(scored_docs, top_n=3, min_score=0.35):\n"
                "    kept = [d for d in scored_docs if d[1] >= min_score]\n"
                "    return sorted(kept, key=lambda x: -x[1])[:top_n]\n"
                "\n"
                "t_200 = estimate_rerank_ms(200, 400)\n"
                "t_30 = estimate_rerank_ms(30, 300)\n"
                "raw = [('docA', 0.91), ('docB', 0.12), ('docC', 0.78), ('docD', 0.65)]\n"
                "final = select_with_threshold(raw, top_n=3, min_score=0.35)\n"
                "print(t_200, t_30, final)"
            ),
            "steps": [
                (1, 2, "重排耗时估算模型", "estimate_rerank_ms(10, 200)", "延迟随候选数 K 和平均长度近似线性增长，必须卡预算"),
                (3, 5, "阈值加 TopN 过滤", "select_with_threshold([('x', 0.1)], 3, 0.35)", "低于阈值的不相关噪声即使排名前三也不送进 LLM 误导生成"),
                (7, 8, "候选量裁剪提速", "(t_200, t_30)", "把候选从 200 篇收紧到 30 篇，耗时从 655ms 骤降到 87ms"),
                (9, 11, "剔除低分干扰", "final", "0.12 分的无关文档被阈值拦掉，只留下高置信度的三条证据"),
            ],
        },
        "answer": {
            "headline": "双塔信息瓶颈 vs 交叉注意力精排 + 四招控延迟 + 阈值拒答/超额降级",
            "speech": "双塔 Embedding 为了能离线预编码百万文档，牺牲了 Query 和 Doc 之间的词级交叉注意力，所以否定词、数字条件经常判错。Cross-Encoder 重排把两者拼在一起跑全层注意力，精度高得多，通常能让 RAG 最终准确率提 10%~20%。为了守住延迟预算，我做四件事：一是 RRF 后把送排候选卡在 20~50 条；二是文本截断在 512 token 内；三是批量 FP16/量化或独立 Triton/vLLM-Rerank 服务并发；四是设硬超时熔断，一旦超时直接降级回 RRF 顺序并打监控告警。",
            "points": [
                "精准对比：Bi-Encoder（独立编码快召回）vs Cross-Encoder（联合注意力精排）",
                "补充阈值过滤：全低于 min_score 直接触发“知识库暂无答案”拒答",
                "补充 Lost in the Middle 排布：最相关两条放首尾，次相关放中间",
            ],
            "code": (
                "try:\n"
                "    ranked = await asyncio.wait_for(rerank_api(q, cands[:30]), timeout=0.25)\n"
                "except asyncio.TimeoutError:\n"
                "    metrics.inc('rerank_timeout_fallback')\n"
                "    ranked = cands[:5]  # 无缝降级回 RRF 顺序"
            ),
        },
        "follow1": {
            "q": "重排后选出 5 篇文档，按 1-2-3-4-5 放进 Prompt 好，还是有别的摆放技巧？",
            "a": "研究表明大模型对超长上下文的中间位置存在 Lost in the Middle 现象，首尾注意力最强。一个几乎零成本的技巧是“两端高、中间低”重排（1-3-5-4-2），把最相关的第一、第二篇分别放在证据段的最开头和最末尾。",
            "code": (
                "def reorder_lost_in_middle(docs):\n"
                "    left, right = docs[0::2], docs[1::2][::-1]\n"
                "    return left + right  # [0, 2, 4, 3, 1]"
            ),
        },
        "follow2": {
            "q": "ColBERT（Late Interaction）和 Cross-Encoder 有什么区别，适合什么位置？",
            "a": "Cross-Encoder 是全交叉慢而最准；Bi-Encoder 是单向量快而粗糙；ColBERT 介于中间——离线保留每个 token 的向量，在线只做轻量 MaxSim 矩阵求和。适合百毫秒预算内的中精排或替代单向量初召。",
            "code": (
                "# ColBERT MaxSim: 每个 query token 找文档中最像的 token 求和\n"
                "score = sum(max(dot(qt, dt) for dt in d_tokens) for qt in q_tokens)"
            ),
        },
    },
    {
        "id": "R11",
        "title": "Query Rewrite、HyDE 与 Multi-Query",
        "question": "用户提问口语化、有省略指代或太抽象时，怎么在检索前改造 Query？",
        "tags": ["Query Rewrite", "HyDE", "Multi-Query"],
        "diagram": "rag_pipeline",
        "diagram_opts": ["Rewrite 消解指代", "Multi-Query 多视角", "HyDE 假设答案"],
        "nowcoder": "RAG 前处理高频题",
        "intuition": {
            "headline": "像导医台护士：把“这玩意儿咋报啊”翻译成标准科室术语再去挂号",
            "analogy": "用户常问得很随意：“它能报吗？”（缺指代）、“怎么提升转化”（太宽泛）。你直接拿这几个字去查知识库肯定扑空。Rewrite 像护士帮你把“它”补全成“高铁二等座车票”；Multi-Query 是帮你拆成两三个不同问法并发去查；HyDE 更脑洞大开——先让大模型瞎编一段“看起来像标准答案的草稿”，拿草稿去文档库里找长得最像的真原文。",
            "speech": "感性看，用户问法和文档写法天然有鸿沟：用户口语、简短、带指代，文档书面、规范、陈述句。检索前我们可以做三种改造：多轮指代补全叫 Query Rewrite；把抽象问题拆成多角度子问题叫 Multi-Query；先生成一篇假答案再用它去搜真文档，叫 HyDE。",
        },
        "theory": {
            "headline": "缩小 Question-Answer 语义鸿沟：指代消解 + 多路扩展 + 假设文档对齐",
            "points": [
                "Query Rewrite：多轮对话必做！结合历史补全代词与省略条件，输出自包含独立查询",
                "Multi-Query：针对复杂/宽泛问题生成 2~4 个改写或子问题，并行召回后经 RRF 合并去重",
                "HyDE（Hypothetical Document Embeddings）：把 Query→Doc 的非对称检索变成 Doc→Doc 的对称匹配；风险是幻觉可能把检索带偏",
            ],
            "formula": "HyDE:  d_hat = LLM_hyp(q),   vec = Avg(E(d_hat_1),...,E(d_hat_m), E(q))",
            "speech": "理性看，HyDE 的核心洞察是：问题和答案在向量空间天然存在分布差异，而“假设答案”和“真实答案”都是陈述句，风格和用词更靠近。不过 HyDE 有两大工程注意点：多了一次 LLM 生成延迟，以及遇到私有知识时假设答案可能胡编专有名词带偏检索——所以最好把原始 Query 向量也和假设答案一起加权或做并发召回。",
        },
        "code_demo": {
            "title": "R11_query_transform.py",
            "code": (
                "def rewrite(history, q):\n"
                "    if '它' in q and history:\n"
                "        subj = history[-1]\n"
                "        return q.replace('它', subj)\n"
                "    return q\n"
                "def multi_query(q):\n"
                "    return [q, f'{q} 申请条件', f'{q} 常见限制']\n"
                "def hyde_blend(orig_vec, hyp_vec, alpha=0.5):\n"
                "    return [round(alpha*a + (1-alpha)*b, 3) for a, b in zip(orig_vec, hyp_vec)]\n"
                "\n"
                "rq = rewrite(['企业差旅高铁二等座'], '它怎么报销？')\n"
                "mq = multi_query(rq)\n"
                "hv = hyde_blend([0.2, 0.8], [0.6, 0.6], alpha=0.4)\n"
                "print(rq, mq, hv)"
            ),
            "steps": [
                (1, 5, "指代消解改写", "rewrite(['年假'], '它能折现吗')", "多轮对话必须先补全“它”的指代，否则单看后半句根本无法检索"),
                (6, 7, "多视角查询扩展", "multi_query('社保转移')", "把单个宽泛提问拆成原问、条件和限制三个查询并发召回"),
                (8, 9, "HyDE 混合向量", "hyde_blend([1.0, 0.0], [0.0, 1.0], 0.5)", "把原始查询和假设答案按比例混合，防止假设答案幻觉单向带偏"),
                (11, 14, "串联输出验证", "(rq, len(mq), hv)", "得到自包含查询、3 条扩展查询以及稳健融合后的检索向量"),
            ],
        },
        "answer": {
            "headline": "区分必做项（多轮 Rewrite）和按需增强项（Multi-Query/HyDE），兼顾延迟成本",
            "speech": "我把 Query 改造分成“必做”和“按需”两档：多轮对话里指代消解的 Query Rewrite 是必做的，用轻量小模型即可完成，直接决定后续检索能不能听懂人话。而 Multi-Query 和 HyDE 会带来额外调用延迟，我会按需触发：宽泛模糊问题走 Multi-Query 拆 2~3 路并发后 RRF 融合；理论性/概念性问题走 HyDE 把问答匹配转为文档匹配，并且一定会保留原始 Query 一起召回，防止大模型编造私有术语把向量带沟里。",
            "points": [
                "Rewrite 必做且要低延迟（用小模型或规则先判是否需要改写）",
                "Multi-Query/HyDE 并发执行并设置路由门槛，别无脑每题全开",
                "HyDE 避坑：原 Query 永远保留兜底（Concat/RRF 或向量加权）",
            ],
            "code": (
                "# 条件路由：单轮且明确的问题直接跳过 LLM 改写省 300ms\n"
                "def need_rewrite(history, q):\n"
                "    return bool(history) and bool(re.search(r'它|这个|那个|上面|还有|呢$', q))"
            ),
        },
        "follow1": {
            "q": "Step-Back Prompting 和 HyDE 有什么区别？",
            "a": "HyDE 是“往前一步”先编一段具体答案再去搜相似段落；Step-Back 是“退后一步”把太细碎的具体问题抽象成上位原理问题（比如从“为什么我加了某参数还是报错”退一步问“该参数的工作原理和前置条件”），常用于排障和科学推理类知识库。",
            "code": (
                "# Step-Back 示例\n"
                "orig = '2025年入职且Q3休产假，年假剩几天？'\n"
                "step_back = '公司新员工年假折算与产假并行规则'"
            ),
        },
        "follow2": {
            "q": "做 Multi-Query 拆出 4 个子问题后，端到端延迟翻倍了怎么办？",
            "a": "第一，4 条子查询的 Embedding 和向量库检索一定要异步并发发出；第二，合并后用同一批去重候选只做一次 Rerank；第三，只用快速小模型（1B~8B 或轻量 API）做改写生成，把额外耗时压在百毫秒级。",
            "code": (
                "lists = await asyncio.gather(*(hybrid_search(sq, top_k=25) for sq in sub_qs))\n"
                "merged = rrf_fuse(lists, k=60)[:30]\n"
                "final = await rerank(orig_q, merged)  # 注意精排用原始问题！"
            ),
        },
    },
    {
        "id": "R12",
        "title": "GraphRAG 知识图谱检索",
        "question": "普通向量 RAG 解决不了什么问题？GraphRAG 是怎么做的，成本高在哪？",
        "tags": ["GraphRAG", "知识图谱", "多跳推理"],
        "diagram": "graph_rag",
        "diagram_opts": ["实体关系抽取", "社区摘要 Global", "多跳子图 Local"],
        "nowcoder": "RAG 进阶必考大题",
        "intuition": {
            "headline": "像破案关系墙：向量搜单张笔录，图谱顺着红线连起三个人物幕后网",
            "analogy": "你问“这家公司今年最大的三个风险主题是什么？”（全局汇总），或者“A 公司收购的 B 公司的董事长还在哪家公司任职？”（多跳推理）。普通 RAG 只能捞出几张零碎的纸片，根本串不起整张网。GraphRAG 就是提前把所有文档里的人名、公司、关系连成一张关系网，再按圈子划分社区写总结。",
            "speech": "感性上，普通 RAG 像在文档堆里找零散便利贴，擅长答局部事实；但它最怕两类题：一是跨多篇文档串线索的多跳推理，二是“通读全库总结核心主题”的全局汇总。GraphRAG 提前抽实体和关系织成网，再聚类写社区摘要，既能顺着边跳着找，又能俯瞰全局。",
        },
        "theory": {
            "headline": "Local Search（实体锚点+k-hop 子图扩散）与 Global Search（Leiden 社区分层摘要 Map-Reduce）",
            "points": [
                "构建阶段：文档切块 → LLM 抽 (实体, 关系, 描述) 三元组 → 实体合并消歧 → Leiden 算法划分层级社区 → 生成社区报告",
                "Local Search：定位提问中的实体节点，扩散 1~2 跳邻居关系和关联原片段，擅长多跳追问",
                "Global Search：对各层社区摘要做 Map-Reduce 汇总回答“全局有哪些趋势/风险”，成本高但覆盖面远超 Top-K",
            ],
            "formula": "GraphIndex = (V, E) ;   Communities = Leiden(V, E) ;   Local = k_hop(Anchor(q))",
            "speech": "理性看微软 GraphRAG 的双模式设计。构建期用大模型抽实体关系边，再用 Leiden 算法做层级社区发现，提前生成每个社区的高层摘要报告。查询时走两条路：问具体实体和多跳关联走 Local Search，扩展一两跳子图；问全局主题综述走 Global Search，把社区报告并行 Map 提取要点再 Reduce 汇总。最大痛点是建图 Token 消耗极高且增量更新麻烦。",
        },
        "code_demo": {
            "title": "R12_graph_rag_hops.py",
            "code": (
                "from collections import deque\n"
                "graph = {\n"
                "    'A公司': [('收购', 'B公司')], 'B公司': [('董事长', '张三')],\n"
                "    '张三': [('任职', 'C科技'), ('投资', 'D芯片')],\n"
                "    'C科技': [('主营', 'AI推理卡')],\n"
                "}\n"
                "def k_hop_subgraph(start, k=2):\n"
                "    q, seen, edges = deque([(start, 0)]), {start}, []\n"
                "    while q:\n"
                "        u, d = q.popleft()\n"
                "        if d >= k: continue\n"
                "        for rel, v in graph.get(u, []):\n"
                "            edges.append((u, rel, v))\n"
                "            if v not in seen:\n"
                "                seen.add(v); q.append((v, d + 1))\n"
                "    return edges\n"
                "e1, e3 = k_hop_subgraph('A公司', 1), k_hop_subgraph('A公司', 3)\n"
                "print(len(e1), e3)"
            ),
            "steps": [
                (1, 6, "实体关系三元组图", "list(graph.keys())", "文档里的跨段事实被抽成了 (主体, 关系, 客体) 的有向边"),
                (7, 16, "BFS 多跳子图扩散", "k_hop_subgraph('张三', 1)", "从问题锚点实体出发按跳数 k 向外 BFS，天然防环防重"),
                (17, 17, "1跳仅见直接收购", "e1", "普通 1 跳只知道 A 收购了 B，根本答不出幕后关联公司"),
                (17, 18, "3跳贯通完整证据链", "e3", "3 跳顺藤摸瓜挖出张三、C 科技和 D 芯片，把分散多篇的线索串成铁证"),
            ],
        },
        "answer": {
            "headline": "先点明普通 RAG 两大盲区（全局/多跳），讲清 Local+Global 双模式及成本取舍",
            "speech": "普通向量 RAG 的两大盲区是跨文档多跳推理和全局主题汇总。GraphRAG 通过构建期抽取实体关系三元组、用 Leiden 算法划分层级社区并生成社区摘要来补短板：查具体关系链走 Local Search（实体锚定 + 1~2 跳子图扩散），查“整个知识库讲了哪些核心趋势”走 Global Search（对社区报告做 Map-Reduce）。但工程上它建图 Token 费用极高、增量维护复杂、还容易因实体消歧失败产生脏图，所以我不会默认全量上 GraphRAG，而是普通混合 RAG 兜底，只在强关联图谱/情报分析/全局综述场景按需引入或用轻量的 LazyGraphRAG。",
            "points": [
                "两大适用场景：Multi-hop 推理、Global Corpus 汇总",
                "核心组件：三元组抽取 + 实体消歧 + Leiden 社区摘要",
                "清醒指出成本痛点：建图贵、更新难、查询延迟高，慎用重架构",
            ],
            "code": (
                "# 实用折中：普通 RAG 路由 + 图谱辅助（仅复杂关系类提问扩散子图）\n"
                "if query_type == 'multi_hop':\n"
                "    ctx = expand_neo4j_subgraph(extract_entities(q), hops=2)\n"
                "elif query_type == 'global_summary':\n"
                "    ctx = map_reduce_communities(level=1)\n"
                "else:\n"
                "    ctx = hybrid_rag_search(q)"
            ),
        },
        "follow1": {
            "q": "建图时“阿里巴巴”“阿里”“Alibaba Group”被抽成了三个孤立节点怎么办？",
            "a": "这就是图谱最致命的实体消歧（Entity Resolution）问题。工程上做三层合并：字符串归一化+已知别名表；用 Embedding 算候选实体相似度初筛；对高疑似对交给 LLM 结合上下文描述判定是否同一实体再做节点归并。",
            "code": (
                "def should_merge(e1, e2):\n"
                "    if cosine(e1.vec, e2.vec) < 0.85:\n"
                "        return False\n"
                "    return llm_same_entity(e1.name, e1.desc, e2.name, e2.desc)"
            ),
        },
        "follow2": {
            "q": "觉得微软原生 GraphRAG 建图太贵，有什么轻量替代方案？",
            "a": "两条主流省钱路径：一是 LightRAG / HippoRAG，去掉沉重的全量社区报告生成，改用双层关键词索引或 Personalized PageRank（PPR）在图上做轻量多跳扩散；二是 LazyGraphRAG，离线只抽轻量名词共现和低成本图结构，真正等到查询时再局部调 LLM 总结。",
            "code": (
                "# 省钱核心：把“离线全量 LLM 抽图与写报告”改为“轻量索引 + 查询期按需计算”\n"
                "sub_nodes = personalized_pagerank(cooccur_graph, seed_entities, top_k=15)"
            ),
        },
    },
    {
        "id": "R13",
        "title": "MRR、NDCG 与 RAGAS 自动化评测",
        "question": "如何科学定位一个 RAG 问答差，到底是“没召回”还是“模型没答好”？",
        "tags": ["MRR", "NDCG", "RAGAS"],
        "diagram": "metrics",
        "diagram_opts": ["检索层 Recall/MRR", "生成层 Faithfulness", "RAGAS 三角闭环"],
        "nowcoder": "RAG 评测与优化必考",
        "intuition": {
            "headline": "像看诊开药：先查“书找没找对”，再查“照着书有没有抄歪”",
            "analogy": "考生考砸了只有两个原因：要么参考书根本没翻对页码（检索拉胯），要么书明明翻对了但理解力太差抄错了（生成拉胯）。RAG 评测必须拆开看！检索层用 Recall、MRR、NDCG 查“正确答案有没有挤进前排”；生成层用 RAGAS 的忠实度和相关性查“有没有幻觉瞎编、有没有答非所问”。",
            "speech": "感性上，调 RAG 最忌讳胡乱猜。如果连正确答案都没召回来，你换再贵的 GPT 改再好的 Prompt 也是白搭。所以我们一定要把评测劈成两半：前半段考检索，看召回率、MRR 和 NDCG；后半段考生成，用 RAGAS 看回答是不是忠实于上下文、有没有正面回答问题。",
        },
        "theory": {
            "headline": "解耦评估漏斗：IR 指标定位召回瓶颈，RAGAS 四元组定位忠实度与相关性瓶颈",
            "points": [
                "MRR（平均倒数排名）：关注“第一个相关结果排第几”（1/rank），适合单答案 QA 场景",
                "NDCG@K（归一化折损累计增益）：支持多级相关性打分（0/1/2/3）并折损靠后位置，最贴近排序质量",
                "RAGAS 核心四指标：Context Precision/Recall（检索层） + Faithfulness（有无幻觉） + Answer Relevancy（切不切题）",
            ],
            "formula": "MRR = (1/|Q|) Σ 1/rank_i ;   DCG@K = Σ (2^{rel_i} - 1) / log2(i + 1)",
            "speech": "理性记指标公式。检索层有三个标杆：Recall@K 看正确答案在不在前 K；MRR 只盯第一个正确文档的位置，排第一得 1 分，排第二得 0.5；NDCG@K 最严谨，允许给文档打多级相关性分，除以 log2 位置折损后再与理想排序 IDCG 归一化。生成层常用 RAGAS，把回答拆成独立原子陈述，逐条检查能否从召回上下文推导出来，比例就是忠实度 Faithfulness。",
        },
        "code_demo": {
            "title": "R13_ir_metrics.py",
            "code": (
                "from math import log2\n"
                "def mrr(rank_lists):\n"
                "    rr = [1.0 / (r.index(1) + 1) if 1 in r else 0.0 for r in rank_lists]\n"
                "    return round(sum(rr) / len(rr), 3)\n"
                "def dcg(rels):\n"
                "    return sum((2**r - 1) / log2(i + 2) for i, r in enumerate(rels))\n"
                "def ndcg(rels):\n"
                "    ideal = sorted(rels, reverse=True)\n"
                "    return round(dcg(rels) / dcg(ideal), 3) if dcg(ideal) > 0 else 0.0\n"
                "def faithfulness(supported_claims, total_claims):\n"
                "    return round(supported_claims / total_claims, 3)\n"
                "\n"
                "m = mrr([[0, 1, 0], [1, 0, 0], [0, 0, 1]])\n"
                "n_good, n_bad = ndcg([3, 2, 1, 0]), ndcg([0, 1, 2, 3])\n"
                "f = faithfulness(4, 5)\n"
                "print(m, n_good, n_bad, f)"
            ),
            "steps": [
                (1, 4, "MRR 倒数排名", "mrr([[0, 1]])", "正确答案排第 1 得 1.0，排第 2 得 0.5，排第 3 得 0.333"),
                (5, 9, "NDCG 折损增益", "ndcg([3, 0, 0])", "用 2^rel-1 放大高相关权重，再用 log2(pos+1) 惩罚排在后面的结果"),
                (10, 11, "RAGAS 忠实度", "faithfulness(3, 4)", "拆出 4 条原子断言，3 条有上下文支撑则忠实度为 0.75"),
                (12, 15, "诊断输出对比", "(m, n_good, n_bad, f)", "倒序排列的 NDCG 暴跌，直接量化出排序模块（Rerank）的优化空间"),
            ],
        },
        "answer": {
            "headline": "强调“检索与生成解耦定位”，精准报出 Recall/MRR/NDCG 与 RAGAS 四指标",
            "speech": "调 RAG 我第一原则是把检索和生成劈开评：检索层建黄金标注集，看 Recall@K（有没有捞进来）、MRR（首个正解排第几）和 NDCG@K（多级相关性整体排序质量）；生成层用 RAGAS 自动化评测，重点盯 Context Precision/Recall、Faithfulness（将答案拆成原子断言逐条验证是否被上下文支持，查幻觉）和 Answer Relevancy（查答非所问）。如果 Recall 低就治解析/切片/Hybrid；如果 Recall 高但 Faithfulness 低就改 Prompt 约束、模型或上下文摆放。",
            "points": [
                "给出清晰的排障决策树：召回差→改数据/切片/检索；生成差→改 Prompt/模型",
                "区分 MRR（单正解首位置）vs NDCG（多级相关性完整排序）",
                "提醒：RAGAS 依赖 LLM 打分，上线前需抽样 50~100 条与人工对齐校准",
            ],
            "code": (
                "# RAG 故障归因矩阵\n"
                "# ctx_recall 低  -> 优化解析、切片、术语扩展、Hybrid+Rerank\n"
                "# ctx_prec   低  -> 调高 Rerank 阈值、去重消噪、减 Top-K\n"
                "# faithfulness 低 -> 强化引用约束、降低 temperature、换更强模型\n"
                "# relevancy    低 -> 优化指令与多轮 Query Rewrite"
            ),
        },
        "follow1": {
            "q": "上线初期没有人工标注的黄金评测集（Golden Set），怎么快速冷启动？",
            "a": "用“文档反向合成 + 人工抽检”：随机抽取代表性片段让强模型生成单跳、多跳、否定和拒答四类问题并绑定源 chunk_id，再花半天人工剔除太蠢或太明显的题，很快就能凑出 100~200 条高质量起步评测集；上线后持续把踩坑和点赞率低的日志回流进来。",
            "code": (
                "# 务必包含 10%~20% 的“库外无答案”题，用来测系统拒答率防止硬编\n"
                "q_types = ['factoid', 'multi_hop', 'negation_trap', 'unanswerable']"
            ),
        },
        "follow2": {
            "q": "为什么有时 `Answer Correctness` 看着很高，但 `Faithfulness` 很低？",
            "a": "说明大模型是靠自己预训练时的“脑补记忆”蒙对了答案，而不是依据你给的知识库回答。这在企业内部实时政策/合规场景非常危险——今天蒙对了，明天政策改了或者遇到私有数据就会一本正经胡说八道。",
            "code": (
                "# 区分“答对”与“有依据地答对”：企业知识库红线要求 Faithfulness >= 0.95\n"
                "pass_gate = (faithfulness >= 0.95) and (relevancy >= 0.85)"
            ),
        },
    },
    {
        "id": "R14",
        "title": "百万级知识库架构与水平扩容",
        "question": "知识库从 10 万条涨到 1 亿条 Chunk，架构怎么平滑扩容保证高并发低延迟？",
        "tags": ["水平扩容", "分片 Sharding", "冷热分层"],
        "diagram": "sys_arch",
        "diagram_opts": ["读写分离路由", "租户/哈希分片", "量化与冷热分层"],
        "nowcoder": "RAG 系统设计压轴题",
        "intuition": {
            "headline": "像大型物流中心：先按省份分仓，热销品放门口货架，冷门货放高架深处",
            "analogy": "小店一百件货放一个屋子就行；但一亿件货全挤在一个仓库里，叉车进来都转不开身。大厂怎么做？第一，按地区或品类分仓（Sharding 分片，多台机器并行找）；第二，进出货口和看货口分开（读写分离，别让建索引拖慢线上搜索）；第三，常卖的放门口手边（热数据驻内存/量化加速），几年没人看的冷货放深处压缩仓库（SSD/DiskANN）。",
            "speech": "感性上，知识库从小做到大就是物流仓库扩容。十万条单机 Postgres+pgvector 就够了；涨到千万乃至亿级，就得靠四板斧：读写分离保查询抖动小、按租户或哈希分片把单机内存拆散、向量量化加 SSD 降本、再加一层异步摄入流水线和多级缓存扛并发。",
        },
        "theory": {
            "headline": "亿级架构三原则：计算存储/读写解耦 + 分片路由隔离 + 分层量化压成本",
            "points": [
                "演进阶梯：<100 万（Postgres+pgvector） → 100 万~5000 万（Qdrant/Milvus 集群分片+副本） → >5000 万（Shard + PQ/BQ + DiskANN）",
                "Shard 路由策略：大租户独占或按 tenant_id 路由裁剪扫描面（Pruning）；无租户特征按 doc_id 哈希分片 scatter-gather",
                "读写隔离：离线 Ingestion（解析/Embedding/建索引）走 Kafka 异步队列与独立 Worker，严禁阻塞在线 Query 节点",
            ],
            "formula": "QPS_cap ≈ Replicas · QPS_single ;   RAM ≈ N · d · b_quant · (1 + α_graph) / Shards",
            "speech": "理性算一笔容量账：一亿条 1024 维 float32 向量光裸数据就接近 400GB，加图索引超半个 TB。必须按两个维度拆开扩：一是横向 Sharding 分片降单机内存，加只读 Replica 副本提 QPS；二是垂直做量化降成本，比如用 Scalar int8 或 Binary 量化把常驻内存砍掉 4 到 32 倍，再配合磁盘重排保召回。同时读写必须物理分离，写入走队列异步批量刷入。",
        },
        "code_demo": {
            "title": "R14_scale_calculator.py",
            "code": (
                "def est_ram_gb(num_vecs, dim=1024, b_dim=1, overhead=1.35):\n"
                "    return round((num_vecs * dim * b_dim) / (1024 ** 3) * overhead, 1)\n"
                "def estimate_cluster(num_vecs, dim=1024, b_dim=1, shard_gb=32, qps=200, s_qps=80):\n"
                "    total_gb = est_ram_gb(num_vecs, dim, b_dim)\n"
                "    shards = max(1, int((total_gb + shard_gb - 1) // shard_gb))\n"
                "    replicas = max(1, int((qps + s_qps - 1) // s_qps))\n"
                "    return {'ram_gb': total_gb, 'shards': shards, 'replicas': replicas, 'nodes': shards * replicas}\n"
                "\n"
                "fp32 = estimate_cluster(50_000_000, dim=1024, b_dim=4)\n"
                "int8 = estimate_cluster(50_000_000, dim=1024, b_dim=1)\n"
                "print(fp32, int8)"
            ),
            "steps": [
                (1, 2, "内存估算公式", "est_ram_gb(1_000_000, 1024, 4)", "总内存等于裸向量大小乘以图索引开销系数（约 1.35 倍）"),
                (3, 7, "分片与副本计算", "estimate_cluster(10_000_000, 1024, 1, qps=300)['replicas']", "分片解决装得下（内存），副本解决扛得住（QPS 并发）"),
                (9, 9, "5000万全精度账本", "fp32", "不量化光内存就超 250GB，需要大量分片节点烧钱"),
                (10, 11, "int8 量化降本 4 倍", "int8", "切 int8 标量量化后内存骤降到约 64GB，总节点数直接砍掉近七成"),
            ],
        },
        "answer": {
            "headline": "按“容量估算 → 分片与副本职责 → 量化降本 → 读写分离与多级缓存”作答",
            "speech": "我按容量算账出发设计亿级知识库：先算单机装不装得下（5000 万条 1024 维 FP32 加图索引就超 250GB）。扩架构抓四个点：第一，分片解决容量，优先按租户/业务域做 Shard Key 实现查询裁剪，巨型库再做哈希分片 Scatter-Gather；第二，只读副本解决高 QPS 并发；第三，成本靠量化和冷热分层（int8/PQ/BQ + DiskANN 内存放粗索引、SSD 放原文和全精度重排）；第四，读写彻底分离，解析切片和 Embedding 走消息队列异步消费，在线查询加语义/精确结果缓存并配熔断降级。",
            "points": [
                "清晰区分：Shards（拆内存/数据量）vs Replicas（提 QPS/可用性）",
                "给出定量内存估算方法，面试加分极高",
                "点出读写分离、批量异步写入与热点租户隔离（防吵闹邻居）",
            ],
            "code": (
                "# 多级检索缓存 + 租户分片路由\n"
                "shard = shard_router.get(tenant_id)   # 大租户独占，小租户共享池\n"
                "key = f'{tenant_id}:{kb_ver}:{sha256(norm_q)}'\n"
                "if hit := redis.get(key): return hit"
            ),
        },
        "follow1": {
            "q": "某个超大租户突然发起高并发写入，把其他小租户的查询拖慢了（Noisy Neighbor），怎么防？",
            "a": "三招隔离：一是读写分离，在线查询和离线批量索引跑在不同节点池；二是按租户级别分池（VIP/巨型租户独立 Collection 或物理分片，长尾小租户共享池）；三是网关层做按租户令牌桶限流和队列公平调度（DRR/权重队列）。",
            "code": (
                "# 按租户独立限流配额\n"
                "if not rate_limiter.allow(f'ingest:{tenant_id}', tokens=len(chunks)):\n"
                "    return enqueue_delayed_batch(tenant_id, chunks)"
            ),
        },
        "follow2": {
            "q": "跨 16 个分片做 Scatter-Gather 检索，怎么避免一个慢分片把 P99 拖崩？",
            "a": "设定分片级硬超时（如 80ms）并启用对冲请求（Hedged Requests）或部分结果降级：只要超过 15/16 个分片按时返回就先合并重排并打告警标签，同时避免用太高的 per-shard Top-K 增加网络汇聚序列化开销。",
            "code": (
                "done, pending = await asyncio.wait(shard_tasks, timeout=0.08)\n"
                "partial = [r for t in done if not t.exception() for r in t.result()]"
            ),
        },
    },
    {
        "id": "R15",
        "title": "知识库增量更新与缓存一致性",
        "question": "业务文档刚改了退款规则，怎么做到秒级增量更新且不让用户查到旧缓存或“幽灵切片”？",
        "tags": ["增量更新", "缓存一致性", "版本号"],
        "diagram": "cache_layer",
        "diagram_opts": ["内容哈希增量", "软删/双写防幽灵", "版本号键失效"],
        "nowcoder": "RAG 生产运维压轴题",
        "intuition": {
            "headline": "像书店换新版教材：只重印改过的那几页，再把贴着旧版标签的推荐卡全作废",
            "analogy": "一本 500 页的手册只改了第 12 页的退款天数，傻办法是把整本书全部重切重算 Embedding，又慢又贵。聪明办法是每段算个指纹，只更新指纹变了的段落；如果新版本从 50 页缩成了 40 页，还得记得把旧的多出来那 10 页清理掉（不然就会留着“幽灵切片”）；最后把缓存键里带上文档版本号，旧版本一升级所有旧缓存自动失效。",
            "speech": "感性看，知识库更新最怕两件事：全量重算太烧钱，局部更新漏删旧块变幽灵。而且哪怕库更新好了，Redis 里的查询缓存还吐着昨天的旧答案。解决办法非常清爽：Chunk 级指纹比对只算变化块、先写新再按版本号切指针并清旧块、缓存 key 里直接编入 kb_version 实现 O 1 逻辑失效。",
        },
        "theory": {
            "headline": "Content-Hash Diff 增量管线 + 版本号原子切换（蓝绿/逻辑版本） + Versioned Cache Key",
            "points": [
                "幽灵切片（Ghost Chunks）：文档改短或删除后，未同步删除旧 chunk_id 会导致已废弃规则继续被召回",
                "原子更新两步走：先写带新 `doc_ver` 的新切片 → 事务更新主表 `active_ver` → 异步删旧版本向量与倒排条目",
                "缓存失效绝不用 `KEYS *` 扫描删除！把 `kb_version` 编入缓存 Key，版本递增即全量自然失效并平滑预热",
            ],
            "formula": "Diff = (New_hashes \\ Old_hashes) [Upsert]  ∪  (Old_hashes \\ New_hashes) [Delete]",
            "speech": "理性设计需要解决三个一致性问题。第一是算力节约，通过对比新旧 chunk 的内容哈希只重算新增和变更块。第二是防幽灵切片和防读到半成品，采取先写入带新 doc_ver 的切片、等全部就绪后在 Postgres 事务里切换 active_ver、最后异步清理旧版本垃圾。第三是缓存一致性，千万别用 Redis 模糊删 Key，把知识库版本号放进 cache key，版本号加一瞬间失效。",
        },
        "code_demo": {
            "title": "R15_incremental_sync.py",
            "code": (
                "old_doc = {'c1': 'h_aaa', 'c2': 'h_bbb', 'c3': 'h_ccc'}\n"
                "new_doc = {'c1': 'h_aaa', 'c2': 'h_NEW', 'c4': 'h_ddd'}\n"
                "def plan_diff(old_map, new_map):\n"
                "    old_vals, new_vals = set(old_map.values()), set(new_map.values())\n"
                "    to_embed = [k for k, h in new_map.items() if h not in old_vals]\n"
                "    to_delete = [k for k, h in old_map.items() if h not in new_vals]\n"
                "    return to_embed, to_delete\n"
                "def make_cache_key(tenant, kb_ver, q_hash):\n"
                "    return f'rag:{tenant}:v{kb_ver}:{q_hash}'\n"
                "embed_ids, del_ids = plan_diff(old_doc, new_doc)\n"
                "k_before = make_cache_key('t1', 12, 'q9f')\n"
                "k_after  = make_cache_key('t1', 13, 'q9f')\n"
                "print(embed_ids, del_ids, k_before, k_after)"
            ),
            "steps": [
                (1, 2, "新旧版本指纹映射", "old_doc", "文档修改后 c1 未变，c2 变更，c3 被删除，c4 是新增段落"),
                (3, 7, "差集计算增量计划", "plan_diff({'a': '1'}, {'b': '1'})", "内容哈希没变就零重算复用旧向量，精准算出新增/改写和待删集合"),
                (8, 9, "版本化缓存键", "make_cache_key('t1', 1, 'abc')", "把 kb_ver 直接编进 Redis key，避免高危 O(N) 扫描删缓存"),
                (10, 13, "产出同步与失效动作", "(embed_ids, del_ids, k_after)", "只重算 c2/c4、清理幽灵 c3，且版本升到 v13 后旧缓存立刻逻辑作废"),
            ],
        },
        "answer": {
            "headline": "讲清“哈希差集增量 + 版本切换防半成品/幽灵 + 版本号 Cache Key 秒级失效”",
            "speech": "知识库增量更新要同时解决算力浪费、幽灵切片和缓存脏读三个问题。我的方案是：入库时给每个 Chunk 算内容哈希，改文档时做新旧集合差集，未变化的块直接复用原向量省掉 Embedding 成本；新增变更块先写入带新 `doc_ver` 的索引记录，全部完成后再原子切换元数据库里的 `active_ver` 指针（查询强带 `active_ver` 过滤），最后异步清理旧版本垃圾彻底杜绝幽灵切片和更新中途的半成品读。缓存层则把 `kb_version` 编进 Redis Key，版本加一瞬间完成 O(1) 逻辑失效。",
            "points": [
                "内容哈希 Diff 节省 80%+ 重复 Embedding 费用",
                "先写新版本 → 原子切指针 → 异步删旧块，杜绝脏读与幽灵切片",
                "多存储（DB + 向量库 + ES）一致性靠 Transactional Outbox + 幂等消费",
            ],
            "code": (
                "# Transactional Outbox 保证 DB 与向量库最终一致\n"
                "with db.transaction():\n"
                "    db.update_doc_version(doc_id, new_ver)\n"
                "    db.insert_outbox('kb.sync', {'doc_id': doc_id, 'ver': new_ver})\n"
                "# Worker 幂等消费 Outbox -> 更新 Qdrant & ES -> 递增 kb_version"
            ),
        },
        "follow1": {
            "q": "如果文档刚更新完，刚好同时进来了语义缓存（Semantic Cache）里的老问答，版本号方案还能管用吗？",
            "a": "能，而且必须管！语义缓存除了存提问向量，还要额外挂上 `doc_ids` 引用集合或 `kb_version`。最简单的全局级方案是把语义缓存按 `tenant_id + kb_version` 逻辑分区；更精细的做法是在文档变更时，仅精准失效引用了该 `doc_id` 的那几条缓存条目，保留其他无关问题的缓存命中率。",
            "code": (
                "# 精确依赖失效：维护 doc_id -> set(cache_keys) 反向索引\n"
                "def invalidate_by_doc(doc_id):\n"
                "    keys = redis.smembers(f'doc2cache:{doc_id}')\n"
                "    if keys: redis.delete(*keys)\n"
                "    redis.delete(f'doc2cache:{doc_id}')"
            ),
        },
        "follow2": {
            "q": "Postgres 写入成功了，但随后同步 ES 和 Qdrant 时网络闪断了，怎么保证不长期不一致？",
            "a": "千万不要在业务代码里写“先改 DB 再同步调两次 HTTP”，那样必定出现双写不一致。必须使用 Transactional Outbox（本地事务消息表）或 CDC（Debezium）把变更事件可靠投递到消息队列，Consumer 幂等消费分别写入 ES 和向量库，并配每天一次的对账任务自动补齐漏删或漏写的差异。",
            "code": (
                "# 每日离线对账：比对主库 active_chunk_ids 与向量库集合\n"
                "stale_ids = vector_ids - db_active_ids\n"
                "missing_ids = db_active_ids - vector_ids"
            ),
        },
    },
]
