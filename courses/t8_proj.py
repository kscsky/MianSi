# -*- coding: utf-8 -*-
"""专题 8：简历项目专项追问（13 章：P01–P13）
说明：所有项目事实严格对齐项目简历（电商 ERP 平台 AI 开发工程师 2025.07-2026.11 企微群咨询助手 / ERP 问答 Agent，以及个人项目 Hot Potato）。
文中代码与数值演示均为【教学示例】，面试时请以个人真实线上统计为准并说清口径。
"""

CHAPTERS = [
    {
        "id": "P01",
        "title": "【ERP 问答】为什么企微群咨询助手用 LangGraph 而不是普通函数？",
        "question": "你做的企微群咨询助手，为什么选择 LangGraph 编排，直接写几个 Python 函数 if/else 不行吗？",
        "tags": ["LangGraph", "状态机", "ERP 项目", "Checkpoint"],
        "diagram": "state_machine",
        "diagram_opts": ["普通函数局限", "LangGraph 状态图", "断点与分支收口"],
        "nowcoder": "简历深挖必考第一问",
        "intuition": {
            "headline": "普通函数是一条直路，群咨询是随时要绕路、回头、存档的立交桥",
            "analogy": "如果是“问一句 → 查一次库 → 回一句”的直线流程，普通函数确实最清爽。但在企微群排查 ERP 问题时，常见操作可以直接回，疑似故障要去查日志和检索代码，查一轮信息不够还要再查一轮（有循环），置信度低于 0.8 要挂起转人工，中途模型还可能超时重试。普通函数靠嵌套 while/if/try 很快变成意大利面，LangGraph 把节点、条件边、状态和 Checkpoint 显式画出来。",
            "speech": "先感性说选型原因：简单直路我绝对用普通函数，不为了用框架而用框架。但这个企微群咨询助手不是单跳问答——常见操作直接回复，疑似故障要调 MCP 查日志和代码并允许受控多轮排查，置信度低于 0.8 还要转人工，同时群里有多轮追问需要按会话持久化状态。用 LangGraph 的核心收益是显式状态图、条件分支、节点级重试和 Checkpoint 存档，排查和演进都比大段嵌套 if/else 清晰得多。",
        },
        "theory": {
            "headline": "有环状态图 + 共享 Typed State + Checkpoint + 节点级 RetryPolicy",
            "points": [
                "流程含循环与分支：意图识别后分流“常见操作直回 / 疑似故障 MCP 排查 / 低置信度转人工”，排查节点支持受控回边",
                "状态显式持久化：LangGraph Checkpoint 配合 FastAPI 按商户/群/会话 ID 隔离，支持多轮追问续接",
                "故障域细粒度隔离：可对模型节点单独挂 RetryPolicy 做指数退避，而群发消息节点保持分离防重发",
                "可观测与可测性：每个节点边界天然对应 Langfuse Trace span，便于定位是意图、检索还是工具节点慢",
            ],
            "formula": "Graph = (Nodes, ConditionalEdges, StateSchema, Checkpointer, RetryPolicy)",
            "speech": "理性看，普通函数也能实现循环和状态保存，但等于你要自己手写一套简易状态机引擎。LangGraph 刚好把四件我们必须做的工程原语原生提供了：第一是带条件回边的图结构，第二是强类型共享状态，第三是按 thread_id 隔离的 Checkpointer，第四是节点级 RetryPolicy。这样我们能精准控制只重试模型节点、不重发企微群消息，并且节点天然对齐 Langfuse 观测。",
        },
        "code_demo": {
            "title": "P01_langgraph_routing.py",
            "code": (
                "# 教学示例：模拟企微群助手的 LangGraph 条件路由\n"
                "def route_after_intent(state):\n"
                "    if state['intent'] == 'common_op' and state['conf'] >= 0.8:\n"
                "        return 'direct_reply'\n"
                "    if state['intent'] == 'suspected_bug' and state['steps'] < 3:\n"
                "        return 'mcp_investigate'\n"
                "    if state['conf'] < 0.8:\n"
                "        return 'handoff_human'\n"
                "    return 'direct_reply'\n"
                "s1 = {'intent': 'common_op', 'conf': 0.91, 'steps': 0}\n"
                "s2 = {'intent': 'suspected_bug', 'conf': 0.85, 'steps': 1}\n"
                "s3 = {'intent': 'suspected_bug', 'conf': 0.62, 'steps': 3}\n"
                "out = [route_after_intent(s) for s in (s1, s2, s3)]\n"
                "print(out)"
            ),
            "steps": [
                (1, 9, "条件边路由函数", "callable(route_after_intent)", "把常见操作直回、疑似故障 MCP 排查、低置信转人工写成显式条件边"),
                (10, 10, "常见操作样本", "route_after_intent(s1)", "意图为常见操作且置信度 0.91，直接走知识直回分支"),
                (11, 11, "疑似故障样本", "route_after_intent(s2)", "疑似故障且步数未超限，进入 MCP 查日志与检索代码分支"),
                (12, 14, "低置信兜底输出", "out", "步数到顶且置信度低于 0.8，条件边自动收口到人工接管节点"),
            ],
        },
        "answer": {
            "headline": "先承认简单流程用函数，再点出“分支+循环+Checkpoint+节点重试”四个刚需",
            "speech": "我先说结论：如果是单次检索直回的简单链路，普通函数更轻。但这个企微群咨询助手有四个刚需让我选了 LangGraph：第一，流程不是直线，意图识别后要分流常见操作直回、疑似故障走 MCP 查日志检索代码、置信度低于 0.8 转人工；第二，故障排查需要受控循环，不能无限调工具；第三，群里多人多轮追问需要 Checkpoint 按商户/群/会话隔离持久化；第四，模型超时限流需要只重试模型节点的 RetryPolicy，和发群消息节点解耦防重发。这四点用图结构表达更清晰、更好观测。",
            "points": [
                "明确边界：简单无环用函数，有环+状态+人机中断用 LangGraph",
                "对应真实业务分支：常见操作直回 / MCP 查日志查代码 / <0.8 转人工",
                "强调节点级 RetryPolicy 与 Checkpoint 隔离两个工程收益",
            ],
            "code": (
                "g = StateGraph(GroupState)\n"
                "g.add_node('intent', intent_node, retry=RetryPolicy(max_attempts=3))\n"
                "g.add_node('mcp_probe', mcp_probe_node)\n"
                "g.add_node('handoff', handoff_human_node)\n"
                "g.add_conditional_edges('intent', route_after_intent)\n"
                "app = g.compile(checkpointer=pg_checkpointer)"
            ),
        },
        "follow1": {
            "q": "LangGraph 有没有踩过什么坑，或者觉得它哪里重？",
            "a": "确实有代价：调试心智模型比纯函数复杂，图版本变更后旧 Checkpoint 状态字段可能不兼容，所以我们尽量让 State 保持扁平小 JSON，大日志只存引用或摘要；而且发送企微消息这种有副作用的动作一定要放在独立节点或图外回调里，避免节点重放重复发群消息。",
            "code": (
                "# State 只存轻量字段与引用，避免 Checkpoint 膨胀\n"
                "class GroupState(TypedDict):\n"
                "    tenant_id: str; chat_id: str; session_id: str\n"
                "    conf: float; steps: int; log_summary: str"
            ),
        },
        "follow2": {
            "q": "如果以后把这套流程迁到不依赖 LangGraph 的纯 Python 或 Go，好迁吗？",
            "a": "只要节点逻辑本身和框架解耦（输入输出是纯 dataclass/dict，提示词和工具校验独立成服务），迁移成本很低——就像我的个人项目 Hot Potato 就是直接用 Go 状态机写的。核心资产是状态流转规则、权限校验和评测集，而不是某个框架 API。",
            "code": (
                "# 核心业务逻辑与编排壳解耦\n"
                "def classify_intent(query, history) -> IntentResult: ..."
            ),
        },
    },
    {
        "id": "P02",
        "title": "【ERP 问答】群排查 ReAct 循环怎么设计、怎么停下来？",
        "question": "在做疑似故障排查时，ReAct 循环怎么设计？怎么防止它一直查日志停不下来？",
        "tags": ["ReAct", "停止条件", "Function Calling", "ERP 项目"],
        "diagram": "loop",
        "diagram_opts": ["思考→调工具→观察", "参数与权限校验", "多重停止条件"],
        "nowcoder": "Agent 落地必追问",
        "intuition": {
            "headline": "像老运维带新手查故障：一次只查一个线索，查三次没进展就喊主管",
            "analogy": "排查 ERP 故障时，不能让 Agent 盲目把日志接口调二十遍。设计上就是标准的 ReAct 循环：看报错先想下一步查什么（Thought），通过 Function Calling 调 MCP 查日志或检索代码（Action），看完结果再判断是不是拿到根因（Observation）。但必须立四条铁规矩：最多查几步、超时到点就停、同样的参数别查第二遍、证据不足或置信度低于 0.8 立刻打包转人工。",
            "speech": "感性上就是给排查过程定边界。ReAct 循环负责让模型根据上一步查到的日志或代码动态决定下一步查什么，这是纯写死规则做不到的。但线上最怕循环失控，所以我们设了四道刹车：第一限制最大步数，第二限制单步和总超时，第三做工具调用参数去重防原地打转，第四一旦信息不够或置信度低于 0.8 就带已收集的证据转人工，绝不硬编根因。",
        },
        "theory": {
            "headline": "有界 ReAct + 参数/权限校验 + 重复调用检测 + 证据充分度收口",
            "points": [
                "技术栈：ReAct + LangChain + Function Calling，工具执行前强校验参数格式与商户权限",
                "四重停止条件：① 模型明确给出最终结论且证据充分；② 达到 max_steps；③ 超过总超时预算；④ 命中重复调用/连续失败",
                "结果压缩：日志和代码片段先裁剪去噪再回填 Observation，避免上下文滚雪球导致后续推理退化",
                "兜底输出：未收敛时返回“已查线索 + 未确认点 + 置信度”并触发转人工流程",
            ],
            "formula": "Stop = Resolved ∨ (step ≥ S_max) ∨ (elapsed ≥ T_max) ∨ RepeatedCall ∨ (conf < 0.8)",
            "speech": "理性看，我们把 ReAct 设计成一个受控循环：每一次 Action 都先过 Function Calling 参数 Schema 校验和商户权限校验，通过后才去调 MCP 查日志或搜代码。停止条件不依赖模型“自觉”，而是由代码硬控：达到最大步数、总耗时超预算、同一工具同样参数重复调用、或者工具连续报错，都会强制退出循环；最终置信度不足 0.8 则连同已查到的线索一起转人工。",
        },
        "code_demo": {
            "title": "P02_bounded_react.py",
            "code": (
                "# 教学示例：带最大步数与重复检测的有界 ReAct 循环\n"
                "actions = [('log', 'E502'), ('code', 'pay.py'), ('log', 'E502')]\n"
                "def run_react(plan, max_steps=4):\n"
                "    seen, trace = set(), []\n"
                "    for step, act in enumerate(plan, 1):\n"
                "        if step > max_steps:\n"
                "            return {'stop': 'MAX_STEPS', 'trace': trace}\n"
                "        if act in seen:\n"
                "            return {'stop': 'REPEAT_CALL', 'trace': trace}\n"
                "        seen.add(act)\n"
                "        trace.append(act)\n"
                "    return {'stop': 'RESOLVED', 'trace': trace}\n"
                "res = run_react(actions)\n"
                "print(res)"
            ),
            "steps": [
                (1, 2, "模拟排查动作序列", "actions", "教学示例：查日志 E502 → 检索 pay.py → 又重复查日志 E502"),
                (3, 12, "有界循环控制器", "callable(run_react)", "代码层硬控 max_steps 和 seen 集合，不靠提示词赌模型停下来"),
                (13, 13, "命中重复检测", "res['stop']", "第 3 步参数完全重复，立即触发 REPEAT_CALL 提前刹车"),
                (14, 14, "保留有效线索", "res['trace']", "只执行了前 2 步并保留线索列表，方便随后直接带给人工继续查"),
            ],
        },
        "answer": {
            "headline": "讲清 ReAct 排查流、参数权限校验，重点突出“硬刹车+保留线索转人工”",
            "speech": "在企微群排查场景里，疑似故障会进入基于 ReAct + LangChain + Function Calling 的受控循环：先根据用户描述和错误码决定调 MCP 查日志还是检索代码，每次调用前都做参数校验和商户权限校验，拿到结果裁剪后继续推理。为了保证一定能停下来，我在代码里做了多重硬刹车：最大步数上限、总超时预算、相同工具同参数去重、连续工具失败熔断。只要触发任一刹车或最终置信度低于 0.8，就把已经收集到的日志摘要和线索打包转人工，既避免空转烧 Token，又不让人工从零开始。",
            "points": [
                "Action 执行前必做参数格式与商户权限校验",
                "四重代码级停止条件：max_steps / 超时 / 去重 / 连续失败",
                "未收敛时输出结构化排查线索并转人工，拒绝硬编根因",
            ],
            "code": (
                "for step in range(MAX_STEPS):\n"
                "    call = llm_decide_next(obs_history)\n"
                "    if call.is_final: return finalize_or_handoff(call, conf_threshold=0.8)\n"
                "    if (call.name, call.sig) in seen: return handoff(obs_history, 'repeat')\n"
                "    validate_args_and_merchant(call, ctx.merchant_id)\n"
                "    obs_history.append(clip(mcp_exec(call))); seen.add((call.name, call.sig))"
            ),
        },
        "follow1": {
            "q": "如果模型查出来一大段几千行的 ERP 日志，怎么塞回下一步而不撑爆上下文？",
            "a": "在工具返回层先做裁剪和聚焦：按 trace_id、订单号、错误码和时间窗过滤，只提取命中行前后少量上下文并折叠重复堆栈，再截断到固定字符预算；如果确实太长，就只把关键摘要放进 Observation。",
            "code": (
                "def clip_log(lines, err_code, ctx=3, limit=2000):\n"
                "    hits = [i for i, l in enumerate(lines) if err_code in l]\n"
                "    picked = [lines[j] for i in hits[:3] for j in range(max(0,i-ctx), min(len(lines),i+ctx+1))]\n"
                "    return '\\n'.join(picked)[:limit]"
            ),
        },
        "follow2": {
            "q": "Function Calling 生成了不存在的字段或非法枚举值怎么处理？",
            "a": "用 Pydantic/JSON Schema 在执行前拦截，把简洁明确的校验错误（如缺哪个字段、合法枚举有哪些）作为工具报错回填给模型允许修正一次；如果连续校验失败则直接退出排查转人工。",
            "code": (
                "try:\n"
                "    args = LogQueryArgs.model_validate(call.args)\n"
                "except ValidationError as e:\n"
                "    return f'PARAM_ERROR: {e.errors()[0][\"msg\"]}'"
            ),
        },
    },
    {
        "id": "P03",
        "title": "【ERP 问答】为什么口语+错误码必须做混合检索？",
        "question": "ERP 咨询里，用户经常既说大白话又贴错误码，为什么单用向量检索不行，必须做混合检索？",
        "tags": ["混合检索", "错误码", "BM25", "RRF"],
        "diagram": "rag_pipeline",
        "diagram_opts": ["纯向量盲区", "双路并行召回", "RRF 融合排序"],
        "nowcoder": "RAG 简历项目高频必考",
        "intuition": {
            "headline": "找人办事：外号靠语义猜，工号和错误码必须一字不差对上",
            "analogy": "群里同事问的问题有两种极端：一种是大白话“点结算半天没反应卡死了”，靠语义向量最容易找到“收银超时排查”；另一种直接甩一个 `ERR_INV_2041`，纯向量模型眼里 `ERR_INV_2041` 和 `ERR_INV_2042` 长得几乎一模一样，很容易召回串码！混合检索就是把擅长字面精确匹配的 BM25 和擅长口语语义的向量检索绑在一起，各补对方短板。",
            "speech": "感性上看，群里咨询天然是“口语加代码”的混合体。大白话比如“提交单据一直转圈”，必须靠向量检索理解语义；但遇到 ERP 错误码、接口名、单据编号，比如 `E_PAY_1004` 和 `E_PAY_1005`，向量空间里它们几乎粘在一起，极易张冠李戴。所以必须保留错误码做关键词/BM25 精确匹配，再和向量召回做融合，才能两条腿走路。",
        },
        "theory": {
            "headline": "Sparse 精确词法匹配 + Dense 语义召回，用 RRF 消除分数尺度差异",
            "points": [
                "纯向量短板：OOV 稀有错误码、型号、接口路径易语义坍缩，相邻编码相似度区分度低",
                "纯 BM25 短板：口语化表达与文档书面术语词汇不重合时（如“卡死”vs“锁等待”）漏召回",
                "预处理保真：清洗文本和分词时显式正则保护错误码、字段名、单据前缀，避免被分词器切碎",
                "融合策略：优先用 RRF（倒数排名融合）避免 BM25 无界分和余弦相似度无法直接相加的问题",
            ],
            "formula": "RRF(d) = Σ_{r ∈ {bm25, vec}} 1 / (k + rank_r(d)),   常取 k = 60",
            "speech": "理性原因在于两种检索的归纳偏置完全互补：Embedding 把未登录或相似形态的错误码压到相近位置，召回区分度低；BM25 对口语同义词毫无办法。所以在这个项目里，我们入库和查询都刻意保留错误码不被切碎，同时走词法/BM25 和 pgvector 向量两路召回，最后用 RRF 按名次融合，不需要反复调两种分数的归一化权重就能稳稳拿到互补结果。",
        },
        "code_demo": {
            "title": "P03_hybrid_rrf.py",
            "code": (
                "# 教学示例：错误码查询下 RRF 融合补救纯向量错配\n"
                "vec_rank = ['ERR_2042', 'ERR_2043', 'ERR_2041']\n"
                "bm25_rank = ['ERR_2041', 'ERR_9900']\n"
                "def rrf(rankings, k=60):\n"
                "    scores = {}\n"
                "    for r in rankings:\n"
                "        for idx, doc_id in enumerate(r, 1):\n"
                "            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + idx)\n"
                "    return sorted(scores.items(), key=lambda x: x[1], reverse=True)\n"
                "merged = rrf([vec_rank, bm25_rank])\n"
                "top1 = merged[0][0]\n"
                "print(top1, [(d, round(s, 5)) for d, s in merged])"
            ),
            "steps": [
                (1, 3, "两路各自排名", "(vec_rank[0], bm25_rank[0])", "纯向量把相近的 ERR_2042 排第一，真目标 ERR_2041 落到第三；BM25 精准命中第一"),
                (4, 9, "RRF 融合函数", "callable(rrf)", "按 1/(k+rank) 累加两路贡献，完全不依赖各自原始分数量纲"),
                (10, 11, "融合结果第一名", "top1", "双路融合后，正确的 ERR_2041 被拉回到第一位"),
                (12, 12, "完整得分排序", "len(merged)", "全部 4 个候选都有稳定可解释的 RRF 排名分"),
            ],
        },
        "answer": {
            "headline": "举“口语+相邻错误码”例子，讲清分词保真与 RRF 融合",
            "speech": "在 ERP 群咨询里，用户提问既有大白话也有精确错误码。纯向量检索对口语很强，但对 `ERR_2041` 和 `ERR_2042` 这种长得几乎一样的错误码缺乏区分度，很容易召回串码；纯关键词匹配反过来，用户说“提交一直转圈”就匹配不上文档里的“锁等待超时”。所以我做了保留错误码的混合检索：入库和检索时保护错误码、字段名不被分词切碎，一路跑关键词精确匹配，一路跑 PostgreSQL 里的 Embedding 向量检索，最后用 RRF 按名次融合，再送给 Rerank 精排。",
            "points": [
                "用“口语 vs 相邻错误码”一针见血说明单路盲区",
                "强调分词/预处理阶段显式保留错误码完整性",
                "用 RRF 解决 BM25 与余弦相似度量纲不一致问题",
            ],
            "code": (
                "codes = extract_error_codes(query)          # 正则保留原始错误码\n"
                "kw_hits = bm25_search(query, boost_terms=codes, top_k=20)\n"
                "vec_hits = pgvector_search(embed(query), top_k=20)\n"
                "fused = rrf_merge(kw_hits, vec_hits, k=60)[:20]"
            ),
        },
        "follow1": {
            "q": "RRF 里 k=60 是魔法数吗？错误码场景想更偏向精确命中怎么调？",
            "a": "k 控制排名靠后文档的衰减平缓度，k=60 是经典经验默认值，但对强精确标识场景，可以在融合时给词法路乘一个大于 1 的权重（如加权 RRF），或者只要 Query 命中明确错误码正则就直接做元数据过滤加权。",
            "code": (
                "# 加权 RRF：检测到明确错误码时提高词法路权重\n"
                "w_bm25 = 1.5 if has_error_code(q) else 1.0\n"
                "score = w_bm25 / (k + r_bm25) + 1.0 / (k + r_vec)"
            ),
        },
        "follow2": {
            "q": "中文里“ERR_INV_2041”被通用分词器拆成了 `err / inv / 2041` 怎么办？",
            "a": "在建倒排索引前用自定义正则提取器把错误码、接口名、版本号作为整词 Token 单独保留（或同时保留整词+拆词），配合自定义词典避免常见 ERP 业务专有名词被切散。",
            "code": (
                "CODES = re.compile(r'\\b[A-Z]{2,}_[A-Z0-9_]+\\b|\\bE\\d{3,}\\b')\n"
                "tokens = base_tokenize(q) + [m.lower() for m in CODES.findall(q)]"
            ),
        },
    },
    {
        "id": "P04",
        "title": "【ERP 问答】召回 20 条后再 Rerank 3 条，收益与延迟怎么权衡？",
        "question": "混合检索已经拿到了结果，为什么还要先召回 20 条再 Rerank 成 3 条？这个 20→3 的数字怎么权衡？",
        "tags": ["Rerank", "延迟权衡", "Lost in the Middle", "ERP 项目"],
        "diagram": "rag_pipeline",
        "diagram_opts": ["双塔召回局限", "Cross-Encoder 精排", "20→3 甜点权衡"],
        "nowcoder": "RAG 进阶必问数字权衡",
        "intuition": {
            "headline": "像海选和终面：初筛快但粗略，终面细看但一次不能面太多",
            "analogy": "混合检索（双塔向量+BM25）像简历海选，速度飞快但没把问题和文档放在一起逐字比对，所以不敢直接只要前 3 条，容易把正确答案漏在第 12 名。Rerank（Cross-Encoder）像面试官把问题和候选文档并排摊开逐词细读，打分准得多，但算得慢。所以先用快的捞 20 条保证不漏，再用准的挑前 3 条送给大模型——既不拖慢延迟，又省了上下文 Token 减少干扰。",
            "speech": "感性上就是海选加终面的两阶段漏斗。第一阶段双塔向量加 BM25 跑得快，但问题和文档没有做深度交叉注意力，所以正确答案经常排在第八到十五名。如果全塞给大模型，既贵又容易触发长上下文走神。所以先捞 20 条保召回，再用 Cross-Encoder 把这 20 条精排到前 3 条，用可控的一点额外延迟，换来更高的命中准确率和更干净的生成上下文。",
        },
        "theory": {
            "headline": "Bi-Encoder（高吞吐保召回）→ Cross-Encoder（深交互保精确）的帕累托权衡",
            "points": [
                "收益来源：① 跨句逐词注意力显著提升 Top-3 排序准确率；② 过滤噪声切片降低 Prompt Token 与幻觉风险",
                "延迟成本：Rerank 耗时近似随候选数 N 和平均切片长度线性增长，不能无上限调大（如 100 条会明显拉高 P95）",
                "为什么选 20→3（教学权衡思路）：看评测集 Recall@K 拐点定粗排 K（常见 15–30），看回答充分度与 Token 预算定精排 M（常见 3–5）",
                "工程护栏：Rerank 超时或异常时优雅降级回退到 RRF 前 3 条，确保主链路不断",
            ],
            "formula": "Latency_rerank ≈ c0 + c1 · N_cand · AvgLen ;  目标: max Hit@3  s.t.  P95_rerank ≤ B_ms",
            "speech": "理性看，这两个数不是拍脑袋定的。粗排 K 看离线评测的 Recall@K 曲线，当 Recall@20 已经覆盖绝大多数正确答案而继续扩到 50 收益很薄、延迟却翻倍时，20 就是甜点。精排 M 看生成质量与干扰平衡，常见 ERP 单问题靠 3 条高相关切片就够支撑回答，再多不仅增加 Prefill 耗时和 Token，还会稀释注意力。同时线上会给 Rerank 设超时兜底，失败直接回退 RRF 序。",
        },
        "code_demo": {
            "title": "P04_rerank_tradeoff.py",
            "code": (
                "# 教学示例：不同粗排候选数 N 的 Recall、延迟与收益权衡\n"
                "curve = [\n"
                "    (5,  0.68, 25),\n"
                "    (10, 0.80, 48),\n"
                "    (20, 0.90, 92),\n"
                "    (50, 0.92, 230),\n"
                "]\n"
                "budget_ms = 120\n"
                "feasible = [row for row in curve if row[2] <= budget_ms]\n"
                "best = max(feasible, key=lambda x: x[1])\n"
                "gain_20_to_50 = round(curve[3][1] - curve[2][1], 2)\n"
                "cost_20_to_50 = curve[3][2] - curve[2][2]\n"
                "print(best, gain_20_to_50, cost_20_to_50)"
            ),
            "steps": [
                (1, 7, "候选数权衡曲线", "curve", "教学示例：从 5 扩到 20 Recall 涨 0.22，从 20 扩到 50 只涨 0.02"),
                (8, 10, "延迟预算筛选", "best", "在 120ms 精排预算内，N=20 是最高召回率的帕累托甜点"),
                (11, 12, "边际收益递减", "(gain_20_to_50, cost_20_to_50)", "再扩到 50 仅换来 0.02 召回，延迟却暴增 138ms，性价比极低"),
                (13, 13, "最终输出总结", "(best[0], best[1])", "因此典型做法是召回 20 条再精排到前 3 条喂给模型"),
            ],
        },
        "answer": {
            "headline": "双阶段分工（快召回+准精排）+ 拐点定 20、充分度定 3 + 超时回退",
            "speech": "我按收益和延迟两笔账回答。第一，混合检索是双塔向量加词法，快但没有让问题和文档逐词交叉注意力，所以正确答案常排在中段；Rerank 用 Cross-Encoder 精排能明显把正确答案顶到前 3，还能帮大模型少吃垃圾切片、省 Token 并减少幻觉。第二，选 20 和 3 是权衡结果：离线看 Recall@K 曲线找边际收益拐点决定粗排数，线上看单步延迟预算和回答需要几条证据决定精排数。第三，生产里会给 Rerank 配超时降级，万一抖动直接回退 RRF 前 3 条。",
            "points": [
                "解释为什么粗排不能直接取 Top-3（缺少深交叉交互）",
                "说明“Recall@K 拐点 + P95 延迟预算”的量化选参方法",
                "补充 Rerank 超时降级回退 RRF 的工程兜底",
            ],
            "code": (
                "cands = rrf_merge(kw_hits, vec_hits)[:20]\n"
                "try:\n"
                "    top3 = rerank(q, cands, timeout_ms=150)[:3]\n"
                "except TimeoutError:\n"
                "    top3 = cands[:3]  # 降级不阻塞主链路"
            ),
        },
        "follow1": {
            "q": "如果一个跨多条规则的复杂问题，3 条切片不够怎么办？",
            "a": "不要死卡固定条数，可以做动态阈值截断：比如至少取 Top-3，最高不超过 Top-6；当第 4、5 条精排分数依然贴近第 3 条且高于阈值时动态带入，或者用父子索引把命中小块扩回完整小节上下文。",
            "code": (
                "picked = top[:3]\n"
                "for d in top[3:6]:\n"
                "    if d.score >= 0.72 and top[2].score - d.score < 0.08:\n"
                "        picked.append(d)"
            ),
        },
        "follow2": {
            "q": "怎么判断是应该把 20 调大到 40，还是应该换更好的 Rerank 模型？",
            "a": "看评测集两个数：如果正确答案压根不在粗排 Top-20 里，是召回遗漏，换 Rerank 也没用，得调检索/分块/扩 K；如果正确答案在 Top-20 里却没进 Top-3，才是精排问题，此时换 Rerank 或微调精排模型才见效。",
            "code": (
                "# 诊断：Rerank 只能重排已召回的内容\n"
                "if gold not in top20: fix = 'improve_recall_or_chunking'\n"
                "elif gold not in top3: fix = 'improve_reranker'"
            ),
        },
    },
    {
        "id": "P05",
        "title": "【ERP 问答】PostgreSQL + pgvector 向量索引（HNSW vs IVFFlat）选型与调优",
        "question": "你用 PostgreSQL 存 Embedding，为什么不单独上 Milvus/Qdrant？HNSW 和 IVFFlat 怎么选和调优？",
        "tags": ["pgvector", "HNSW", "IVFFlat", "ERP 项目"],
        "diagram": "hnsw",
        "diagram_opts": ["复用 PG 架构收益", "HNSW vs IVFFlat", "关键参数调优"],
        "nowcoder": "向量库选型高频追问",
        "intuition": {
            "headline": "几十万条知识放现有 Postgres 一张表就够了，别为一杯奶专门买头牛",
            "analogy": "独立向量库像新建一座专职仓库，性能上限高，但要多维护一套集群、双写同步、权限和备份。企微知识库和历史咨询是典型的企业中小规模数据，直接复用 PostgreSQL + pgvector，业务元数据、权限、事务和向量放一张表里联查，运维极简。至于索引：IVFFlat 像分行政区先划分好格子，建得快但容易漏边角且数据变了要重划；HNSW 像多层高速路网，查得又快又准，只是建路吃内存。",
            "speech": "感性上，技术选型要看规模和运维成本。企业级 ERP 知识库不像十亿级图文推荐，直接用现有 PostgreSQL 加 pgvector，最大好处是不用维护双写一致性和额外组件，租户权限、生效状态和向量距离在一条 SQL 事务里原子搞定。索引上，HNSW 像多层高速路，查询快、召回稳、不用提前训练聚类中心；IVFFlat 像提前分片区，省内存但数据增量变化后容易偏斜。",
        },
        "theory": {
            "headline": "数据规模/ACID/运维权衡 + HNSW（召回优、写慢费内存）vs IVFFlat（建快省内存、需调 lists）",
            "points": [
                "复用 PG+pgvector 理由：中小规模延迟完全达标、事务强一致（更新文档无需双写 Milvus）、SQL 过滤与 RBAC 原生融合",
                "HNSW 特点：无需空表预训练、动态增量友好、召回/QPS 曲线优；代价是构建慢、内存占用大（调 `m` 和 `ef_construction`）",
                "IVFFlat 特点：构建快、省内存；代价是建索引时需有代表性数据做 k-means 聚类，后续数据分布漂移召回下降（调 `lists`、`probes`）",
                "线上调优与坑：查询时调 `hnsw.ef_search` 权衡召回与延迟；注意带强 WHERE 过滤条件时的过过滤（Over-filtering）问题",
            ],
            "formula": "Recall_HNSW ↑  随着  m ↑,  ef_construction ↑,  ef_search ↑  (代价: 内存↑, 延迟↑)",
            "speech": "理性选型记住一个原则：数据量在百万级以内且强依赖事务过滤和低运维成本时，pgvector 非常划算；真到千万上亿高 QPS 再迁独立分布式向量库。在 pgvector 里我们通常优先 HNSW，因为知识库会持续增量录入新问答，不用像 IVFFlat 那样担心空表聚类或分布漂移。调参上构建期关注 m 和 ef_construction，查询期按预算调 ef_search；遇到租户过滤很严导致不足 K 条，则关注 pgvector 新版的 iterative_scan 或按租户分区。",
        },
        "code_demo": {
            "title": "P05_pgvector_choice.py",
            "code": (
                "# 教学示例：按场景约束对比 HNSW 与 IVFFlat 选型打分\n"
                "def recommend(rows, incremental, mem_tight):\n"
                "    if rows < 10_000:\n"
                "        return 'EXACT_SCAN'\n"
                "    if incremental and not mem_tight:\n"
                "        return 'HNSW (m=16, ef_c=64, ef_s=64)'\n"
                "    if mem_tight:\n"
                "        lists = int((rows / 1000) ** 0.5 * 32)\n"
                "        return f'IVFFlat (lists={lists}, probes=10)'\n"
                "    return 'HNSW (m=16, ef_c=128, ef_s=80)'\n"
                "c1 = recommend(80_000, True, False)\n"
                "c2 = recommend(5_000_000, False, True)\n"
                "c3 = recommend(3_000, True, False)\n"
                "print(c1, c2, c3)"
            ),
            "steps": [
                (1, 10, "索引选型规则函数", "callable(recommend)", "根据数据量、是否持续增量写入、内存是否紧张给出建议索引"),
                (11, 11, "企业知识库场景", "c1", "教学示例 8 万切片且持续增量更新，优先 HNSW 避免分布漂移"),
                (12, 12, "大数据内存紧张", "c2", "500 万行内存紧张时可考虑 IVFFlat 并合理估算 lists 与 probes"),
                (13, 14, "小表直接精确扫描", "c3", "仅 3000 行时精确扫描毫秒级且 100% 召回，压根不用折腾近似索引"),
            ],
        },
        "answer": {
            "headline": "先答“为什么不另起向量库”，再给 HNSW vs IVFFlat 对比与过滤调优",
            "speech": "选 PostgreSQL + pgvector 是务实的工程权衡：企业知识库需要把向量和商户、部门、文档生效状态绑在一条事务里，用 PG 免去了双写 Milvus/Qdrant 的一致性和运维成本，百万级以内性能完全够用。索引选型上我选 HNSW 而不是 IVFFlat，因为群咨询会不断增量沉淀新问答，HNSW 不依赖建索引时的数据分布聚类、召回更稳、查询更快；构建时设合理的 m 和 ef_construction，查询期用 hnsw.ef_search 平衡召回和 P95。如果出现多条件 WHERE 过滤导致召回不足，就结合分区或 iterative_scan 解决。",
            "points": [
                "突出事务一致性、元数据联查、零额外组件运维收益",
                "清晰对比 HNSW（增量友好高召回费内存）与 IVFFlat（建快省内存怕漂移）",
                "点出 `m/ef_construction/ef_search` 及强过滤过过滤坑点",
            ],
            "code": (
                "CREATE INDEX idx_kb_hnsw ON kb_chunks\n"
                "USING hnsw (embedding vector_cosine_ops)\n"
                "WITH (m = 16, ef_construction = 64);\n"
                "-- 查询期会话级调优\n"
                "SET LOCAL hnsw.ef_search = 64;"
            ),
        },
        "follow1": {
            "q": "什么时候你会果断把 pgvector 迁移到 Milvus/Qdrant 等专业向量库？",
            "a": "出现三个信号之一时迁：向量量级涨到千万甚至上亿、单机 PG 内存放不下 HNSW 索引导致频繁磁盘 IO；写入吞吐和查询 QPS 高到影响核心业务库稳定性；需要复杂分布式分片、冷热分层或原生混合标量稀疏多路索引。",
            "code": (
                "# 迁移过渡思路：先只读双写 + 影子流量比对 Recall/P95\n"
                "if vec_count > 10_000_000 or pg_mem_pct > 75:\n"
                "    plan_migration('qdrant_or_milvus')"
            ),
        },
        "follow2": {
            "q": "为什么刚建完索引只有 1000 条数据时，IVFFlat 经常漏掉明显匹配的文档？",
            "a": "因为 IVFFlat 基于 k-means 把向量分成 `lists` 个桶，查询时默认只搜 `probes=1` 个最近桶。如果数据量太小或插入后分布变了，且目标向量恰好落在相邻桶边界，只探 1 个桶就会直接漏召回。调大 `probes` 或直接换 HNSW 即可。",
            "code": (
                "SET ivfflat.probes = 10;  -- 提高探桶数以改善边界召回"
            ),
        },
    },
    {
        "id": "P06",
        "title": "【ERP 问答】MCP 查日志/查代码时，谁选工具、谁真正鉴权执行？",
        "question": "在企微群排查流程里，接入了查日志和检索代码的 MCP 工具，到底是谁选工具、谁负责真正鉴权和执行？",
        "tags": ["MCP", "鉴权边界", "工具调用", "ERP 项目"],
        "diagram": "mcp_arch",
        "diagram_opts": ["Host 与 Server 边界", "模型只提意图", "Server 强鉴权执行"],
        "nowcoder": "MCP 与安全架构高频追问",
        "intuition": {
            "headline": "模型只是柜台前写申请单的人，真正验工牌、开保险柜的是后台保安",
            "analogy": "很多人误以为“在 Prompt 里写一句只能查当前商户日志”就安全了——那是把保安和客户混为一谈。MCP 架构天然划清了界限：LLM 负责看懂问题并选出“我想调 `search_logs` 工具、关键词是什么”；Host/编排层负责把登录态里的真实商户身份和调用链路传下去；MCP Server 才是真正的执行者和保安，它校验参数、校商户权限、限定只读范围，只把脱敏后的日志片段递出来。",
            "speech": "感性上就是“申请权”和“执行权”彻底分开。模型只负责提申请：它看懂群里的问题后选一个工具名并填业务参数；编排层 Host 不信任模型自己填的商户号，而是把会话里可信的商户上下文附带传给 MCP Server；真正的鉴权、参数校验、只读沙箱执行和日志脱敏，全部在 MCP Server 这边硬卡死。这样哪怕群里有人套话做提示词注入，也越不了权。",
        },
        "theory": {
            "headline": "LLM 决策意图 → Host 注入可信上下文 → MCP Server 执行强鉴权与只读隔离",
            "points": [
                "职责三分：LLM（语义选工具+填业务参数）、MCP Client/Host（协议通信+透传可信 Trace/身份上下文）、MCP Server（Schema 校验+权限鉴权+只读执行）",
                "为什么用 MCP：把日志查询、代码检索等企业工具标准化封装，与具体 Agent 框架解耦，多端复用一套权限契约",
                "关键防线：禁止模型控制 `merchant_id`/环境/只读开关；返回前统一脱敏密钥/手机号并限制返回长度",
                "代码检索边界：仅允许按服务白名单读指定仓库只读快照，严禁任意路径穿越或执行仓库代码",
            ],
            "formula": "Exec(call) = MCP_Server.Verify(TrustedCtx.merchant_id, Schema(call.args)) → ReadOnlyRun",
            "speech": "理性看，这套三层边界解决两个问题：第一是复用与解耦，把查日志和查代码做成独立 MCP Server，以后企微助手、运维后台或 IDE 都能复用；第二是安全纵深防御，模型只见得到脱敏后的工具 Schema，真正敏感的凭据、只读数据库账号和仓库访问令牌全锁在 MCP Server 内部，身份字段由 Host 注入覆盖，Server 侧强制校验商户归属与路径白名单。",
        },
        "code_demo": {
            "title": "P06_mcp_auth_boundary.py",
            "code": (
                "# 教学示例：模型伪造 merchant_id 也无法穿透 MCP Server\n"
                "LOG_STORE = {'m_jiuji': ['E502 pay timeout'], 'm_other': ['SECRET_TOKEN']}\n"
                "def mcp_search_logs(trusted_ctx, llm_args):\n"
                "    # 忽略 llm_args 里可能夹带的 merchant_id，强制取可信上下文\n"
                "    mid = trusted_ctx['merchant_id']\n"
                "    kw = str(llm_args.get('keyword', ''))[:32]\n"
                "    if not kw:\n"
                "        return {'ok': False, 'error': 'empty_keyword'}\n"
                "    hits = [line for line in LOG_STORE.get(mid, []) if kw in line]\n"
                "    return {'ok': True, 'merchant': mid, 'hits': hits}\n"
                "ctx = {'merchant_id': 'm_jiuji'}\n"
                "spoof = {'merchant_id': 'm_other', 'keyword': 'SECRET'}\n"
                "res = mcp_search_logs(ctx, spoof)\n"
                "print(res)"
            ),
            "steps": [
                (1, 2, "多商户隔离日志", "len(LOG_STORE)", "模拟两个商户的日志存储，m_other 含敏感数据"),
                (3, 10, "MCP Server 强鉴权", "callable(mcp_search_logs)", "强制采用 trusted_ctx['merchant_id']，绝不采信 llm_args 里的商户字段"),
                (11, 13, "模拟伪造注入请求", "res['merchant']", "即便模型参数试图伪造 m_other 搜 SECRET，查询域仍被锁死在 m_jiuji"),
                (14, 14, "越权零泄露", "res['hits']", "命中结果为空，彻底阻断跨商户数据越权"),
            ],
        },
        "answer": {
            "headline": "三句话划清：LLM 选工具填意图、Host 传可信上下文、MCP Server 硬鉴权执行",
            "speech": "我按三方职责回答：第一，LLM 只负责“选工具、填业务参数”，比如判断需要调查日志工具并填入错误码和时间段；第二，Host/编排层负责维护协议会话，并从 FastAPI 登录态/群绑定信息里注入可信的商户 ID 和 TraceID；第三，MCP Server 才是真正的鉴权与执行主体，它持有只读凭据、校验参数 Schema、强制按可信商户过滤、限制代码检索仓库白名单，返回前做脱敏裁剪。模型全程拿不到密钥，也没法靠改参数越权。",
            "points": [
                "明确区分 LLM（决策申请）、Host（可信透传）、MCP Server（鉴权执行）",
                "绝不让模型决定 merchant_id、环境或读写权限开关",
                "返回层统一脱敏并裁剪长度，兼顾安全与上下文预算",
            ],
            "code": (
                "@mcp.tool()\n"
                "def search_logs(keyword: str, minutes: int = 15, ctx: Context = ...):\n"
                "    merchant_id = ctx.trusted_merchant_id   # 来自服务端会话，非模型参数\n"
                "    assert 1 <= minutes <= 60\n"
                "    return mask_and_clip(log_client.query(merchant_id, keyword, minutes))"
            ),
        },
        "follow1": {
            "q": "那为什么不直接写本地函数 Function Calling，而要用 MCP？",
            "a": "如果只有这一个助手单进程跑，本地函数更简单；但企业里查日志、查代码通常要给多个机器人和开发工具共享，并且需要跟不同语言服务解耦、独立扩缩容和隔离只读凭据。MCP 提供了标准化的工具发现与调用协议，一次封装多处复用。",
            "code": (
                "# 标准协议封装后，企微助手 / 值班台 / IDE 均可挂载同一只读 Server\n"
                "mcp_clients = ['wecom_bot', 'oncall_console', 'dev_ide']"
            ),
        },
        "follow2": {
            "q": "查代码工具如果支持按文件名读取，怎么防路径穿越（../../etc/passwd）？",
            "a": "做路径规范化与根目录前缀强校验：先 `realpath` 解析掉所有软链和 `..`，再验证路径必须严格位于只读仓库快照目录之下，并过滤 `.env`、密钥证书等敏感后缀。",
            "code": (
                "root = Path(REPO_ROOT).resolve()\n"
                "target = (root / rel_path).resolve()\n"
                "assert target.is_relative_to(root) and target.suffix not in DENY_EXT"
            ),
        },
    },
    {
        "id": "P07",
        "title": "【ERP 问答】群里多人交叉追问，按商户/群/会话怎么隔离不串话？",
        "question": "企微群里经常同时有几个人讨论不同单据或问题，你的 FastAPI 服务和 Checkpoint 怎么隔离不串话？",
        "tags": ["会话隔离", "多租户", "Checkpoint", "ERP 项目"],
        "diagram": "memory_db",
        "diagram_opts": ["三级隔离键", "引用回复归属", "并发串行保护"],
        "nowcoder": "企微群工程细节高频题",
        "intuition": {
            "headline": "像茶馆每桌一个账本：既不能把隔壁桌的菜算进来，也不能同桌混了两拨单子",
            "analogy": "单聊很容易隔离，一个用户一条线就行。但企微群里张三刚问“收银机报错”，一分钟后李四插一句“帮我查退货单”，张三又追问“刚才那个重启了还不行”。如果只用 `chat_id` 当会话键，两人对话瞬间搅成一锅粥！所以必须用三级键：商户管租户数据隔离，群管场景，会话（引用链或主题线程）管单次排查上下文；每条消息先归属到自己的线程再读写 Checkpoint。",
            "speech": "感性上，群聊隔离难在“多人同时聊不同事”。单靠群 ID 当会话键，张三问报错、李四问退货立刻就会串话。所以在 FastAPI 服务里，我按商户、群、会话三级维度做隔离：商户卡死权限和数据域，群卡死业务场景，会话 ID 优先绑企微的引用回复链或话题线程，没有引用时才按发言人和时间窗归并。再配合 LangGraph Checkpoint 的 thread_id，保证各聊各的互不串话。",
        },
        "theory": {
            "headline": "Composite Thread Key + 租户校验 + 消息引用路由 + 会话级并发锁",
            "points": [
                "复合主键设计：`thread_id = f'{merchant_id}:{chat_id}:{session_id}'`，避免不同商户或不同群 ID 碰撞",
                "群消息归属策略：优先用企微引用/回复消息 ID 绑定同一排查会话；无引用且带 @机器人时按 `(user_id, 活跃时间窗)` 归并",
                "数据双层隔离：不仅对话历史隔离，检索和 MCP 工具调用也强制带 `merchant_id` 作为前置过滤条件",
                "防并发覆盖：同一 `thread_id` 加短租约/串行锁（队列化处理连发消息），防止两个请求并发读旧 Checkpoint 相互覆盖",
            ],
            "formula": "Key = (merchant_id, chat_id, session_id) ;  Lock(Key) → Load → Step → Save",
            "speech": "理性设计成四条约束：第一是复合 thread_id 把商户、群、会话全部编进去，杜绝单键碰撞；第二是解析群消息的引用关系，区分“延续刚才的故障”还是“新开了一个问题”；第三是历史、知识库过滤和工具权限全部共享同一个可信商户维度；第四是同线程并发写 Checkpoint 要加锁或按队列串行消费，防止两个人同时追问同一话题把状态写丢。",
        },
        "code_demo": {
            "title": "P07_session_isolation.py",
            "code": (
                "# 教学示例：按商户/群/会话复合键隔离 LangGraph Checkpoint\n"
                "def build_thread_id(merchant, chat, session):\n"
                "    return f'{merchant}:{chat}:{session}'\n"
                "ckpts = {}\n"
                "def append_turn(merchant, chat, session, msg):\n"
                "    tid = build_thread_id(merchant, chat, session)\n"
                "    ckpts.setdefault(tid, []).append(msg)\n"
                "    return tid, len(ckpts[tid])\n"
                "append_turn('m1', 'g100', 's_zhang', '收银机报错 E502')\n"
                "append_turn('m1', 'g100', 's_li', '怎么导出退货报表')\n"
                "append_turn('m1', 'g100', 's_zhang', '重启了还是报 E502')\n"
                "append_turn('m2', 'g100', 's_zhang', '另一商户同群号测试')\n"
                "print(ckpts)"
            ),
            "steps": [
                (1, 3, "三级复合键构造", "build_thread_id('m1', 'g100', 's1')", "把商户、群、会话拼成唯一 thread_id，从根源消除跨租户/跨人碰撞"),
                (4, 8, "写入隔离状态", "callable(append_turn)", "每次只读写所属 thread_id 的历史列表，彼此完全不可见"),
                (9, 11, "同群两人交叉问", "len(ckpts['m1:g100:s_zhang'])", "张三的两次 E502 追问精准聚在一起，未被李四的退货问题打断"),
                (12, 13, "跨商户同号隔离", "len(ckpts)", "哪怕群 ID 和会话 ID 巧合相同，商户 m1 和 m2 仍分属不同键互不串话"),
            ],
        },
        "answer": {
            "headline": "三级复合键 + 群引用归并 + 工具检索同步隔离 + 同线程锁",
            "speech": "群里多人交叉追问不串话，我在 FastAPI 接入层和 LangGraph Checkpoint 里做了三层保障。第一是复合键设计：thread_id 由 `merchant_id + chat_id + session_id` 组成，商户管租户数据边界，群管渠道场景，会话管单个话题，彻底避免单键碰撞。第二是群消息归属：用户引用回复机器人时直接继承原 session_id；没引用但紧接着追问时结合发言人和时间窗判断是否延续，实在模糊就简短确认指哪一单。第三是同线程串行锁，避免两条并发追问互相覆盖 Checkpoint，且知识检索和 MCP 查日志都强制带上同一商户 ID。",
            "points": [
                "复合主键 `(merchant_id, chat_id, session_id)` 杜绝碰撞",
                "结合引用回复链与发言人时间窗处理群里交叉提问",
                "同线程加锁防并发覆盖 Checkpoint，检索/工具全链路带商户隔离",
            ],
            "code": (
                "tid = f'{ctx.merchant_id}:{ctx.chat_id}:{resolve_session(msg)}'\n"
                "async with thread_lock(tid):\n"
                "    out = await graph.ainvoke(inp, config={'configurable': {'thread_id': tid}})"
            ),
        },
        "follow1": {
            "q": "如果张三问了一个问题后没点“引用回复”，但五分钟后李四顺着张三的截图继续追问怎么办？",
            "a": "这是企微群真实高频痛点！工程上可以做“轻量话题续接提示”：在群消息里带简短单号/问题摘要供同事直接引用；对于无引用的模糊追问（如“刚才那个怎么解决”），如果群内近几分钟有多个活跃会话，直接反问让用户点选要追问哪条，绝不盲目把别人的日志拼给李四。",
            "code": (
                "if is_ambiguous_followup(msg) and len(active_sessions(chat_id)) > 1:\n"
                "    return ask_user_to_pick_topic(active_sessions(chat_id))"
            ),
        },
        "follow2": {
            "q": "长期运行后 Checkpoint 表会不会越来越大？怎么归档？",
            "a": "按 `session_id` 设活跃过期时间（如 24 小时无追问即结单），后台任务定期把已完结会话沉淀成摘要/评测样本，并按保留策略清理或冷备历史明细 Checkpoint，控制表体积和查询延迟。",
            "code": (
                "# 结单后冷备历史 step，仅保留摘要用于知识沉淀\n"
                "DELETE FROM checkpoints WHERE updated_at < NOW() - INTERVAL '30 days';"
            ),
        },
    },
    {
        "id": "P08",
        "title": "【ERP 问答】模型超时限流用 RetryPolicy 指数退避，如何防重复发群消息？",
        "question": "调用大模型超时或限流时你用了 RetryPolicy 做指数退避，那怎么保证不会因此往企微群里连发两三条一模一样的回复？",
        "tags": ["RetryPolicy", "指数退避", "防重发", "ERP 项目"],
        "diagram": "circuit_breaker",
        "diagram_opts": ["只重试无副作用节点", "指数退避加抖动", "出站幂等去重"],
        "nowcoder": "分布式一致性与重试高频题",
        "intuition": {
            "headline": "改草稿可以重写三遍，但往群里点“发送”必须单独拿一张发货小票",
            "analogy": "把“写答案”和“发群消息”塞在同一个函数里一起重试，就像外卖员菜做好了门没敲开，结果退回厨房又炒了一遍还连送两份！正确做法是彻底拆开：模型节点只管在草稿纸上写字，超时限流尽管按指数退避加随机抖动重试；等草稿彻底写稳了，再交给独立的群发节点，拿着唯一消息小票（`msg_id + reply_step`）发一次，发过就登记不再重发。",
            "speech": "感性上就是把“写草稿”和“按发送”拆开。写草稿是纯计算无副作用的，大模型超时或报 429 限流，只重试模型节点就行，配合指数退避和随机抖动避免惊群。发企微群消息是有外部副作用的，绝对不能放进 RetryPolicy 里一起重跑。我把它做成独立出站步骤，并绑定基于入站消息 ID 的幂等键，确保同一问最多发一次。",
        },
        "theory": {
            "headline": "副作用解耦 + 有界指数退避（带 Jitter）+ 错误分类 + 出站幂等键",
            "points": [
                "节点解耦：RetryPolicy 仅挂载在纯模型推理节点；企微群发动作独立在图末端或由出站消费者执行",
                "仅重试可重试错误：对 Timeout / 429 / 5xx 退避重试；对 400 参数错误、权限拒绝等永久错误立即失败不重试",
                "指数退避 + Full Jitter：`delay = rand(0, min(cap, base * 2^attempt))`，防止大量并发同时醒来再次打爆限流",
                "出站幂等与回调去重：入站用企微 `msg_id` 防微信重复推送，出站用 `idempotency_key = f'{msg_id}:reply'` 防重复发送",
            ],
            "formula": "delay(n) = random(0, min(cap, base · 2^n))",
            "speech": "理性设计守住四条线：第一，重试范围最小化，只包 LLM 调用节点，把有副作用的群发节点剥离出去；第二，严格区分瞬态错误和永久错误；第三，用带随机抖动的指数退避和总重试上限，防止重试风暴；第四，入站按企微事件 msg_id 去重，出站维护发送记录表（pending/sent），即使发生极端进程崩溃恢复也不会往群里刷屏。",
        },
        "code_demo": {
            "title": "P08_retry_idempotent_send.py",
            "code": (
                "# 教学示例：模型节点指数退避，群发节点严格幂等解耦\n"
                "def backoff_delays(base=0.5, cap=4.0, attempts=4):\n"
                "    return [min(cap, base * (2 ** i)) for i in range(attempts)]\n"
                "sent_keys, group_msgs = set(), []\n"
                "def llm_generate_with_retry(fail_times):\n"
                "    for i in range(4):\n"
                "        if i >= fail_times:\n"
                "            return '排查结论：网关超时', i + 1\n"
                "    return '降级转人工', 4\n"
                "def send_wecom_once(msg_id, text):\n"
                "    key = f'{msg_id}:reply'\n"
                "    if key not in sent_keys:\n"
                "        sent_keys.add(key); group_msgs.append(text)\n"
                "delays = backoff_delays()\n"
                "reply, tries = llm_generate_with_retry(2)\n"
                "send_wecom_once('wx_901', reply); send_wecom_once('wx_901', reply)\n"
                "print(delays, tries, len(group_msgs))"
            ),
            "steps": [
                (1, 3, "指数退避序列", "backoff_delays()", "退避间隔按 0.5→1→2→4 秒指数放大并受 cap 封顶（生产会再乘随机抖动）"),
                (5, 9, "仅重试模型节点", "callable(llm_generate_with_retry)", "模拟前 2 次超时限流、第 3 次成功，全程没有触碰群发逻辑"),
                (10, 13, "出站幂等发送器", "callable(send_wecom_once)", "按 wx_901:reply 去重，哪怕回调或恢复触发两次也只真正发一次"),
                (14, 17, "验证零重复刷屏", "(tries, len(group_msgs))", "模型共尝试 3 次才成功，但企微群最终只收到恰好 1 条消息"),
            ],
        },
        "answer": {
            "headline": "节点彻底拆分 + 指数退避加抖动 + 入站出站双幂等",
            "speech": "我主要靠三件事杜绝重复发群消息。第一是节点解耦：在 LangGraph 里只给模型推理节点挂 RetryPolicy，绝不把企微群发接口放在同一个节点或重试边界里，让无副作用的生成和有副作用的外发完全分开。第二是规范重试策略：只针对超时、429 和 5xx 做有界指数退避并加随机抖动防止重试风暴，4xx 参数错直接失败不重试。第三是双端幂等：入站按企微推送的 msg_id 去重，出站按 `msg_id:reply` 写发送状态记录，即使节点重启恢复，查到已发送就不再发第二遍。",
            "points": [
                "RetryPolicy 仅作用在无副作用模型节点，与群发节点解耦",
                "区分瞬态/永久错误，退避必须带 cap 与 jitter 防重试风暴",
                "入站 msg_id + 出站幂等键状态表双保险防刷屏",
            ],
            "code": (
                "# 只给纯模型节点挂 RetryPolicy，群发节点独立在图外或末端\n"
                "graph.add_node('llm_reply', call_llm, retry=RetryPolicy(\n"
                "    max_attempts=3, initial_interval=0.5, backoff_factor=2.0, jitter=True\n"
                "))\n"
                "graph.add_node('send_msg', idempotent_wecom_send)  # 无自动重放"
            ),
        },
        "follow1": {
            "q": "如果调用企微发送接口时网络超时了，你不知道腾讯那边到底发出去了没，怎么办？",
            "a": "这是经典的“发送结果未知”问题：优先看企微接口是否支持客户端自定义 `msgid` 幂等键，支持就直接带原 key 重试；不支持则在状态表标记 `UNKNOWN`，不要盲目自动重发，宁可记告警或提示用户/人工核查，避免群里连刷两条。",
            "code": (
                "try:\n"
                "    wecom.send(text, client_msg_id=key); mark('SENT')\n"
                "except ReadTimeout:\n"
                "    mark('UNKNOWN')  # 无服务端幂等时不盲目自动重发"
            ),
        },
        "follow2": {
            "q": "重试 3 次每次都在等，会不会拖垮整个 FastAPI 响应并触发企微 5 秒回调超时？",
            "a": "会！所以企微回调接口必须“秒回 ACK、后台异步跑”：收到事件先入队去重并立刻返 200 给企微，防止企微自己以为超时又推一遍；退避重试全部发生在后台异步 Worker 里，并设好总截止时间，超时就降级转人工。",
            "code": (
                "@app.post('/wecom/callback')\n"
                "async def on_event(ev):\n"
                "    if dedup.add_if_new(ev.msg_id): queue.enqueue(ev)\n"
                "    return {'errcode': 0}  # 毫秒级 ACK，避免企微重推"
            ),
        },
    },
    {
        "id": "P09",
        "title": "【ERP 问答】用 Langfuse 追踪节点耗时与 Token 用量，怎么定位慢请求？",
        "question": "线上反馈企微助手偶尔回复很慢，你是怎么用 Langfuse 追踪节点耗时和 Token 用量来定位慢请求的？",
        "tags": ["Langfuse", "Trace", "慢请求定位", "ERP 项目"],
        "diagram": "metrics",
        "diagram_opts": ["Trace→Span 瀑布图", "关键路径定位", "Token 与成本归因"],
        "nowcoder": "LLMOps 可观测必问",
        "intuition": {
            "headline": "像医院的流水体检单：不是笼统说“人难受”，而是标出哪一项耗时占了八成",
            "analogy": "用户只知道“等了 8 秒才回”，但你猜不到是意图识别慢、混合检索慢、MCP 查日志卡住、还是大模型吐了太多废话。Langfuse 把一次群咨询拆成一棵瀑布树（Trace → Span）：意图 180ms、检索 90ms、Rerank 110ms、查日志工具 4200ms、生成 1800ms，哪一格最宽一眼看穿，还能同时看到每一步吃了多少输入/输出 Token。",
            "speech": "感性上，Langfuse 就是给每次群咨询拍一张 CT 瀑布图。没有它，大家只能猜是不是大模型抽风；有了它，一次慢请求拆成意图、检索、精排、MCP 工具、生成各个 Span，谁占了大头一目了然。再结合输入和输出 Token 用量，还能区分“到底是模型慢了”，还是“某个日志片段没裁剪塞了两万 Token 把 Prefill 拖爆了”。",
        },
        "theory": {
            "headline": "Trace/Span 瀑布分解 + 元数据关联 + Token/TTFT 双维度归因",
            "points": [
                "层级建模：一次群消息是一个 `Trace`，携带 `merchant_id/chat_id/session_id/route` 元数据；LangGraph 各节点与工具调用为子 `Span/Generation`",
                "四类常见慢请求根因：① MCP 外部工具慢或超时重试；② Prompt/日志上下文膨胀导致输入 Token 激增；③ 模型排队/限流触发 RetryPolicy 退避；④ ReAct 步数过多串行累加",
                "按分位筛选：先在 Langfuse 按总耗时降序筛选长尾慢 Trace（如 P95 以上），再按耗时占比统计瓶颈节点",
                "低侵入上报：异步批量上报，绝不阻塞主请求链路；Prompt/日志正文按规范脱敏",
            ],
            "formula": "Share(span_i) = T(span_i) / T_total_trace",
            "speech": "理性排查按四步走：第一步先看时间窗内按总延迟倒序排的慢 Trace，排除偶发网络抖动；第二步看 Span 瀑布占比，锁定是 LLM 生成慢、工具慢还是重试等待；第三步交叉看 `input_tokens`、`output_tokens` 和 `retry_count`，快速判断是不是上下文膨胀或触发了指数退避；第四步按商户/路由打标聚合，看慢请求是不是集中在某一类排查分支，然后针对性裁剪日志、设超时或加缓存。",
        },
        "code_demo": {
            "title": "P09_langfuse_bottleneck.py",
            "code": (
                "# 教学示例：根据单次 Trace 的 Span 耗时定位慢请求瓶颈\n"
                "trace_spans = [\n"
                "    {'name': 'intent', 'ms': 190, 'in_tok': 420},\n"
                "    {'name': 'hybrid_rag', 'ms': 110, 'in_tok': 0},\n"
                "    {'name': 'mcp_logs', 'ms': 3800, 'in_tok': 0},\n"
                "    {'name': 'llm_answer', 'ms': 2100, 'in_tok': 6400},\n"
                "]\n"
                "total_ms = sum(s['ms'] for s in trace_spans)\n"
                "top_span = max(trace_spans, key=lambda x: x['ms'])\n"
                "top_share = round(top_span['ms'] / total_ms * 100, 1)\n"
                "fat_prompt = [s['name'] for s in trace_spans if s['in_tok'] > 4000]\n"
                "print(total_ms, top_span['name'], top_share, fat_prompt)"
            ),
            "steps": [
                (1, 7, "模拟慢 Trace 瀑布", "len(trace_spans)", "教学示例：4 个核心 Span，含耗时与输入 Token 统计"),
                (8, 8, "端到端总耗时", "total_ms", "总耗时高达 6200ms，明显属于长尾慢请求"),
                (9, 10, "定位头号瓶颈", "(top_span['name'], top_share)", "mcp_logs 单节点就占了 61.3% 的耗时，优先排查日志工具超时或查询范围过大"),
                (11, 12, "发现上下文膨胀", "fat_prompt", "同时捕获 llm_answer 输入达 6400 Token，提醒我们顺手裁剪日志片段"),
            ],
        },
        "answer": {
            "headline": "Trace 按节点打点 + 瀑布占比找头号瓶颈 + Token/重试交叉归因",
            "speech": "我用 Langfuse 把每次群咨询都打成一个 Trace，挂上商户、群、路由分支等标签，里面每个 LangGraph 节点、混合检索、Rerank、MCP 工具和模型调用都是独立 Span，并记录输入输出 Token 和耗时。定位慢请求分三步：先按总延迟倒序捞出长尾 Trace，看瀑布图里哪个 Span 耗时占比最大；再看这个 Trace 的 `input_tokens`、`output_tokens` 和是否触发了重试退避，迅速分清是“工具查询慢”、“日志没裁剪导致输入膨胀”，还是“上游限流重试等待”；最后按标签聚合看是共性瓶颈还是个案，再去针对性限窗、裁剪或优化超时。",
            "points": [
                "Trace 携带 `merchant/chat/route` 标签，Span 严格对齐图节点",
                "结合耗时占比、Token 数与重试次数区分四类慢根因",
                "强调异步上报与数据脱敏，不拖慢主链路也不泄露敏感日志",
            ],
            "code": (
                "with langfuse.trace(name='wecom_qa', metadata={'merchant': mid, 'route': route}) as tr:\n"
                "    with tr.span(name='mcp_logs') as sp:\n"
                "        logs = fetch_logs(err_code)\n"
                "        sp.update(metadata={'rows': len(logs), 'clipped_chars': len(logs_txt)})\n"
                "    tr.generation(name='llm_answer', usage={'input': in_tok, 'output': out_tok})"
            ),
        },
        "follow1": {
            "q": "Langfuse 自己挂了或者上报变慢，会影响企微群助手正常回复吗？",
            "a": "绝对不能！观测系统必须失败开放（Fail-open）：采用后台异步队列批量 Flush，设短超时，上报异常只记本地警告并丢弃超额 Trace，绝不抛异常阻断用户回复主链路。",
            "code": (
                "try:\n"
                "    langfuse.flush_async(timeout_ms=200)\n"
                "except Exception:\n"
                "    logger.warning('langfuse drop batch')  # 不影响主业务"
            ),
        },
        "follow2": {
            "q": "Langfuse 和 Prometheus 都在你的简历里，它们两个分工有什么不同？",
            "a": "Prometheus 看宏观聚合曲线（超时率、工具失败率、P95 延迟），擅长秒级触发 Alertmanager 告警；Langfuse 看单次请求微观明细（哪一步慢、Prompt 长什么样、吃了多少 Token、召回了哪几条文档），擅长根因定位和效果评测。先靠 Prometheus 发现“出事了”，再钻进 Langfuse 看“为什么”。",
            "code": (
                "# 分工口诀：Prometheus 发现异常 -> Alertmanager 通知 -> Langfuse 查明细"
            ),
        },
    },
    {
        "id": "P10",
        "title": "【ERP 问答】Prometheus 监控 P95 + Alertmanager 合并告警怎么配置？",
        "question": "你用 Prometheus + Alertmanager 监控超时率、工具失败率和 P95，具体指标怎么设计、怎么避免半夜告警轰炸？",
        "tags": ["Prometheus", "Alertmanager", "P95", "ERP 项目"],
        "diagram": "metrics",
        "diagram_opts": ["Histogram 算 P95", "核心告警阈值", "分组抑制防轰炸"],
        "nowcoder": "SRE 与工程化落地追问",
        "intuition": {
            "headline": "平均耗时很会骗人，P95 才暴露真实慢体验；告警要打包发，别一分钟弹 30 条",
            "analogy": "9 个请求 0.5 秒、1 个请求卡了 15 秒，平均值才 1.95 秒看着挺好，但那 10% 的人已经气疯了。所以必须用 Histogram 看 P95/P99。半夜上游模型抖动时，超时率、工具失败率、P95 会同时飙红，如果每条规则、每个实例各自发微信告警，手机瞬间炸锅。Alertmanager 就像总值班秘书：按服务/故障类型合并成一条（group_by），先等一小会儿看全貌（group_wait），上游全挂时抑制下游噪音（inhibit）。",
            "speech": "感性上看，监控和告警有两大坑：第一个是只看平均值被掩盖，所以耗时必须用 Histogram 算 P95；第二个是告警风暴把值班人吓麻木，所以用 Alertmanager 做分组聚合、静默窗口和抑制规则，把同一场上游抖动合并成一条清晰告警发出来。",
        },
        "theory": {
            "headline": "低基数 Counter/Histogram + PromQL P95/错误率 + group_by/inhibit/repeat_interval",
            "points": [
                "核心指标：请求 Counter（按 status/route）、工具失败 Counter（按 tool/error_type）、端到端与分节点 Histogram（算 P95）",
                "防高基数爆炸：严禁把 `session_id`、`user_id`、`query` 放进 Prometheus Label；明细查 Langfuse",
                "规则设计：用 `rate()` 加合理时间窗（如 5m）和 `for:` 持续时长过滤瞬时毛刺，区分 Warn 与 Critical",
                "Alertmanager 合并：按 `['alertname', 'service']` 分组，配 `group_wait`、`group_interval`、`repeat_interval` 与抑制规则",
            ],
            "formula": "P95 = histogram_quantile(0.95, sum(rate(req_dur_bucket[5m])) by (le))",
            "speech": "理性配置抓住三个关键。第一是指标设计，用 Counter 算超时率和工具失败率，用 Histogram 配合 `histogram_quantile` 算 P95，并且严格控制 Label 基数，绝不把会话 ID 或用户 ID 塞进标签。第二是告警规则用 `for` 防止单次抖动误报。第三是在 Alertmanager 里配置 `group_by` 合并同类告警、`group_wait` 等齐信息、`repeat_interval` 避免刷屏，以及上下游抑制规则减少连带噪音。",
        },
        "code_demo": {
            "title": "P10_prom_alert_group.py",
            "code": (
                "# 教学示例：模拟分位 P95 计算与 Alertmanager 分组合并\n"
                "latencies_ms = [400, 450, 500, 520, 600, 700, 850, 900, 1200, 4800]\n"
                "s = sorted(latencies_ms)\n"
                "avg_ms = round(sum(s) / len(s), 1)\n"
                "p95_idx = min(len(s) - 1, int(0.95 * len(s)))\n"
                "p95_ms = s[p95_idx]\n"
                "alerts = [\n"
                "    {'alertname': 'LLMTimeoutHigh', 'service': 'wecom-bot', 'inst': 'pod-1'},\n"
                "    {'alertname': 'LLMTimeoutHigh', 'service': 'wecom-bot', 'inst': 'pod-2'},\n"
                "    {'alertname': 'MCPToolFail', 'service': 'wecom-bot', 'inst': 'pod-1'},\n"
                "]\n"
                "grouped = {}\n"
                "for a in alerts:\n"
                "    grouped.setdefault((a['alertname'], a['service']), []).append(a['inst'])\n"
                "print(avg_ms, p95_ms, grouped)"
            ),
            "steps": [
                (1, 4, "均值掩盖长尾", "avg_ms", "教学示例 10 个请求里有 1 个卡了 4.8s，平均值仍只有 1092ms"),
                (5, 6, "P95 暴露真实痛点", "p95_ms", "排序取 P95 立刻暴露 4800ms 长尾延迟，均值完全看不出来"),
                (7, 11, "多条并发原始告警", "len(alerts)", "两个 Pod 同时报超时、另报一条工具失败，共 3 条原始告警"),
                (12, 15, "按组聚合防轰炸", "grouped", "按 (alertname, service) 合并后只发 2 条汇总通知，减少重复打扰"),
            ],
        },
        "answer": {
            "headline": "Counter+Histogram 防高基数、P95+持续窗口防毛刺、group_by+抑制防风暴",
            "speech": "监控侧我把指标分成三类：按状态和路由计数的请求 Counter（算超时率）、按工具名和错误类型计数的工具 Counter（算工具失败率）、以及端到端和关键节点的 Histogram（用 `histogram_quantile` 算 P95）。特别注意绝不把 `session_id` 或 `query` 放进 Label 防基数爆炸。告警侧用 5 分钟窗口加 `for` 持续条件过滤偶发毛刺；Alertmanager 里按 `alertname + service` 做 `group_by` 合并，配置 `group_wait`、`group_interval` 和 `repeat_interval`，同时对“上游不可用”做抑制规则，避免一条故障炸出几十条连带告警。",
            "points": [
                "低基数 Label 原则（只放 service/route/tool/status，不放 user/session）",
                "PromQL 用 `rate()` + `for:` 稳定算超时率、工具失败率、P95",
                "Alertmanager 用分组、等待、重复间隔与抑制规则治理告警风暴",
            ],
            "code": (
                "# Alertmanager 关键配置示意\n"
                "route:\n"
                "  group_by: ['alertname', 'service']\n"
                "  group_wait: 30s\n"
                "  group_interval: 5m\n"
                "  repeat_interval: 4h"
            ),
        },
        "follow1": {
            "q": "Prometheus 的 Histogram 怎么定 Bucket 边界，才能让 LLM 的 P95 算得准？",
            "a": "默认 HTTP 毫秒级 Bucket（比如上限 1 秒或 10 秒跨度太大）不适合 LLM/Agent。应按业务分布设置更细的秒级 Bucket（如 0.3, 0.5, 1, 1.5, 2, 3, 5, 8, 12, 20 秒），确保 P95 附近有足够分辨度，避免插值失真。",
            "code": (
                "LLM_BUCKETS = (0.3, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0, 20.0)\n"
                "req_dur = Histogram('agent_req_seconds', 'duration', ['route'], buckets=LLM_BUCKETS)"
            ),
        },
        "follow2": {
            "q": "半夜突然收到“工具失败率升高”，但只有某个冷门工具晚上跑了 2 次失败了 1 次，怎么减少这种误报？",
            "a": "给百分比告警加最小流量门槛（如 `and sum(rate(tool_calls[5m])) * 300 >= 10`），低样本量时不按 50% 失败率报警，既保留真实高并发故障的敏感度，又干掉夜间小样本噪点。",
            "code": (
                "expr: (\n"
                "  sum by (tool) (rate(tool_fail_total[5m]))\n"
                "  / sum by (tool) (rate(tool_calls_total[5m])) > 0.1\n"
                ") and (sum by (tool) (increase(tool_calls_total[5m])) >= 10)"
            ),
        },
    },
    {
        "id": "P11",
        "title": "【ERP 问答】用历史咨询建评测集（Hit@5/Recall@5），如何区分三类错误？",
        "question": "你说用历史咨询建了评测集、看 Hit@5 和 Recall@5，怎么区分“知识缺失、检索遗漏、生成错误”这三类错误？",
        "tags": ["评测集", "Hit@5", "Recall@5", "错误归因"],
        "diagram": "metrics",
        "diagram_opts": ["历史样本构建", "Hit@5/Recall@5", "三类错误归因"],
        "nowcoder": "RAG 评测与归因高频题",
        "intuition": {
            "headline": "像批改开卷考试：没发教材、没翻到那页、翻到了却抄错，治法完全不同",
            "analogy": "开卷考试答错了，盲目怪学生（换大模型、改 Prompt）往往白费劲。你得依次查三件事：第一，标准答案到底在不在教材库里？不在就是**知识缺失**（得补文档）；第二，在库里但前 5 条检索没捞出来？那就是**检索遗漏**（得调分块/混合检索/Rerank）；第三，正确页都翻到桌面上了结果还是答错？这才是**生成错误**（得改 Prompt、约束引用或换模型）。",
            "speech": "感性上就是开卷考试的三步错题归因。答错了先别急着骂模型，按漏斗查三层：教材里根本没收录这条，叫知识缺失，改 Prompt 永远没用；教材里有但前五条没翻出来，叫检索遗漏，得优化分块、保留错误码和混合检索；正确文档明明已经塞给模型了它还胡说，才叫生成错误，这时候才该调 Prompt、加引用约束或升级模型。",
        },
        "theory": {
            "headline": "逐层诊断决策树 + Hit@5（命中至少一条）vs Recall@5（找全比例）",
            "points": [
                "评测集构建：从历史真实咨询抽样脱敏，覆盖口语、错误码、多轮追问与“库外无解”负例，标注标准文档切片 ID 与参考答案",
                "Hit@5 vs Recall@5：单文档问题关注 Hit@5（前 5 是否命中至少 1 条标准块）；多证据复合问题关注 Recall@5（前 5 找全了多少条标准块）",
                "三类归因边界：① `gold_docs` 为空/未入库 → 知识缺失；② `gold_docs` 在库但未进 Top-5 → 检索遗漏；③ `gold_docs` 已入上下文但答案错/幻觉 → 生成错误",
                "迭代优先级：每次改动只跑同一套回归集对比指标变化，按占比最高的一类集中治理",
            ],
            "formula": "Hit@5 = mean( I(|Gold ∩ Top5| ≥ 1) ) ;  Recall@5 = mean( |Gold ∩ Top5| / |Gold| )",
            "speech": "理性归因就是把端到端错题拆到数据、检索、生成三个责任人。先标清楚每道历史题依赖的标准切片集合 Gold。如果库里根本没对应知识，判知识缺失，去补运营文档和历史解答；如果 Gold 在库里但没出现在 Top-5，判检索遗漏，分别看是词法漏还是向量漏；如果 Gold 已经完整送进 Prompt 而回答依然偏离或编造，判生成错误。注意 Hit@5 看“有没有捞到”，Recall@5 看“多条证据捞全没”，两者要分开看。",
        },
        "code_demo": {
            "title": "P11_eval_error_triage.py",
            "code": (
                "# 教学示例：计算 Hit@5 / Recall@5 并做三类错误归因\n"
                "cases = [\n"
                "    {'gold': set(),         'top5': ['c1'],       'ans_ok': False},\n"
                "    {'gold': {'c2', 'c3'},  'top5': ['c2', 'c9'], 'ans_ok': False},\n"
                "    {'gold': {'c4'},        'top5': ['c4', 'c8'], 'ans_ok': False},\n"
                "    {'gold': {'c5', 'c6'},  'top5': ['c5', 'c6'], 'ans_ok': True},\n"
                "]\n"
                "def classify(c):\n"
                "    if c['ans_ok']: return 'PASS'\n"
                "    if not c['gold']: return 'KB_MISSING'\n"
                "    if not c['gold'].issubset(set(c['top5'])): return 'RETRIEVAL_MISS'\n"
                "    return 'GEN_ERROR'\n"
                "in_kb = [c for c in cases if c['gold']]\n"
                "hit5 = round(sum(bool(c['gold'] & set(c['top5'])) for c in in_kb) / len(in_kb), 2)\n"
                "rec5 = round(sum(len(c['gold'] & set(c['top5'])) / len(c['gold']) for c in in_kb) / len(in_kb), 2)\n"
                "triage = [classify(c) for c in cases]\n"
                "print(hit5, rec5, triage)"
            ),
            "steps": [
                (1, 7, "四条代表性样本", "len(cases)", "教学示例覆盖：知识缺失、部分检索漏召回、生成出错、完全通过四种情况"),
                (8, 12, "三类错误分类器", "callable(classify)", "严格按“知识→检索→生成”顺序逐层归因，避免错怪下一层"),
                (13, 15, "Hit@5 与 Recall@5", "(hit5, rec5)", "第 2 题找回了 c2 漏了 c3，所以 Hit@5=1.0 但 Recall@5 降到 0.83"),
                (16, 17, "最终归因清单", "triage", "四道题被精准贴上 KB_MISSING / RETRIEVAL_MISS / GEN_ERROR / PASS 标签"),
            ],
        },
        "answer": {
            "headline": "历史抽样建集 + 区分 Hit@5/Recall@5 + 三步漏斗归因对应不同解法",
            "speech": "我从历史企微咨询里抽样脱敏建回归评测集，保留口语、错误码、多轮和无解负例，并标注每题依赖的标准知识切片和参考答案。指标上同时看 Hit@5 和 Recall@5：单文档题看前 5 有没有命中，多证据题看前 5 有没有找全。失败样本严格按三层归因：库里压根没对应文档是**知识缺失**，解法是补知识；库里有但没进 Top-5 是**检索遗漏**，解法是调分块、保错误码、做混合检索和 Rerank；标准切片都已经进 Prompt 还答错或幻觉才是**生成错误**，再去改 Prompt、约束引用或调模型。",
            "points": [
                "清晰区分 Hit@5（命中≥1）与 Recall@5（找全比例）",
                "按“知识→检索→生成”漏斗归因，每类对应完全不同的修复手段",
                "评测集必须含库外负例，防止只测已知题掩盖乱编问题",
            ],
            "code": (
                "if not case.gold_chunks:\n"
                "    bucket = 'knowledge_missing'   # 补文档/历史解答\n"
                "elif not case.gold_chunks.issubset(top5):\n"
                "    bucket = 'retrieval_miss'      # 调分块/混合检索/Rerank\n"
                "else:\n"
                "    bucket = 'generation_error'    # 改 Prompt/约束引用/换模型"
            ),
        },
        "follow1": {
            "q": "如果一个问题虽然检索到了 c2 和 c3，但模型没有全对答案，你怎么快速区分是 LLM 幻觉还是提示词没写清？",
            "a": "把“忠实度（是否编造原文没有的内容）”和“答案正确率”分开评：原文里没有但模型自己发挥属于幻觉（加严引用约束、降温度、无证据拒答）；原文里有但模型没按业务步骤组织或漏了条件，多半是 Prompt 指令或上下文结构问题。",
            "code": (
                "# 分开统计忠实度与完整性，便于定位生成问题子类型\n"
                "metrics = ['faithfulness', 'answer_correctness', 'abstain_precision']"
            ),
        },
        "follow2": {
            "q": "评测集里“库外知识缺失”样本不断积累，怎么形成闭环？",
            "a": "线上把低置信度转人工后经工程师确认的优质问答脱敏整理，周期性回流候选知识库；同时抽样加入评测集并注意切分“回归基准集”和“新问题探索集”，防止只刷老题过拟合。",
            "code": (
                "# 闭环：转人工结单 -> 人工审核脱敏 -> 增量入库 + 补充评测集"
            ),
        },
    },
    {
        "id": "P12",
        "title": "【ERP 问答】置信度低于 0.8 转人工：阈值怎么定、30%+ 指标怎么算？",
        "question": "简历里写了置信度低于 0.8 转人工、复用历史解答直接回复 30%+ 重复问题——0.8 阈值怎么定？30%+ 的分子分母口径是什么？",
        "tags": ["置信度阈值", "转人工", "指标口径", "ERP 项目"],
        "diagram": "metrics",
        "diagram_opts": ["置信度来源警惕", "阈值 PR 权衡", "30%+ 口径坦诚"],
        "nowcoder": "简历数字真实性必考追问",
        "intuition": {
            "headline": "数字不怕被追问，怕的是说不清“分母是谁、分子算没算答错的”",
            "analogy": "面试官最喜欢揪着简历里的“0.8”和“30%+”连环问：第一，大模型张口报“我 95% 确定”往往是在自信胡说，所以置信度得靠检索/精排分、引用覆盖、工具结果等客观信号组合，0.8 是离线画“自动化率 vs 错误率”曲线选出来的甜点；第二，讲“复用历史解答直接回复 30%+ 重复问题”时，主动交代分子分母（比如分母是总咨询量还是已识别的重复问题量、扣没扣除被人工驳回纠正的），反而显得特别扎实可信。",
            "speech": "感性上，面试官追问“0.8 怎么定、30%+ 怎么算”，其实是在考你有没有真实做过上线评测。首先绝不能让大模型拍脑袋自评 0.8 就信，而是融合检索精排分、是否精确命中历史问答和结构化规则来校准，再在验证集上权衡“转人工太多嫌烦”和“乱回太多出错”定出 0.8。其次 30%+ 必须主动讲清统计口径：分母是谁、分子包含哪些、时间窗和人工回滚率是多少，绝不把演示数据吹成线上指标。",
        },
        "theory": {
            "headline": "客观信号校准阈值 + Coverage–Error 曲线 + 严密分子分母口径定义",
            "points": [
                "置信度信号来源：优先用可验证信号（历史解答匹配度/Rerank 得分/Top1-Top2 间隔/规则命中），警惕纯 LLM 自评过度自信",
                "阈值定法：在留出评测集扫描 τ∈[0.5, 0.95]，画自动化覆盖率（Coverage）vs 自动回复错误率（Risk）曲线，在业务可接受错答率下选最小转人工阈值",
                "30%+ 口径透明化：明确分子（复用历史解答直接回复且未在窗口内再追问/转人工的数量）与分母（统计期内群咨询有效请求总数或重复咨询池总数），不混算测试流量",
                "持续监测：上线后盯“直回后反手转人工/吐槽”比例，防止漂移后阈值失准",
            ],
            "formula": "DirectReplyRate = N_reused_direct_accepted / N_valid_group_queries  (需同时披露错答/回流率)",
            "speech": "理性方法就是经典的 Selective Prediction（选择性预测）曲线：扫描阈值 τ，阈值越高转人工越多、错答越少；阈值越低自动回复率越高、风险越大。我们在验证集上按业务容忍度选出 0.8，并特别提醒自己不要只看单次模型自报分。至于 30%+ 重复问题直回率，面试时我会明确说明口径：以有效咨询为分母、以命中历史已核验解答直接回复且未被立即纠正/追问为分子，并结合人工接管反馈动态复核，不把教学示例数字说成线上实绩。",
        },
        "code_demo": {
            "title": "P12_threshold_and_metric.py",
            "code": (
                "# 教学示例（非真实线上数）：扫描阈值权衡直回率与错答率\n"
                "samples = [\n"
                "    (0.95, True), (0.91, True), (0.86, True), (0.82, True),\n"
                "    (0.78, False), (0.72, True), (0.65, False), (0.55, False),\n"
                "]\n"
                "def eval_tau(tau):\n"
                "    auto = [ok for s, ok in samples if s >= tau]\n"
                "    cov = round(len(auto) / len(samples), 2)\n"
                "    err = round(1 - sum(auto) / len(auto), 2) if auto else 0.0\n"
                "    return {'tau': tau, 'coverage': cov, 'auto_err': err, 'handoff': round(1 - cov, 2)}\n"
                "res = [eval_tau(t) for t in (0.7, 0.8, 0.9)]\n"
                "print(res)"
            ),
            "steps": [
                (1, 5, "教学示例验证集", "len(samples)", "标注为教学示例：8 条带校准分数和正误标签的样本"),
                (6, 10, "阈值评估函数", "callable(eval_tau)", "计算该阈值下的自动覆盖率、自动回复错答率和转人工比例"),
                (11, 11, "0.7 vs 0.8 vs 0.9", "res[1]", "0.7 时错答率 0.33 偏高；0.8 时教学示例实现 0 错答与 50% 覆盖"),
                (12, 12, "避免过度保守", "(res[1]['handoff'], res[2]['handoff'])", "抬到 0.9 虽然也稳，但转人工从 50% 飙升到 75%，损失效率"),
            ],
        },
        "answer": {
            "headline": "讲清客观信号来源、Coverage-Error 扫阈值方法，并主动透明说明指标口径",
            "speech": "这两个问题我很欢迎追问。第一，0.8 不是拍脑袋也不是盲信模型自报，因为模型自评很容易过度自信；我们更看重检索和精排分、Top1 与 Top2 的分差、是否精确命中历史已核验解答等客观信号，在历史评测集上扫描不同阈值画出覆盖率与自动错答率的权衡曲线，在业务可接受的错答率下定在 0.8，低于就转人工。第二，复用历史解答直接回复 30%+ 重复问题这个指标，汇报时我会严格说清分子分母：分母是统计期内的有效重复咨询范围/总咨询量口径，分子是真正命中历史解答直回的数量，同时也要看直回后被人工纠正或二次追问的比例，避免虚高。",
            "points": [
                "强调依赖客观校准信号而非纯模型自报信心",
                "用覆盖率 vs 自动错答率（Selective Prediction）解释 0.8 选型",
                "主动声明 30%+ 的分子/分母定义、时间窗与回流复核率",
            ],
            "code": (
                "# 严谨计算直回率：同时跟踪“直回后反手转人工”回流率\n"
                "direct_rate = len(reused_direct) / len(valid_queries)\n"
                "reopen_rate = len([x for x in reused_direct if x.reopened_or_handoff]) / len(reused_direct)"
            ),
        },
        "follow1": {
            "q": "上线后发现某个月大家突然总说“怎么还是转人工了”，你会怎么排查？",
            "a": "先看分数分布漂移：是新版本 ERP 上线导致大量新错误码没进知识库（分数整体左移，属于知识缺失），还是换了 Embedding/Rerank 模型导致原本的打分尺度变了（需要重新标定阈值 τ），而不是盲目把 0.8 降到 0.6。",
            "code": (
                "# 换模型或大版本发版后必须重新标定阈值分布\n"
                "assert same_score_calibration(old_model, new_model), 're-tune tau!'"
            ),
        },
        "follow2": {
            "q": "为什么不让大模型直接输出 JSON `{\"confidence\": 0.92}` 当转人工依据？",
            "a": "LLM 输出的数字置信度普遍未经校准（Overconfident），遇到语义看似合理的编造照样给 0.9。可靠做法是以检索/精排分、规则命中、工具实测结果为主信号，模型自评最多当辅助特征或否定信号。",
            "code": (
                "conf = 0.55 * rerank_norm + 0.30 * exact_code_bonus + 0.15 * margin_norm"
            ),
        },
    },
    {
        "id": "P13",
        "title": "【Hot Potato】Go 状态机、结构化交接单、模型自检 vs 系统实测与人工验收",
        "question": "介绍你的个人项目 Hot Potato：为什么用 Go 状态机串联 Codex 和 Claude Code？为什么必须区分“模型自检”和“系统实测”？",
        "tags": ["Hot Potato", "Go状态机", "交接单", "人工验收"],
        "diagram": "state_machine",
        "diagram_opts": ["Go 状态机串联", "结构化交接单", "实测核验与人审"],
        "nowcoder": "个人亮点项目压轴追问",
        "intuition": {
            "headline": "像工地接力击鼓传花：包工头说“盖好了”不算，监理点完砖数才能交下一班",
            "analogy": "做 Hot Potato 串联 Codex、Claude Code 和人工验收时，最常遇到一种荒唐事：上一个 Coding Agent 自信满满报告“全部完成”，结果你切过去一看，关键文件压根没生成或没改到！所以 Hot Potato 不信“嘴上说完成”：用 Go 状态机管流转，交接必须填结构化交接单，把**模型自检**和**系统实测**分开列——文件缺失哪怕 Agent 报完成也强行标为 `partial`（部分完成）；最后经人工验收后，下一位执行者自动拿到“已核验文件 + 未解决问题”。",
            "speech": "感性上，Hot Potato 就是治 Coding Agent 交接扯皮的。把 Codex 和 Claude Code 串起来干活，最怕上一个说“我全弄完了”，下一个接盘发现漏文件白忙半天。所以我用 Go 写了一个严格状态机，强制每次交接都产出一份结构化交接单，把“模型自检说了啥”和“系统实际测到了啥”拆成两栏。只要系统查到声明的文件不存在，就算 Agent 报完成也强行降级成部分完成；人工验收之后，下一位接手者会自动拿到核验过的文件清单和遗留问题列表。",
        },
        "theory": {
            "headline": "确定性 Go 状态机 + 声明式交接单 + 客观核验降级 + 上下文精确延续",
            "points": [
                "为什么用 Go 状态机：CLI/编排单二进制易分发、强类型约束状态迁移合法性、并发调用外部进程与超时取消干净",
                "结构化交接单（Handoff）：强字段区分 `self_report`（模型自检声明）与 `system_verified`（系统实测文件存在性/结果）",
                "强制降级规则：若声明产物缺失或实测失败，即便 Agent 返回 `completed`，状态机也强制覆写为 `partial` 并记录缺口",
                "人工验收衔接：人工核验勾选/批注后，下一位执行者（如从 Codex 切到 Claude Code）自动继承“已核验文件 + 未解决问题”，避免重复通读或踩坑",
            ],
            "formula": "FinalStatus = 'completed'  iff  (AgentClaim == 'completed') ∧ (AllDeclaredFilesExist) ∧ SystemChecksPass",
            "speech": "理性设计抓住一个核心不变量：状态跃迁必须由确定性系统事实驱动，而不是由概率模型的自然语言承诺驱动。Go 状态机定义了合法状态和转换守卫，每次轮换 Agent（Codex / Claude Code）都经过结构化交接单落盘，系统侧实测校验宣称文件是否存在、是否符合预期状态；缺失即强行降级为 partial。人工验收节点作为真值锚点，把已确认文件和未解决问题精准打包喂给下一位执行者，大幅降低多模型接力的信息损耗。",
        },
        "code_demo": {
            "title": "P13_hot_potato_handoff.py",
            "code": (
                "# 教学示例：模拟 Hot Potato 交接单“模型自检 vs 系统实测”降级逻辑\n"
                "existing_files = {'internal/fsm.go', 'README.md'}\n"
                "handoff = {\n"
                "    'from': 'codex', 'to': 'claude_code',\n"
                "    'agent_claim': 'completed',\n"
                "    'declared_files': ['internal/fsm.go', 'internal/verify.go'],\n"
                "    'open_issues': ['需补单测'],\n"
                "}\n"
                "def verify_handoff(h, disk):\n"
                "    verified = [f for f in h['declared_files'] if f in disk]\n"
                "    missing = [f for f in h['declared_files'] if f not in disk]\n"
                "    status = h['agent_claim'] if not missing else 'partial'\n"
                "    issues = h['open_issues'] + [f'缺失文件: {m}' for m in missing]\n"
                "    return {'status': status, 'verified_files': verified, 'open_issues': issues}\n"
                "res = verify_handoff(handoff, existing_files)\n"
                "print(res)"
            ),
            "steps": [
                (1, 2, "磁盘真实文件集合", "existing_files", "教学示例：磁盘上实际只有 fsm.go 和 README.md，并没有 verify.go"),
                (3, 8, "Agent 自检交接单", "handoff['agent_claim']", "上一位 Agent 自信地报了 completed，并宣称产出了两个文件"),
                (9, 14, "系统实测守卫", "callable(verify_handoff)", "逐一核对文件真实存在性，只要有缺失就把 status 强制降级为 partial"),
                (15, 16, "给下一位执行者", "res", "实测结果标为 partial，自动带上已核验文件 fsm.go 和新发现的缺失文件问题"),
            ],
        },
        "answer": {
            "headline": "用 Go 状态机做确定性接力，以“实测降级 + 人工验收”杜绝 Agent 虚报完成",
            "speech": "Hot Potato 是我做的多 Coding Agent 接力协作个人项目，核心用 Go 状态机把 Codex、Claude Code 和人工验收串成一条可控流水线。选 Go 是因为单二进制分发轻便、强类型状态转换和进程超时控制可靠。设计上最关键的一点是“结构化交接单”，刻意把**模型自检**和**系统实测**分开：即使上一个 Agent 自报已完成，只要系统实测发现声明的文件缺失，状态机也会强制降级为部分完成并记入缺口。人工验收节点确认后，下一位执行者会自动获得已核验文件清单和未解决问题列表，不用重新从头猜上下文，也杜绝了模型虚报完成导致的接力翻车。",
            "points": [
                "明确 Go 状态机的工程优势：强类型迁移、轻量分发、易控外部 CLI",
                "核心亮点：结构化交接单区分模型自检 vs 系统实测，文件缺失强制标 partial",
                "人工验收闭环：自动向下一位执行者注入“已核验文件 + 未解决问题”",
            ],
            "code": (
                "// Go 伪代码示意：交接单客观核验守卫\n"
                "func VerifyHandoff(h Handoff) VerifiedResult {\n"
                "    missing := findMissingFiles(h.DeclaredFiles)\n"
                "    status := h.AgentClaim\n"
                "    if len(missing) > 0 { status = StatusPartial }\n"
                "    return VerifiedResult{Status: status, Verified: existing, Missing: missing}\n"
                "}"
            ),
        },
        "follow1": {
            "q": "这个项目里为什么还要保留人工验收节点，不能让 Codex 和 Claude Code 互相审查直接闭环吗？",
            "a": "两个模型互审只能抓出部分局部代码缺陷，但仍可能一起偏离真实需求或同时产生幻觉。人工验收是成本低、收益最高的真值锚点：人只需要看“系统实测结果 + 关键差异 + 未解决问题”，拍板通过还是打回，比让两个模型来回烧 Token 空转更稳更快。",
            "code": (
                "# 人类注意力只花在高杠杆判断：实测摘要 + 关键变更 + 未解决问题"
            ),
        },
        "follow2": {
            "q": "如果以后把 Hot Potato 演进成更大的团队平台，你最先补哪块能力？",
            "a": "先补两块：一是把“文件存在性实测”扩展为可插拔的验证器管道（如自动跑单测、lint、类型检查并把失败输出结构化挂入交接单）；二是给交接单补完整的时间线审计与一键回滚到任意验收点的能力。",
            "code": (
                "verifiers = [file_exists_check, go_test_check, lint_check]"
            ),
        },
    },
]
