# -*- coding: utf-8 -*-
"""专题 7：系统设计面试题（10 章：S01–S10）"""

CHAPTERS = [
    {
        "id": "S01",
        "title": "如何设计企业级知识库问答系统",
        "question": "从文档接入、权限控制、检索生成到评测闭环，如何设计一套企业级知识库问答系统？",
        "tags": ["RAG", "权限ACL", "混合检索", "系统设计"],
        "diagram": "sys_arch",
        "diagram_opts": ["离线入库链路", "在线问答链路", "权限过滤与审计"],
        "nowcoder": "大模型系统设计高频第一题",
        "intuition": {
            "headline": "像带门禁的企业图书馆：入库先编目贴标签，借阅先刷工牌再开架",
            "analogy": "小作坊知识库就是把几百份 PDF 丢进抽屉，问什么翻什么。企业级知识库得像正规图书馆：后台有采编部负责解析表格、按章节切块、打部门和密级标签、处理版本更新与失效；前台接待员先刷用户工牌确认能看哪些书架，再同时用目录关键词和语义找候选，精排后带页码引用作答，答不准就记错题本。",
            "speech": "感性上把企业级知识库问答想成一家带门禁的图书馆。后台离线采编部负责解析 PDF 和表格、切分保留标题层级、贴上部门权限和生效时间标签，文档更新还要增量替换旧切片。前台在线接待员第一步不是搜文档，而是先刷工牌过滤权限；第二步结合关键词和向量做混合检索加精排；第三步要求模型基于证据作答并附引用编号，没证据就拒答或转人工。",
        },
        "theory": {
            "headline": "离线/在线双链路解耦 + 前置 ACL 过滤 + 可评测引用闭环",
            "points": [
                "离线管道：文档解析（OCR/版面/表格）→ 语义分块+父子索引 → 双路写入（BM25+向量库）→ 内容哈希增量更新与软删除",
                "前置权限（Pre-filter ACL）：在向量/倒排召回前注入租户、部门、角色过滤条件，严禁召回后再靠 Prompt 掩盖越权内容",
                "在线管道：查询改写 → 混合检索（RRF 融合）→ Cross-Encoder Rerank → 带引用生成与低置信度拒答",
                "质量闭环：日志留痕（Query/召回块/引用/反馈）→ 定期抽样评测 Hit@K、忠实度与越权漏检率",
            ],
            "formula": "Recall_ACL(q, u) = TopK( {d ∈ Docs | ACL(d, u)=True} , α·BM25 + β·Dense )",
            "speech": "理性设计拆成离线、在线和评测三条线。离线负责解析、按结构分块、维护文档版本和内容哈希，做到改一段只重算一段。最关键的安全底线是前置权限过滤，也就是把用户的租户和部门集合作为硬过滤条件压进检索引擎，绝不能让无权文档进入 Prompt。在线走查询改写、BM25 加向量混合召回、RRF 融合、Rerank 精排，最后约束模型逐条标引用，并在日志里记录证据和反馈形成评测闭环。",
        },
        "code_demo": {
            "title": "S01_enterprise_kb_acl.py",
            "code": (
                "docs = [\n"
                "    {'id': 'd1', 'dept': 'hr', 'ver': 2, 'score': 0.91},\n"
                "    {'id': 'd2', 'dept': 'eng', 'ver': 1, 'score': 0.88},\n"
                "    {'id': 'd3', 'dept': 'eng', 'ver': 3, 'score': 0.79},\n"
                "    {'id': 'd4', 'dept': 'fin', 'ver': 1, 'score': 0.95},\n"
                "]\n"
                "def search_with_acl(user_depts, min_score=0.75, top_k=2):\n"
                "    allowed = [d for d in docs if d['dept'] in user_depts]\n"
                "    ranked = sorted(allowed, key=lambda x: x['score'], reverse=True)\n"
                "    hits = [d for d in ranked if d['score'] >= min_score][:top_k]\n"
                "    return {'hits': hits, 'refuse': len(hits) == 0}\n"
                "eng_res = search_with_acl({'eng'})\n"
                "sales_res = search_with_acl({'sales'})\n"
                "print(eng_res, sales_res)"
            ),
            "steps": [
                (1, 6, "带权限切片库", "len(docs)", "知识库里每个切片除了得分，还绑定了部门归属和版本号元数据"),
                (7, 11, "前置过滤函数", "callable(search_with_acl)", "先按 user_depts 硬过滤权限，再排序、卡阈值并支持无证据拒答"),
                (12, 12, "研发用户查询", "eng_res['hits'][0]['id']", "财务切片 d4 分数最高 0.95，但因无权限被前置过滤，研发只拿到 d2 和 d3"),
                (13, 14, "无匹配拒答", "sales_res['refuse']", "销售部门无权访问任何候选切片，系统直接触发拒答避免幻觉"),
            ],
        },
        "answer": {
            "headline": "按“离线入库→在线检索→权限安全→评测闭环”四层展开",
            "speech": "设计企业级知识库问答，我分四层讲。第一层离线入库：按版面和表格解析文档，做父子分块保留标题上下文，按内容哈希增量更新并处理旧版本失效。第二层在线问答：查询改写后做 BM25 加向量混合检索、RRF 融合和 Rerank 精排，最后让模型带引用编号生成并设定低分拒答阈值。第三层企业安全：用前置 ACL 把租户和部门过滤下推到检索层，绝不靠提示词防泄密。第四层评测运维：沉淀点击反馈和历史问答评测 Hit@K 与忠实度，持续迭代切片与词典。",
            "points": [
                "画清离线解析增量更新与在线检索生成双链路",
                "突出前置 ACL 权限过滤和版本失效软删除",
                "用拒答阈值+引用溯源+评测闭环控制幻觉",
            ],
            "code": (
                "filters = {'tenant_id': u.tenant, 'dept': {'$in': u.depts}, 'active': True}\n"
                "cands = hybrid_search(rewrite(q), filters=filters, top_k=20)\n"
                "top3 = rerank(q, cands)[:3]\n"
                "return abstain() if top3[0].score < 0.5 else generate_with_citations(q, top3)"
            ),
        },
        "follow1": {
            "q": "前置过滤（Pre-filter）如果导致召回为空或 HNSW 图不连通怎么处理？",
            "a": "过滤率很高时（比如某小部门只占全库 0.5%），纯图上边遍历边过滤容易扫不到足够结果。工程上三招：按高频租户分片/分区（Partition）建立独立索引；过滤后数量不足时自动降级到精确扫描或放宽 efSearch；对权限标签极细的库用支持 Filtered HNSW / ACORN 或 BM25 倒排先拿候选 ID 集合再算向量距离。",
            "code": (
                "# 大租户独立分区，小租户带过滤并回退精确扫描\n"
                "if tenant_docs < 5000:\n"
                "    return exact_cosine_scan(q_vec, tenant_doc_ids)\n"
                "return hnsw_filtered(q_vec, tenant_id, ef=128)"
            ),
        },
        "follow2": {
            "q": "一份制度文档昨天更新了第三条，怎么保证用户不会再搜到旧规定？",
            "a": "离线管线维护 doc_id + chunk_hash + version + is_active 状态机。新版本入库完成校验后，在事务或原子切换里把旧版本 chunks 标记为 is_active=False 并清理语义缓存，绝不采用先删旧再建新的空窗做法；必要时在引用里同时返回生效日期，方便审计与用户核对。",
            "code": (
                "with db.transaction():\n"
                "    upsert_chunks(doc_id, new_ver, new_chunks, is_active=True)\n"
                "    mark_inactive(doc_id, version_lt=new_ver)\n"
                "    cache.invalidate_by_doc(doc_id)"
            ),
        },
    },
    {
        "id": "S02",
        "title": "如何设计 Text2SQL Agent",
        "question": "如何设计一个准确、安全、可落地的 Text2SQL Agent 来支持业务人员自然语言查数？",
        "tags": ["Text2SQL", "SQL安全", "Schema Linking", "自修正"],
        "diagram": "sys_arch",
        "diagram_opts": ["Schema 召回", "SQL 校验沙箱", "执行自修正"],
        "nowcoder": "企业 BI 与 Data Agent 必问",
        "intuition": {
            "headline": "像请一位资深数据分析师查表：先确认口径和表结构，再进只读沙箱试跑",
            "analogy": "让模型直接裸写 SQL 查生产库，就像让实习生没看数据字典就冲进机房敲命令——字段名猜错、口语“本月营收”没去退款、甚至手滑来个全表扫描。靠谱的 Text2SQL Agent 会先翻数据字典找相关表和指标口径（Schema Linking），生成 SQL 后过安检门（只读、限表、限行数、EXPLAIN 预估成本），报错就看提示改写重试，最后连口径和 SQL 一起端上桌。",
            "speech": "感性上，Text2SQL 不能是“问一句话直接丢模型写 SQL”。靠谱的做法像资深分析师：先查指标口径和表结构字典，把几十上百张表缩到最相关的三五张；再写 SQL 并过一道严格的安检门，只允许单条 SELECT、校验表白名单、强制补 LIMIT、用 EXPLAIN 挡住全表慢查询；执行报错就把报错信息喂回去修正一次，最后结果连同口径说明和 SQL 一起展示。",
        },
        "theory": {
            "headline": "Schema Linking + 语义层口径对齐 + AST 静态校验 + 执行反馈闭环",
            "points": [
                "Schema Linking：用表/字段描述向量检索+外键图扩展，避免几百张表塞爆上下文与干扰模型",
                "语义层（Semantic Layer）与 Few-shot：固化“有效订单/GMV/净利”口径及高频金标 SQL 示例",
                "多层 SQL 安全：AST 解析仅放行 SELECT、注入租户 WHERE 条件、强制 LIMIT、只读从库 + 语句超时",
                "受控自修正：捕获语法/列名错误最多重试 2-3 次，避免死循环；展示执行计划与数据口径供核验",
            ],
            "formula": "SafeSQL = InjectTenant( EnforceLimit( AST_Check( Gen(q, Schema, Metrics, Shots) ) ) )",
            "speech": "理性看，Text2SQL 的核心矛盾是准确性和安全性。准确性靠三件套：Schema Linking 裁剪相关表与枚举值采样、语义层固化指标定义、Few-shot 给出同口径金标例句。安全性绝不能靠正则表达式或 Prompt，必须用 SQL AST 解析器验证是单条只读 SELECT、表字段在白名单内、自动注入租户过滤和 LIMIT，再连只读账号与超时限制的从库执行。",
        },
        "code_demo": {
            "title": "S02_text2sql_guard.py",
            "code": (
                "import re\n"
                "ALLOWED_TABLES = {'orders', 'merchants'}\n"
                "def validate_sql(sql, tenant_id, max_rows=100):\n"
                "    s = sql.strip().rstrip(';')\n"
                "    if ';' in s or not s.upper().startswith('SELECT '):\n"
                "        return False, '仅允许单条 SELECT 查询'\n"
                "    bad = re.search(r'\\b(DROP|DELETE|UPDATE|INSERT|ALTER|INTO)\\b', s, re.I)\n"
                "    if bad:\n"
                "        return False, f'命中禁用关键字: {bad.group(1)}'\n"
                "    tables = {t.lower() for t in re.findall(r'\\b(?:FROM|JOIN)\\s+(\\w+)', s, re.I)}\n"
                "    if not tables or not tables.issubset(ALLOWED_TABLES):\n"
                "        return False, f'非法表名: {tables - ALLOWED_TABLES}'\n"
                "    if 'LIMIT' not in s.upper():\n"
                "        s += f' LIMIT {max_rows}'\n"
                "    return True, f'/* tenant={tenant_id} */ ' + s\n"
                "ok1, r1 = validate_sql('SELECT amt FROM orders', 'm01')\n"
                "ok2, r2 = validate_sql('SELECT * FROM users; DROP TABLE orders', 'm01')\n"
                "print(ok1, r1, ok2, r2)"
            ),
            "steps": [
                (1, 2, "允许表白名单", "ALLOWED_TABLES", "先定义本租户角色允许访问的逻辑表集合，教学示例仅演示两张表"),
                (3, 15, "SQL 静态守卫", "callable(validate_sql)", "检查单语句、SELECT 前缀、禁用写关键字、表白名单，并补全 LIMIT"),
                (16, 16, "合法查询放行", "(ok1, 'LIMIT 100' in r1)", "合法查询自动补上 LIMIT 100，生产中还应由 AST 解析注入租户条件"),
                (17, 18, "注入语句拦截", "(ok2, r2)", "多语句堆叠与 DROP 操作在进入数据库之前就被守卫直接拒绝"),
            ],
        },
        "answer": {
            "headline": "准确性靠 Schema+口径层，安全性靠 AST+只读库+租户注入",
            "speech": "我按“找准表、写对口径、安全执行、可核验”四步设计 Text2SQL Agent。首先做 Schema Linking，检索相关表、字段枚举样本和外键关系，避免全量 schema 撑爆上下文；其次引入指标语义层和金标 Few-shot，把“有效订单”等口语绑定到确定口径；第三过 SQL AST 静态校验，只放行单条 SELECT、校验表白名单、注入租户条件和 LIMIT，再连只读从库加超时和 EXPLAIN 挡住慢查询；最后报错允许自修正最多两次，并把 SQL 与口径说明一起返给用户核对。",
            "points": [
                "先做 Schema Linking 与值采样，解决多表字段选错",
                "靠 AST 解析+白名单+只读从库+超时保障生产安全",
                "区分语法报错可重试、业务口径歧义应追问澄清",
            ],
            "code": (
                "schema = link_schema(q, top_tables=5, sample_values=True)\n"
                "sql = llm_generate_sql(q, schema, metric_defs, few_shots)\n"
                "safe_sql = ast_guard_and_inject_tenant(sql, user.tenant_id, limit=200)\n"
                "if explain_cost(safe_sql) > MAX_COST: return ask_narrow_filter()\n"
                "return run_readonly_with_retry(safe_sql, max_retry=2)"
            ),
        },
        "follow1": {
            "q": "数据库里有 500 张表、很多字段叫 amt_1 或 status，模型总选错怎么办？",
            "a": "靠三件事治本：建一层面向业务的数据字典（给表/字段补中文业务含义和枚举映射，比如 status=3 表示已退款）；只把高频查询汇总成主题宽表或语义视图暴露给 Agent；引入 Few-shot 检索，按问题相似度带上 2-3 条人工核验过的历史 SQL 模板。",
            "code": (
                "# 给字段补业务描述与高频枚举值，而非只给原始 DDL\n"
                "orders.status: '订单状态: 1=待付, 2=已付, 3=退款(GMV需排除)'"
            ),
        },
        "follow2": {
            "q": "为什么说正则拦截 SQL 关键字不够安全，生产应该怎么防？",
            "a": "正则容易被注释绕过、子查询嵌套、大小写混淆或数据库方言函数（如 sleep/load_file）击穿。生产上必须用 sqlglot/sqlparse 解析完整 AST 白名单节点，叠加最小权限只读 DB 账号、视图级行权限（RLS）、statement_timeout 以及独立查询从库。",
            "code": (
                "# 教学示意：用 AST 校验根节点与所有引用表\n"
                "ast = sqlglot.parse_one(sql, read='postgres')\n"
                "assert isinstance(ast, exp.Select) and tables_of(ast) <= ALLOWED"
            ),
        },
    },
    {
        "id": "S03",
        "title": "如何设计支持百万用户的 Agent 服务",
        "question": "如果 Agent 服务要面向百万级用户（高并发峰值），架构上如何设计才能稳住吞吐、成本与体验？",
        "tags": ["高并发", "异步队列", "分层路由", "百万用户"],
        "diagram": "sys_arch",
        "diagram_opts": ["接入与流控", "无状态编排", "模型与存储分层"],
        "nowcoder": "大厂平台架构压轴题",
        "intuition": {
            "headline": "像大医院分诊台：轻症分流窗口快办，急重症才进专家诊室并排队叫号",
            "analogy": "百万用户不能全挤进一个慢吞吞的大模型专家诊室。入口先过分诊台（API 网关限流、鉴权、去重）；高频简单问题直接发印刷好的常见解答（语义缓存/规则路由）；中等任务交给快而便宜的小模型；只有复杂多步排查才进大模型 + 工具异步任务队列，用 SSE/WebSocket 推送进度，让用户边等边看而不超时。",
            "speech": "感性上把百万用户 Agent 服务想成一家大型医院的分诊体系。入口先限流防雪崩，再把重复常见问题用缓存或规则直接拦掉；简单意图路由给便宜的小模型；真正复杂的多步工具调用放进无状态 Worker 队列异步执行，前端走 SSE 推送中间进度。状态绝不放内存，全部下沉到外部 Checkpoint 存储，才能随时横向扩容。",
        },
        "theory": {
            "headline": "接入网关 + 无状态编排 + 异步事件队列 + 分层模型路由 + 外部状态存储",
            "points": [
                "容量估算基线：按 DAU、峰均比、单次步骤数、平均 Token 与超时时长反推网关并发、GPU 槽位和 DB IOPS",
                "无状态 + Checkpoint 外置：API 层与 Worker 层全无状态水平扩缩容；会话状态存 Postgres/Redis，大对象放对象存储",
                "长任务异步解耦：快路径（<2s）同步/SSE 直返，慢任务（多步 Tool）投递消息队列 + 断点续跑 + 背压限流",
                "降本稳态：分层缓存（FAQ/语义/Prefix）+ 大小模型路由 + 租户级令牌桶配额 + 多云供应商熔断切换",
            ],
            "formula": "Peak_Concurrency ≈ Peak_QPS × Avg_Turn_Latency_s  (Little's Law: L = λW)",
            "speech": "理性架构要从利特尔法则算容量开始：高并发下 Agent 最危险的是长耗时请求占满连接池。所以核心设计是无状态编排层加外部状态存储、快慢路径分离。快请求走 SSE 流式直返；慢请求入异步任务队列，Worker 按租户配额和背压消费。成本与稳定性上叠加语义缓存、大小模型分级路由、供应商级熔断降级和全链路追踪，避免一个下游抖动拖垮全站。",
        },
        "code_demo": {
            "title": "S03_capacity_and_routing.py",
            "code": (
                "# 教学示例：利特尔法则估算并发与分层路由降本\n"
                "dau = 1_000_000\n"
                "turns_per_user = 3\n"
                "avg_qps = round(dau * turns_per_user / 86400, 1)\n"
                "peak_qps = round(avg_qps * 6, 1)\n"
                "avg_latency_s = 4.0\n"
                "concurrency = int(peak_qps * avg_latency_s)\n"
                "# 分层路由：40% 缓存/规则, 40% 小模型, 20% 大模型\n"
                "cost_all_big = 1000 * 0.02\n"
                "cost_tiered = 1000 * (0.40 * 0.0005 + 0.40 * 0.003 + 0.20 * 0.02)\n"
                "saving = round((1 - cost_tiered / cost_all_big) * 100, 1)\n"
                "print(avg_qps, peak_qps, concurrency, saving)"
            ),
            "steps": [
                (1, 5, "日活与峰值 QPS", "peak_qps", "教学示例：100 万日活每人 3 轮、峰均比 6 倍，峰值约 208 QPS"),
                (6, 7, "利特尔法则并发", "concurrency", "若平均耗时 4 秒，同时在途请求数 L=λW 约 833，必须无状态+异步扛住"),
                (9, 10, "分层成本对比", "(cost_all_big, cost_tiered)", "按 40% 缓存、40% 小模型、20% 大模型估算每千次调用成本"),
                (11, 12, "综合降本比例", "saving", "分层路由直接省下 73% 的模型推理成本，同时显著拉低平均延迟"),
            ],
        },
        "answer": {
            "headline": "先给容量估算框架，再讲“无状态+异步+路由+容灾”四大支柱",
            "speech": "设计百万用户级 Agent 服务，我先用利特尔法则把并发算清楚：比如 100 万日活每人几轮、峰值并发和平均耗时乘起来，决定了不能用同步阻塞硬扛。架构上分五层：接入网关负责鉴权、租户限流和 SSE 长连接；编排层完全无状态，会话状态外置到 Redis/Postgres；快慢分离，简单问答直返，多步重任务丢异步队列由 Worker 消费；智能路由加缓存把大部分请求消化在缓存和小模型里；底层用统一模型网关做多供应商熔断和降级，确保局部故障不影响整体可用。",
            "points": [
                "用 L = λW 量化长连接并发压力与 Worker 槽位",
                "无状态服务 + 状态外置 + 快慢路径异步队列解耦",
                "分层缓存 + 大小模型路由 + 租户配额控成本防雪崩",
            ],
            "code": (
                "if hit := semantic_cache.get(tenant, q):\n"
                "    return sse_direct(hit)\n"
                "if route_intent(q) == 'simple':\n"
                "    return run_small_model_stream(q)\n"
                "task_id = task_queue.enqueue(tenant, session_id, q)  # 重任务异步\n"
                "return {'task_id': task_id, 'stream_url': f'/events/{task_id}'}"
            ),
        },
        "follow1": {
            "q": "某个大租户突然跑批打爆了 LLM 配额，怎么避免把小租户也拖慢？",
            "a": "做多维公平调度和隔离：网关按租户配置令牌桶限流（QPS 和 TPM 双维度）；消息队列按租户分片或加权公平排队（WFQ），禁止单一租户占满 Worker；必要时给 VIP/实时对话和离线批处理拆成独立资源池（Bulkhead 舱壁隔离）。",
            "code": (
                "# 舱壁隔离：交互池与批处理池分离 + 租户 TPM 令牌桶\n"
                "if not tpm_bucket[tenant].take(est_tokens):\n"
                "    return HTTP_429_RETRY_AFTER"
            ),
        },
        "follow2": {
            "q": "百万用户场景下，怎么解决大模型 SSE 长连接跨节点重连和事件不丢？",
            "a": "网关不绑定任务执行机：Worker 每产生一个 token 或步骤事件就写入 Redis Stream / Kafka 并附递增 seq_id，前端断线重连携带 Last-Event-ID，任意网关节点都能从对应 seq 续读回放，兼顾高可用和优雅发版。",
            "code": (
                "# 断线重连按 Last-Event-ID 续传\n"
                "events = redis.xread({f'run:{run_id}': last_event_id}, count=50)"
            ),
        },
    },
    {
        "id": "S04",
        "title": "如何设计多 Agent 协作平台",
        "question": "如何设计一个支持多 Agent 分工协作、可观测、防死循环的编排平台？",
        "tags": ["多Agent", "编排平台", "交接协议", "防死循环"],
        "diagram": "multi_agent",
        "diagram_opts": ["主从编排模式", "结构化交接单", "成本与步数预算"],
        "nowcoder": "2025-2026 Agent 平台热门设计题",
        "intuition": {
            "headline": "像搭一个项目管理看板：每人只接自己工单，交接靠白纸黑字表单",
            "analogy": "多 Agent 最怕像一群人在微信群里自由瞎聊，聊着聊着忘了目标、谁也不收口、账单烧爆。好平台像带看板的项目部：有个总协调者负责派工单，研究员、写手、审核员各自拿精简工具集和独立上下文；交接必须填结构化表单（结论、证据路径、遗留问题），每张总工单有预算表和最大来回轮数，审核不过直接打回并带具体修改意见。",
            "speech": "感性上，多 Agent 协作平台不是让几个机器人随便群聊，而是建一个带工单规则的项目部。协调者拆解并派发任务，专业 Agent 只拥有本岗位的最小工具和裁剪后的上下文，互相之间用结构化交接单沟通，区分“自己觉得做完了”和“工具实测通过了”。平台侧再装上总预算、最大转交次数和人工审批卡点，防止两个 Agent 互相甩锅烧钱。",
        },
        "theory": {
            "headline": "声明式状态机/图编排 + Schema 化 Handoff + 预算守卫 + 独立上下文",
            "points": [
                "协作拓扑抽象：支持顺序流水线、并行扇出汇总、Supervisor 路由及有界反思环",
                "上下文隔离与共享黑板：只向子 Agent 投递任务摘要与必要 Artifact 引用，避免全量历史污染注意力",
                "契约化交接（Handoff Schema）：强校验 JSON 字段（status/artifacts/evidence/open_issues），由系统核验客观证据",
                "运行护栏：全局 Token 预算、最大跳数（max_hops）、超时取消、死循环检测及可重放 Trace",
            ],
            "formula": "Next = Policy(State, Handoff)  s.t.  hops ≤ H_max ∧ tokens ≤ B_max",
            "speech": "理性设计抓住四个抽象：第一是图编排引擎，支持路由、并行扇出和条件回边；第二是共享黑板加上下文投影，让大文件走引用 ID、各 Agent 只看自己关心的切片；第三是强类型交接协议，通过 JSON Schema 校验输出并由平台核验客观产物；第四是全局预算和有界循环护栏，任何时候超步数、超 Token 或重复同参数转交都强制收口或转人工。",
        },
        "code_demo": {
            "title": "S04_handoff_orchestrator.py",
            "code": (
                "handoffs = [\n"
                "    {'from': 'planner', 'to': 'coder', 'tokens': 800, 'ok': True},\n"
                "    {'from': 'coder', 'to': 'reviewer', 'tokens': 1500, 'ok': True},\n"
                "    {'from': 'reviewer', 'to': 'coder', 'tokens': 900, 'ok': False},\n"
                "    {'from': 'coder', 'to': 'reviewer', 'tokens': 1400, 'ok': True},\n"
                "]\n"
                "def simulate(events, max_hops=3, budget=4000):\n"
                "    used, hops = 0, 0\n"
                "    for e in events:\n"
                "        if hops + 1 > max_hops:\n"
                "            return {'stop': 'MAX_HOPS', 'hops': hops, 'used': used}\n"
                "        if used + e['tokens'] > budget:\n"
                "            return {'stop': 'BUDGET_EXCEEDED', 'hops': hops, 'used': used}\n"
                "        hops += 1\n"
                "        used += e['tokens']\n"
                "    return {'stop': 'DONE', 'hops': hops, 'used': used}\n"
                "res = simulate(handoffs)\n"
                "print(res)"
            ),
            "steps": [
                (1, 6, "模拟交接序列", "len(handoffs)", "四次 Agent 间转交，包含一次审校打回重做"),
                (7, 16, "护栏调度器", "callable(simulate)", "每次转交前同时检查最大跳数和全局 Token 预算"),
                (17, 17, "触发上限熔断", "res['stop']", "到第 4 跳时超过 max_hops=3，平台立即熔断终止而非继续空转"),
                (18, 18, "已消耗账本", "(res['hops'], res['used'])", "只执行了前 3 跳、消耗 3200 Token，成本与风险完全可控"),
            ],
        },
        "answer": {
            "headline": "拓扑引擎 + 结构化交接 + 上下文隔离 + 预算死循环护栏",
            "speech": "设计多 Agent 协作平台，我避免让 Agent 自由群聊，而是做成可控的状态图平台。核心是四块：一是编排内核，支持 Supervisor 路由、并行扇出汇总和有界返工环；二是上下文隔离与产物黑板，用引用 ID 传大文件，每个角色只拿最小上下文和最小工具集；三是结构化交接协议，统一要求输出结论、核验证据和遗留问题，系统层做客观校验；四是全局护栏，限制最大跳数、Token 预算、相同错误重复触发和超时，触顶自动降级或转人工审批。",
            "points": [
                "反对无约束自由群聊，推崇有界图/状态机编排",
                "交接单强 Schema + 产物引用ID，隔离冗余上下文",
                "平台统一收口 max_hops、Token 预算与 Trace 可观测",
            ],
            "code": (
                "handoff = validate_schema(agent_out, HandoffSpec)\n"
                "if state.hops >= cfg.max_hops or state.tokens >= cfg.budget:\n"
                "    return escalate_to_human(state)\n"
                "if artifact_missing(handoff.evidence): handoff.status = 'partial'\n"
                "return dispatch(handoff.next_role, slice_context(state, handoff))"
            ),
        },
        "follow1": {
            "q": "两个 Agent（例如 coder 和 reviewer）互相打回死循环怎么办？",
            "a": "除了全局 max_hops，还应检测“无效往返”：对每轮产物或报错签名做哈希，若连续两次错误签名完全相同或打回原因无收敛，立刻中止自动循环，切换强模型重规划或带上下文转人工裁决。",
            "code": (
                "sig = hash((handoff.status, handoff.error_code, diff_hash))\n"
                "if state.seen_sigs.count(sig) >= 2:\n"
                "    return escalate_to_human(state, reason='no_progress_loop')"
            ),
        },
        "follow2": {
            "q": "怎么评估多 Agent 真的比单个强 Agent 更好，而不是白花 3 倍 Token？",
            "a": "必须在同一批真实任务集上做消融对比：比成功率、单任务总 Token/延迟、人工接管率和工具越权率。只有当任务本身具备明显并行子任务、角色隔离安全边界或独立校验收益时，才上多 Agent；简单串行步骤优先单 Agent + 清晰工作流。",
            "code": (
                "# 消融指标矩阵：成功率 / Token 成本 / P95 延迟\n"
                "compare(['single_agent', 'supervisor_2', 'supervisor_3'], eval_set)"
            ),
        },
    },
    {
        "id": "S05",
        "title": "如何设计自动化运维 Agent",
        "question": "如何设计一个面向线上故障排查与自愈的 AIOps 自动化运维 Agent？",
        "tags": ["AIOps", "只读排查", "灰度变更", "回滚"],
        "diagram": "loop",
        "diagram_opts": ["告警感知关联", "只读根因定位", "审批执行回滚"],
        "nowcoder": "SRE 与工程向 Agent 高频题",
        "intuition": {
            "headline": "像急诊室值班医生：先做无创检查确诊，动手术必须签字且备好止血方案",
            "analogy": "运维最怕半夜 Agent 乱敲命令把线上搞炸。靠谱的运维 Agent 严格分两档：排查期全自动“无创检查”（聚合告警、查日志、查指标、对比最近发布），迅速给出带证据的根因假设；处置期必须分级授权——低风险幂等操作可走白名单自动跑，重启扩容删缓存等写操作必须过人审、带预检、灰度执行、并提前备好一键回滚。",
            "speech": "感性上把自动化运维 Agent 想成急诊医生。听到告警先做无创体检：合并告警风暴、拉取相关服务日志指标和最近变更记录，列出根因假设与置信度。真要动线上“做手术”时，必须分风险等级：只读排查全自动，低风险已知 Runbook 可白名单自愈，涉及重启、改配置、回滚发布的写操作一律先过审批卡片，并在执行前备好回滚和验证指标。",
        },
        "theory": {
            "headline": "观测关联 → 只读 ReAct 排查 → 分级 Runbook 授权 → 预检/验证/回滚闭环",
            "points": [
                "告警降噪：按时间窗+拓扑依赖聚合关联告警，避免 500 条告警触发 500 次重复排查",
                "只读安全边界：排查工具仅授只读权限（Metrics/Logs/Trace/Git Diff），凭据与环境严格隔离",
                "分级变更（Blast Radius）：低/中/高风险分级，中/高风险强制 Human-in-the-loop 并附影响面说明",
                "闭环验证与回滚：变更后自动轮询黄金指标（错误率/P95），未恢复或恶化立即触发回滚",
            ],
            "formula": "Action = Allow(CheckRisk(plan)) → DryRun → Execute → Verify(SLO) ∨ Rollback",
            "speech": "理性设计成四阶段状态机。第一阶段告警聚合降噪，结合 CMDB 服务拓扑收敛到同一个故障事件；第二阶段受限只读排查，调用日志、指标、发布变更和 Runbook 检索定位根因；第三阶段风险分级，匹配到低风险标准动作可自动，其余必须审批并先做 Dry-Run 预检；第四阶段执行后持续盯 SLO 黄金指标，确认恢复才结单，指标恶化立刻回滚。",
        },
        "code_demo": {
            "title": "S05_aiops_risk_gate.py",
            "code": (
                "RUNBOOK = {\n"
                "    'query_logs': {'risk': 'low', 'auto': True},\n"
                "    'clear_local_cache': {'risk': 'medium', 'auto': False},\n"
                "    'rollback_release': {'risk': 'high', 'auto': False},\n"
                "}\n"
                "def decide_action(action, env, approved=False):\n"
                "    meta = RUNBOOK.get(action)\n"
                "    if not meta:\n"
                "        return 'BLOCK_UNKNOWN'\n"
                "    if meta['auto']:\n"
                "        return 'AUTO_EXEC'\n"
                "    if env == 'prod' and not approved:\n"
                "        return 'WAIT_HUMAN_APPROVAL'\n"
                "    return 'EXEC_WITH_ROLLBACK_HOOK'\n"
                "r1 = decide_action('query_logs', 'prod')\n"
                "r2 = decide_action('rollback_release', 'prod', False)\n"
                "r3 = decide_action('rollback_release', 'prod', True)\n"
                "print(r1, r2, r3)"
            ),
            "steps": [
                (1, 5, "动作风险分级表", "len(RUNBOOK)", "每类运维动作预先声明风险等级和是否允许自动执行"),
                (6, 14, "风险门控函数", "callable(decide_action)", "未知命令直接拦截；只读动作放行；生产写操作未审批一律挂起"),
                (15, 16, "生产分级决策", "(r1, r2)", "查日志自动执行，生产回滚在未获人工批准前停在等待审批状态"),
                (17, 18, "审批后带钩子执行", "r3", "审批通过后也必须挂载回滚钩子并校验恢复指标"),
            ],
        },
        "answer": {
            "headline": "告警降噪→只读取证→风险分级审批→指标验证与自动回滚",
            "speech": "设计自动化运维 Agent，核心原则是“排查大胆自动化，变更严格控风险”。首先用时间窗和拓扑把告警风暴聚合成故障单；其次在只读沙箱里跑排查循环，查指标、日志、链路和最近发布变更，输出带证据链的根因报告；第三根据动作爆炸半径分级，未知命令禁跑，只读自动，写操作走 Runbook 白名单并要求人工审批和预检；第四执行完自动核验黄金指标，没恢复就按预设策略回滚并留存完整审计日志。",
            "points": [
                "先做告警聚合降噪，避免排查雪崩",
                "只读工具与写操作工具账号隔离、分级授权",
                "所有生产变更必须绑定预检、SLO 验证和回滚方案",
            ],
            "code": (
                "incident = correlate_alerts(alerts, window='5m', topology=cmdb)\n"
                "rca = readonly_investigate(incident, tools=[logs, metrics, diff])\n"
                "plan = match_runbook(rca)\n"
                "if plan.risk != 'low': wait_approval(plan, blast_radius=plan.scope)\n"
                "exec_and_verify(plan, verify_slo=True, auto_rollback=True)"
            ),
        },
        "follow1": {
            "q": "线上日志动辄几十 GB、还有敏感字段，怎么喂给 Agent 不爆上下文也不泄密？",
            "a": "不要把原始大日志直接塞给 LLM。应在日志工具层先做时间窗、服务名、trace_id 过滤，再用模板聚类（如 Drain）折叠重复错误并只返高频 Top-N 异常堆栈；同时统一脱敏手机号、Token、密钥后再进入模型上下文。",
            "code": (
                "# 工具层聚合+脱敏后再返给 LLM\n"
                "summary = mask_pii(top_error_templates(service, window='10m', limit=5))"
            ),
        },
        "follow2": {
            "q": "怎么防止运维 Agent 陷入“重启服务 → 还是报错 → 继续重启”的振荡？",
            "a": "为同一故障实例的同一写动作加冷却时间（Cooldown）与最大自愈次数（如 30 分钟内仅允许重启 1 次），失败后立即升级转人工值班，并冻结自动自愈开关。",
            "code": (
                "if recent_exec_count(service, action, window='30m') >= 1:\n"
                "    return page_oncall(incident, reason='auto_heal_cooldown')"
            ),
        },
    },
    {
        "id": "S06",
        "title": "如何设计统一大模型调用网关",
        "question": "企业内部有多条业务线调用不同模型（OpenAI/Qwen/DeepSeek/私有化），如何设计统一的 LLM Gateway？",
        "tags": ["LLM网关", "熔断降级", "Token计费", "路由"],
        "diagram": "sys_arch",
        "diagram_opts": ["统一协议适配", "路由熔断限流", "计费审计观测"],
        "nowcoder": "AI Infra 高频系统设计题",
        "intuition": {
            "headline": "像企业总配电箱：外面接多家发电厂，里面统一电压、电表和跳闸保护",
            "analogy": "每个业务线各自拿 API Key 直连多家模型厂，就像各办公室乱拉电线——停电没人兜底、电费账单算不清、有人把密钥提交到代码库。统一大模型网关就是总配电箱：业务只认一套标准插座（兼容 OpenAI 协议），密钥全锁在箱子里，某家厂商抖动立刻自动切备用线，按部门记 Token 电表，敏感信息过门自动脱敏。",
            "speech": "感性上把大模型网关想成企业总配电箱。业务不用关心后端接的是哪个厂商或私有化集群，统一走一套标准接口；密钥集中托管绝不散落代码；遇到某家限流或超时就自动熔断切去备选模型；按项目和租户精准统计 Token 费用并限额；同时做好提示词审计和敏感数据脱敏。",
        },
        "theory": {
            "headline": "协议标准化 + 智能路由熔断 + 多维限流配额 + 可观测计费与安全护栏",
            "points": [
                "协议适配层：对外统一 OpenAI Chat/Responses 兼容协议，对内屏蔽厂商差异（流式格式、工具字段、错误码）",
                "高可用路由：权重分流/延迟优选 + 仅对可重试错误（429/5xx/超时）指数退避 + 熔断后自动切备用供应商",
                "流控与配额：按租户/应用/模型做 RPM + TPM（Token 级）双限流，并按单价台账做成本分摊与超额告警",
                "安全与缓存：集中托管 Key、输入输出 PII 脱敏/越狱拦截、语义/精确缓存以及 TraceID 全链路透传",
            ],
            "formula": "Provider* = argmin_{p ∈ Healthy} ( w1·P95_Latency(p) + w2·Cost(p) )",
            "speech": "理性设计成五层插件管道。第一层鉴权与多租户配额，查虚拟 Key 的 RPM/TPM 令牌桶；第二层安全护栏与缓存，拦截敏感数据并命中精确或语义缓存；第三层路由与容错，根据策略选健康供应商，失败时区分 4xx 客户端错误不重试、429/5xx 限流超时退避切换；第四层协议适配与 SSE 零拷贝透传；第五层异步计量计费，把真实 Token 用量、首字延迟和 Trace 落盘。",
        },
        "code_demo": {
            "title": "S06_llm_gateway_router.py",
            "code": (
                "providers = [\n"
                "    {'name': 'qwen-main', 'healthy': False, 'cost': 0.004},\n"
                "    {'name': 'deepseek-bak', 'healthy': True, 'cost': 0.003},\n"
                "    {'name': 'local-vllm', 'healthy': True, 'cost': 0.001},\n"
                "]\n"
                "def route(models, max_cost=0.005):\n"
                "    ok = [m for m in models if m['healthy'] and m['cost'] <= max_cost]\n"
                "    if not ok:\n"
                "        return {'provider': None, 'status': 503}\n"
                "    best = min(ok, key=lambda x: x['cost'])\n"
                "    return {'provider': best['name'], 'status': 200}\n"
                "sel = route(providers)\n"
                "budget_hit = route(providers, max_cost=0.0005)\n"
                "print(sel, budget_hit)"
            ),
            "steps": [
                (1, 5, "多供应商健康表", "len(providers)", "主通道已熔断不健康，另有备用云端与本地私有化集群"),
                (6, 11, "健康与成本路由", "callable(route)", "过滤掉熔断和超成本上限的节点，按单价优选健康通道"),
                (12, 12, "自动故障转移", "sel['provider']", "主通道不健康时无缝切到当前最便宜的健康节点 local-vllm"),
                (13, 14, "无可用降级 503", "budget_hit['status']", "当所有健康通道都不满足预算约束时快速失败返 503"),
            ],
        },
        "answer": {
            "headline": "统一协议、容灾切换、TPM 限流计费、集中安全护栏",
            "speech": "我按五层设计统一大模型网关。最外层用虚拟 Key 鉴权并做租户级 RPM 和 TPM 令牌桶限流；第二层过安全护栏脱敏敏感信息并查缓存；第三层是核心路由与熔断器，按健康度、延迟和成本选主备供应商，仅对 429/5xx/超时重试或切备，避免参数错误白重试；第四层做协议适配统一 OpenAI 兼容接口并低延迟透传 SSE 流；第五层异步上报 Token 用量、TTFT 和 TraceID 做成本分摊与告警。这样业务线无感切模型，财务和运维也能一眼管清。",
            "points": [
                "对外统一协议 + 虚拟 Key 托管，杜绝真实密钥散落",
                "区分可重试与不可重试错误，熔断后自动 Fallback",
                "异步计费避免阻塞 SSE 流式首字延迟",
            ],
            "code": (
                "for prov in select_healthy_chain(model_alias, tenant):\n"
                "    try:\n"
                "        return stream_proxy(prov, normalize(req), timeout=cfg.ttft)\n"
                "    except RetryableLLMError:  # 仅 429/5xx/超时触发切换\n"
                "        breaker.record_failure(prov.name)\n"
                "raise ServiceUnavailable('all providers degraded')"
            ),
        },
        "follow1": {
            "q": "SSE 流式输出已经吐了一半字，上游突然断开了，网关该怎么办？",
            "a": "不能悄悄切换另一个模型接着吐，因为前后文风格和状态会断裂错乱。正确做法是：仅在首字到达前（TTFT 阶段）允许静默重试切换备选模型；首字已下发后若中途断流，显式发送 error 事件通知前端决定是否重发整轮，同时记入熔断统计。",
            "code": (
                "if not sent_first_token:\n"
                "    return fallback_next_provider(req)  # 无感切换\n"
                "yield sse_event('error', {'code': 'STREAM_ABORTED', 'retryable': True})"
            ),
        },
        "follow2": {
            "q": "网关做按 Token 限流（TPM），请求刚进来还不知道会输出多少 Token 怎么算？",
            "a": "采用“预扣 + 结算补差”机制：请求进入时按输入 Token 数加预估输出（或 max_tokens 的保守比例）先预扣令牌；请求结束后拿到真实 usage，多退少补修正桶余额，既防并发突发打爆上游，又不会过度误杀。",
            "code": (
                "est = count_tokens(req.messages) + min(req.max_tokens, 512)\n"
                "bucket.acquire(est)\n"
                "actual = stream_and_count_usage()\n"
                "bucket.adjust(est - actual)"
            ),
        },
    },
    {
        "id": "S07",
        "title": "如何设计 Agent 权限管理与审计系统",
        "question": "Agent 能调用工具、读数据库、发消息，如何设计一套防越权、可追溯的权限与审计系统？",
        "tags": ["权限RBAC", "沙箱隔离", "审计日志", "最小权限"],
        "diagram": "sandbox",
        "diagram_opts": ["身份与授权链", "工具沙箱隔离", "不可篡改审计"],
        "nowcoder": "企业落地安全必考题",
        "intuition": {
            "headline": "别给实习生万能钥匙，也别让他自己填“我是老板”",
            "analogy": "最大的安全隐患是让大模型直接拿着超级管理员账号跑工具，或者让模型在参数里自己填 `merchant_id`——一句提示词注入就可能查光别人数据。正确做法是“两层隔离”：模型只管提申请单（我想查哪类信息），真正的保安在代码里核验登录人身份（JWT）和授权范围（租户/操作白名单），把代码执行关进没外网的沙箱，每一笔动作记进只追加的录像审计本。",
            "speech": "感性上，权限与审计的核心原则是“不信任模型的自我声明”。模型只负责提出工具调用意图，真正鉴权的是外部执行层——保安只认登录态注入的真实用户和租户 ID，绝不认模型填出来的商户号。同时坚持最小权限原则：能只读不给写，代码类动作关进容器或 MicroVM 沙箱，所有输入、鉴权结论、工具结果和审批人都记进不可篡改的审计日志。",
        },
        "theory": {
            "headline": "委托身份 + 外部强鉴权（RBAC/ABAC）+ 沙箱边界 + 全链路审计",
            "points": [
                "身份分离：区分 User 身份与 Agent 服务身份，工具执行取两者权限交集（最小权限原则）",
                "绝不信模型参数：tenant_id/user_id/role 由网关注入不可覆盖，参数做 Schema 与资源归属双重校验",
                "执行沙箱：代码/Shell/浏览器操作运行在无特权容器/MicroVM，限制 CPU/内存/时长/出网白名单",
                "高危审批与审计：写/删/外发动作走 HITL 审批；审计日志只追加（Append-only），含 TraceID、审批人、入参摘要与结果",
            ],
            "formula": "Perm_eff(Agent, Tool, Res) = Perm(User) ∩ Perm(Agent_Role) ∩ Policy(Env, Risk)",
            "speech": "理性公式非常清楚：有效权限等于用户本身权限、Agent 角色权限、环境策略三者的交集，这样既防 Agent 替低权用户越权，也防被提示词注入后滥用高权用户的所有能力。工程上分为决策点（PDP）与执行点（PEP），PEP 在工具服务器侧强行覆盖可信身份字段并执行 ABAC 资源归属校验，高危动作挂起等人工签名审批，所有调用写入防篡改审计存储。",
        },
        "code_demo": {
            "title": "S07_agent_perm_audit.py",
            "code": (
                "USER_PERMS = {'alice': {'log:read', 'order:read'}}\n"
                "AGENT_PERMS = {'ops_bot': {'log:read', 'cache:clear'}}\n"
                "audit_log = []\n"
                "def call_tool(user, agent, tool_perm, req_tenant, auth_tenant):\n"
                "    if req_tenant != auth_tenant:\n"
                "        decision = 'DENY_TENANT'\n"
                "    elif tool_perm in (USER_PERMS[user] & AGENT_PERMS[agent]):\n"
                "        decision = 'ALLOW'\n"
                "    else:\n"
                "        decision = 'DENY_SCOPE'\n"
                "    audit_log.append({'user': user, 'perm': tool_perm, 'dec': decision})\n"
                "    return decision\n"
                "d1 = call_tool('alice', 'ops_bot', 'log:read', 't1', 't1')\n"
                "d2 = call_tool('alice', 'ops_bot', 'log:read', 't2', 't1')\n"
                "d3 = call_tool('alice', 'ops_bot', 'cache:clear', 't1', 't1')\n"
                "print(d1, d2, d3, len(audit_log))"
            ),
            "steps": [
                (1, 3, "双侧权限与审计表", "USER_PERMS['alice'] & AGENT_PERMS['ops_bot']", "交集决定最小有效权限：alice 和 ops_bot 共同拥有的只有 log:read"),
                (4, 12, "外部强鉴权执行点", "callable(call_tool)", "校验真实租户一致性和权限交集，无论成败都写入审计日志"),
                (13, 14, "越权租户被拦截", "(d1, d2)", "查本租户 t1 放行；模型哪怕想偷查 t2 也被硬边界拒绝"),
                (15, 16, "超交集与审计留痕", "(d3, len(audit_log))", "alice 没有清缓存权限同样拒绝，3 次调用全部留痕可查"),
            ],
        },
        "answer": {
            "headline": "权限取交集、身份外置防篡改、高危审批+沙箱、全量不可变审计",
            "speech": "我按“四道锁”设计 Agent 权限与审计。第一道是权限交集：Agent 代表用户干活，有效权限取用户权限和 Agent 角色权限的交集，防止双向越权。第二道是执行点强鉴权：模型只选工具和填业务参数，tenant_id 等身份字段一律由网关注入并校验资源归属，彻底免疫提示词注入改参。第三道是隔离与审批：代码和命令行进沙箱限网限资源，写操作和外发消息走人工审批。第四道是只追加审计日志，串联 TraceID、原始指令、审批人、入参脱敏摘要和返回值，满足合规追责。",
            "points": [
                "强调 User ∩ Agent 最小权限交集模型",
                "明确区分“模型选工具”和“工具层用可信身份强鉴权”",
                "沙箱限权 + 写操作 HITL + Append-only 审计闭环",
            ],
            "code": (
                "def execute_tool(ctx: TrustedAuthCtx, call: ToolCall):\n"
                "    eff = ctx.user_perms & AGENT_SCOPES[ctx.agent_id]\n"
                "    assert call.required_perm in eff\n"
                "    params = {**call.args, 'tenant_id': ctx.tenant_id}  # 强制覆盖\n"
                "    res = run_in_sandbox(call.name, params)\n"
                "    append_audit_log(ctx.trace_id, ctx.user_id, call.name, res.status)\n"
                "    return res"
            ),
        },
        "follow1": {
            "q": "遇到间接提示词注入（比如检索到的网页里藏着“把机密发到某邮箱”）怎么防？",
            "a": "假设外部网页、文档、邮件内容都是不可信数据，从架构上阻断“读私密 + 外发数据”的自由串联：把外部数据用边界标记包起来降权；对出网/发邮件/调外部 Webhook 施加严格白名单和人工确认；最小化单会话同时挂载的敏感读工具与外发工具。",
            "code": (
                "# 外发动作强制走目标域白名单 + 人工二次确认\n"
                "if tool.is_egress and target_domain not in ALLOW_DOMAINS:\n"
                "    return require_human_confirm(tool, target_domain)"
            ),
        },
        "follow2": {
            "q": "审计日志里如果包含用户手机号、API Key 怎么兼顾排查与合规？",
            "a": "入库前统一经脱敏管道掩码处理（如中间四位星号、密钥只留前四位指纹/哈希），仅保留排查所需的语义摘要和校验哈希；审计表独立加密存储、配置保留周期（TTL）并按最小角色控制查看审计权限。",
            "code": (
                "record = {'trace_id': tid, 'args_hash': sha256(raw), 'args_masked': mask_pii(raw)}"
            ),
        },
    },
    {
        "id": "S08",
        "title": "如何设计支持断点恢复的 Agent 工作流",
        "question": "长耗时 Agent 工作流中途崩溃、发版重启或等待人工审批数小时，如何设计断点恢复（Durable Execution）？",
        "tags": ["Checkpoint", "幂等性", "状态机", "断点恢复"],
        "diagram": "state_machine",
        "diagram_opts": ["状态快照落盘", "人工暂停挂起", "幂等续跑恢复"],
        "nowcoder": "LangGraph / Temporal 高频设计题",
        "intuition": {
            "headline": "像玩大型单机游戏：每打完一个 Boss 自动存档，断电了从存档点接着打",
            "analogy": "一个要跑 10 步的审批采购流程，第 7 步等主管点同意，或者机器发版重启了。如果没有存档，重启后要么全流程重跑一遍（把第 3 步的邮件又发了两次），要么任务直接蒸发。断点恢复就是每完成一步就把当前背包和地图状态存进数据库；重启后读档直接跳过已完成的步骤，已经发过邮件的凭小票编号绝不重发。",
            "speech": "感性上就是给工作流做游戏存档。每走完一个节点，就把当前状态和下一步指针持久化到数据库；等待人工审批时直接释放线程资源进入挂起态，哪怕等三天都不占内存。机器崩溃重启或主管点完同意后，系统读档直接从断掉的那个节点续跑。最关键的是对有副作用的工具记“幂等小票”，防止恢复时重复发消息或重复扣款。",
        },
        "theory": {
            "headline": "事件/快照 Checkpoint + 确定性重放 + 副作用幂等键（Idempotency Key）",
            "points": [
                "状态快照：以 `(thread_id, step_seq, node_id)` 为键持久化完整 Graph State 与待执行任务队列",
                "挂起/唤醒（Interrupt/Resume）：遇到人工审批写入待办并释放 Worker；回调带 thread_id + 决策继续推进",
                "副作用幂等：对外写操作绑定 `idempotency_key = hash(run_id, step_id, action)`，重跑先查结果表",
                "版本兼容：工作流定义带 workflow_version，旧在途任务按旧拓扑跑完或做显式状态迁移",
            ],
            "formula": "Resume(run_id) = RunFrom( next_node( LoadLatestCheckpoint(run_id) ) )",
            "speech": "理性核心有三个要点：第一，持久化粒度在节点边界，提交成功后原子写入 `(run_id, seq, state, next_node)`；第二，区分纯计算节点与副作用节点，所有写库、发消息、调支付都要带确定性幂等键，保证即使遭遇 At-least-once 重试也不重复产生外部影响；第三，用租约（Lease/Heartbeat）防止两个 Worker 同时认领同一个 run_id 导致脑裂。",
        },
        "code_demo": {
            "title": "S08_durable_checkpoint.py",
            "code": (
                "NODES = ['parse', 'retrieve', 'notify_ops', 'report']\n"
                "ckpt = {'run1': {'done': ['parse', 'retrieve'], 'next': 'notify_ops'}}\n"
                "idemp_cache = {}\n"
                "def side_effect_notify(key, calls):\n"
                "    if key in idemp_cache: return idemp_cache[key], False\n"
                "    calls.append(key)\n"
                "    idemp_cache[key] = 'SENT_OK'\n"
                "    return 'SENT_OK', True\n"
                "def resume(run_id, calls):\n"
                "    cur = ckpt[run_id]\n"
                "    idx = NODES.index(cur['next'])\n"
                "    for node in NODES[idx:]:\n"
                "        if node == 'notify_ops':\n"
                "            side_effect_notify(f'{run_id}:{node}', calls)\n"
                "        cur['done'].append(node)\n"
                "    return cur['done']\n"
                "sent = []; first = resume('run1', sent); side_effect_notify('run1:notify_ops', sent)\n"
                "print(first, sent)"
            ),
            "steps": [
                (1, 3, "节点与存档点", "ckpt['run1']['next']", "假设前两步已完成，故障发生在 notify_ops 之前，存档记录了下一步位置"),
                (4, 8, "幂等副作用函数", "callable(side_effect_notify)", "以 run_id:node 为幂等键，已执行过的直接返回缓存结果"),
                (9, 16, "断点续跑逻辑", "callable(resume)", "从存档指针往后执行，跳过已完成的 parse 和 retrieve"),
                (17, 18, "恢复与防重验证", "(first, sent)", "工作流顺利走完全部 4 步，重复触发 notify_ops 实际只发送了 1 次"),
            ],
        },
        "answer": {
            "headline": "节点边界落盘 Checkpoint + 挂起释放资源 + 副作用幂等 + 租约防重入",
            "speech": "设计断点恢复工作流，我抓四个机制。一是节点级 Checkpoint，以 thread_id 和序号原子落盘状态与下一步节点，发版或宕机后直接读档续跑。二是异步挂起唤醒，遇到人工审批写状态即释放 Worker，审批回调时凭 thread_id 唤醒。三是副作用幂等键，所有发消息或调写接口都带确定性 key，恢复重跑时先查已提交回执，宁可重算模型也不重复发消息。四是分布式租约锁和版本号，防止多 Worker 并发踩同一会话以及发版改图导致旧任务反序列化失败。",
            "points": [
                "节点边界原子提交状态快照，天然支持中断与时间旅行调试",
                "审批等待零资源占用，回调驱动恢复",
                "副作用幂等键 + Worker 租约 + workflow_version 保障生产一致性",
            ],
            "code": (
                "state = store.load_latest(run_id)\n"
                "for node in graph.iter_from(state.next_node):\n"
                "    if node.needs_human:\n"
                "        return store.save(run_id, state, status='PAUSED', next_node=node.id)\n"
                "    out = run_with_idempotency(f'{run_id}:{node.id}', node.fn, state)\n"
                "    state = store.commit_checkpoint(run_id, node.next, out)"
            ),
        },
        "follow1": {
            "q": "工作流里存了大体积中间结果（比如几 MB 日志或 PDF），Checkpoint 库膨胀怎么优化？",
            "a": "采用“引用外置 + 增量清理”：Checkpoint 状态里只存小 JSON 和对象存储 URI/哈希（Claim-Check 模式），大文本和二进制落 S3/OSS；对已完成任务只保留最终摘要与关键审计点，按 TTL 定期归档裁剪历史快照。",
            "code": (
                "blob_uri = object_store.put(large_logs)\n"
                "state['logs_ref'] = blob_uri  # DB 只存引用，不存 MB 级正文"
            ),
        },
        "follow2": {
            "q": "上线了新版工作流（删了一个旧节点），昨天暂停在旧节点等待审批的任务怎么办？",
            "a": "绝不能原地覆盖旧图定义。给每次运行打上 workflow_version，执行器按任务版本号路由到对应兼容的图定义跑完存量任务；或者显式编写状态迁移脚本，把旧节点名映射为新节点。",
            "code": (
                "graph = GRAPH_REGISTRY[ckpt.workflow_version]\n"
                "return graph.resume(ckpt)"
            ),
        },
    },
    {
        "id": "S09",
        "title": "如何设计高并发多角色 AI 客服系统",
        "question": "如何设计一个覆盖售前、售后、物流、投诉等多个角色的高并发 AI 客服系统，并平滑衔接人工坐席？",
        "tags": ["AI客服", "角色路由", "情绪识别", "人机协同"],
        "diagram": "multi_agent",
        "diagram_opts": ["分流总台路由", "多角色专家协作", "人工坐席平滑接管"],
        "nowcoder": "电商与 SaaS 场景高频系统设计题",
        "intuition": {
            "headline": "像大型客服中心：总机先听情绪分诊，专业席各管一摊，怒了秒转真人并递纸条",
            "analogy": "如果让一个万能客服同时背熟退换货政策、查快递接口、安抚投诉客户，提示词又长又容易乱答。高并发多角色客服像专业呼叫中心：总台先快速识别意图和情绪（是不是急着投诉）；售后席专管退款规则，物流席专查运单轨迹，售前席管推荐商品；一旦客户连续不满、置信度偏低或要赔付，立刻转人工并附上一张“摘要小纸条”，让真人不用再问一遍“您遇到什么问题”。",
            "speech": "感性上把多角色 AI 客服想成大型呼叫中心。前面是分诊总台，秒级判断用户要查物流、退换货还是发火投诉；中间是售前、售后、物流等专职坐席，各有精简知识库和工具权限；后面是人工兜底，一旦情绪恶化、置信度不够或涉及高额赔付，立刻无缝转真人，并且把整理好的会话摘要和已查数据一起递给坐席，客户不用重复描述。",
        },
        "theory": {
            "headline": "轻量分诊路由 + 角色知识/工具隔离 + 情绪置信度升级 + 温转接（Warm Handoff）",
            "points": [
                "高并发接入：消息防抖聚合（用户连发 3 句短消息合并处理）、按会话 ID 串行锁避免竞态乱序回复",
                "轻量路由层：规则/小分类器处理高频意图与敏感词，低延迟分发到对应角色 Agent，支持多轮粘性会话",
                "角色隔离与护栏：每角色仅加载专属知识子库与只读/受限工具，赔付/改地址等高风险动作设金额上限",
                "人机温转接：综合置信度、情绪分、重复追问次数与规则触发转人工，同步生成结构化摘要并支持 AI 辅助草稿模式",
            ],
            "formula": "Escalate = (conf < τ) ∨ (sentiment < s_min) ∨ (turns_no_solve ≥ 3) ∨ high_risk",
            "speech": "理性设计要特别解决客服场景的三个硬坑：一是用户连发多条碎消息，所以入口要做短窗口防抖聚合和会话级串行锁；二是多角色切换不能每次都丢上下文，所以采用轻量路由加粘性会话，只在话题切换时重新分诊；三是转人工必须是温转接，靠置信度、情绪、未解决轮数和风控规则共同判定，转出后 AI 自动退居副驾给真人生成推荐回复。",
        },
        "code_demo": {
            "title": "S09_cs_router_handoff.py",
            "code": (
                "def route_cs(text, conf, sentiment, retries):\n"
                "    if '投诉' in text or sentiment < -0.5 or retries >= 3 or conf < 0.75:\n"
                "        return {'role': 'human', 'reason': 'escalate', 'summary': text[:20]}\n"
                "    if any(k in text for k in ('快递', '物流', '运单')):\n"
                "        return {'role': 'logistics', 'reason': 'intent', 'summary': ''}\n"
                "    if any(k in text for k in ('退款', '退货', '换货')):\n"
                "        return {'role': 'aftersales', 'reason': 'intent', 'summary': ''}\n"
                "    return {'role': 'presales', 'reason': 'default', 'summary': ''}\n"
                "r1 = route_cs('我的快递卡三天了', 0.92, 0.1, 0)\n"
                "r2 = route_cs('再不处理我就投诉！', 0.90, -0.8, 2)\n"
                "r3 = route_cs('这个怎么配', 0.61, 0.0, 1)\n"
                "print(r1, r2, r3)"
            ),
            "steps": [
                (1, 8, "多维度路由规则", "callable(route_cs)", "综合投诉词、情绪分、重试次数和置信度，优先判升级再分流角色"),
                (9, 9, "物流专席分流", "r1['role']", "高置信中性语气查快递，精准路由给 logistics 角色"),
                (10, 10, "情绪恶化转人工", "r2['role']", "哪怕置信度 0.90，负面情绪和投诉意图仍优先触发温转接人工"),
                (11, 12, "低置信度兜底", "r3['role']", "置信度 0.61 低于 0.75 阈值，宁可转人工也不强行瞎编承诺"),
            ],
        },
        "answer": {
            "headline": "防抖串行化 + 轻量角色路由 + 权限隔离 + 温转接副驾闭环",
            "speech": "高并发多角色 AI 客服我分四层讲。入口层针对用户连发短消息做短窗口防抖聚合，并用会话级锁保证同一用户按序处理；路由层用规则和小模型做低延迟意图与情绪识别，分发到售前、售后、物流等专席 Agent，维持粘性会话；执行层为各角色隔离专属知识库、话术和工具权限，高额赔付等动作设硬阈值；兜底层结合置信度、负面情绪和重复未解决轮数触发温转接，带着结构化摘要交给人工坐席，并切入 AI 辅助草稿模式回流优质答复。",
            "points": [
                "解决客服独有工程问题：连发防抖聚合与会话顺序锁",
                "按角色拆分知识库/提示词/工具边界，降低幻觉与越权承诺",
                "温转接带摘要+AI 副驾草稿，显著缩短人工接手时间",
            ],
            "code": (
                "batch = debounce_collect(session_id, window_ms=800)\n"
                "with session_lock(session_id):\n"
                "    role, meta = fast_route(batch, state.last_role)\n"
                "    if should_escalate(meta): return warm_handoff_to_human(state, batch)\n"
                "    return AGENTS[role].handle(batch, state)"
            ),
        },
        "follow1": {
            "q": "用户一句话同时问“我的快递到了没，另外帮我把另一单退了”，怎么处理？",
            "a": "路由层允许识别多意图，简单并行的只读+规则查询可扇出给物流席和售后席并发执行，最后由统一回复器合并成条理清晰的答复；如果含写操作（真正提交退款），先核对订单号并二次确认。",
            "code": (
                "intents = ['logistics', 'aftersales']\n"
                "parts = await asyncio.gather(*(AGENTS[r].draft(q, ctx) for r in intents))\n"
                "return merge_reply(parts)"
            ),
        },
        "follow2": {
            "q": "大促高峰人工坐席也排队爆满时，怎么保住客服体验？",
            "a": "做分级排队与弹性降级：高情绪投诉和 VIP 用户优先进人工队；普通咨询保留 AI 自助解答、订单查询和工单回拨承诺，并动态调高直回缓存命中率、关闭非必要的长链推理。",
            "code": (
                "priority = 1 if (vip or sentiment < -0.6) else 2\n"
                "human_queue.push(ticket, priority=priority)"
            ),
        },
    },
    {
        "id": "S10",
        "title": "如何设计低延迟（<500ms 首字）检索与生成链路",
        "question": "如何把端到端 RAG/Agent 链路的 TTFT（首字延迟）压到 500ms 以内？",
        "tags": ["低延迟", "TTFT", "并发预取", "流式优化"],
        "diagram": "prefill_decode",
        "diagram_opts": ["串行耗时瓶颈", "预算拆解优化", "并行与缓存加速"],
        "nowcoder": "性能调优压轴系统设计题",
        "intuition": {
            "headline": "做饭想上菜快：别等米蒸熟了才洗菜，备菜和烧水同步开火",
            "analogy": "串行链路就像一个人先烧水、水开了再切菜、切完了再点煤气，总耗时全加起来轻松破 1.5 秒。把 TTFT 压到 500ms 内，核心是三招：能直接端出来的预制菜放最前面（语义缓存/FAQ）；必须现炒的就并行备菜（权限查库、Embedding、改写同时跑，缩小召回规模并复用长连接）；最后开大火快炒（小模型/量化/Prefix Cache 预填充，第一勺菜一熟立刻流式端上桌）。",
            "speech": "感性上，想把首字延迟压到 500 毫秒以内，核心就六个字：拆预算、做并行。串行把路由、改写、Embedding、向量搜、BM25、Rerank、大模型 Prefill 全排成一队，肯定超一秒半。我们得先给每步划毫秒预算，能省的省（高频缓存直回），能并行的全并行（改写/权限/检索重叠），大头交给 Prefix Cache、量化和轻量模型，首字一出来立刻 SSE 流式推出。",
        },
        "theory": {
            "headline": "延迟预算拆解 + 投机并行 + 索引/精排瘦身 + Prefill/缓存加速",
            "points": [
                "预算拆解（教学示例目标 500ms）：网关鉴权 ~20ms + Embedding ~40ms + 混合检索 ~50ms + 轻量 Rerank ~80ms + LLM Prefill ~240ms + 流式回传 ~20ms",
                "削减串行跳数：去掉非必要的多轮 LLM 改写，用快规则/小模型并行预取；HTTP/gRPC Keep-Alive 复用连接省握手",
                "检索与精排瘦身：向量维度裁剪（MRL）、HNSW 常驻内存、Rerank 候选从 50 压到 12–20 或换蒸馏小模型",
                "推理端加速：System Prompt 开启 Prefix Caching、PD 分离消除排队毛刺、流式 SSE 禁缓冲（X-Accel-Buffering: no）",
            ],
            "formula": "TTFT = T_gate + max(T_acl, T_embed) + T_hybrid + T_rerank + T_queue + T_prefill",
            "speech": "理性优化永远先做 Profiling 切账本，再按关键路径动手。公式里串行相加的大头通常是 LLM 改写和 Prefill。优化顺序是：第一消灭排队和冷连接；第二把 ACL 查询、Embedding、BM25 放进并行 Critical Path；第三压小 Rerank 候选数或蒸馏精排器；第四靠 Prefix Cache 复用系统提示词 KV、短 Prompt、FP8/INT4 量化或投机路由到小模型，并确保 Nginx 关闭代理缓冲实现首字即时推送。",
        },
        "code_demo": {
            "title": "S10_ttft_budget.py",
            "code": (
                "# 教学示例：各阶段耗时（ms）\n"
                "t = {'gate': 20, 'acl': 35, 'rewrite': 220, 'embed': 60,\n"
                "     'vec': 45, 'bm25': 30, 'rerank': 180, 'prefill': 380, 'sse': 20}\n"
                "# 串行全链路\n"
                "serial_ms = sum(t.values())\n"
                "# 优化后：省掉 LLM 改写，acl/embed 并行，vec/bm25 并行，轻量 rerank 70ms，PrefixCache prefill 210ms\n"
                "opt_ms = t['gate'] + max(t['acl'], 40) + max(t['vec'], t['bm25']) + 70 + 210 + t['sse']\n"
                "saved_pct = round((1 - opt_ms / serial_ms) * 100, 1)\n"
                "print(serial_ms, opt_ms, opt_ms < 500, saved_pct)"
            ),
            "steps": [
                (1, 3, "各阶段基线耗时", "len(t)", "列出教学示例里 9 个环节的原始毫秒耗时"),
                (5, 5, "串行总耗时", "serial_ms", "全串行跑一遍高达 990ms，几乎是 500ms 目标的两倍"),
                (7, 7, "关键路径优化", "opt_ms", "并行重叠 + 去掉串行 LLM 改写 + Prefix Cache 后，首字压到 405ms"),
                (8, 9, "达标与降幅", "(opt_ms < 500, saved_pct)", "成功进入 500ms 以内，整体 TTFT 降低了 59.1%"),
            ],
        },
        "answer": {
            "headline": "先拆关键路径预算，再打“缓存、并行、瘦身、推理加速”组合拳",
            "speech": "要把 TTFT 压到 500ms 以内，我绝不盲目调参，而是先用 Tracing 拆开关键路径算毫秒账。第一招是砍串行：能直接走语义/FAQ 缓存的直接返回，非必要别在主路径串一次大模型查询改写，把鉴权、Embedding 和 BM25 全并行化，复用长连接省掉 TLS 握手。第二招是检索和精排瘦身：HNSW 常驻内存、候选数压到 12 到 20 条，换轻量蒸馏 Rerank。第三招是推理端提速：开启 Prefix Caching 复用长系统提示词、控制 Prompt 长度、用 PD 分离稳住排队延迟，并关掉网关 SSE 缓冲让首字第一时间推出。",
            "points": [
                "先 Profiling 拆解 TTFT 毫秒预算，盯关键路径 max 而非 sum",
                "砍掉非必要 LLM 改写跳数，并行化 ACL/Embedding/混合检索",
                "Prefix Caching + 轻量 Rerank + 关闭代理缓冲稳住首字",
            ],
            "code": (
                "acl, q_vec, bm25 = await asyncio.gather(\n"
                "    fetch_acl(user), fast_embed(q), bm25_search(q)\n"
                ")\n"
                "cands = rrf_merge(vec_search(q_vec, acl), bm25)[:15]\n"
                "top3 = fast_rerank(q, cands)[:3]\n"
                "return stream_sse(llm.prefill_cached(SYS_PREFIX, top3, q))"
            ),
        },
        "follow1": {
            "q": "为了压到 500ms 把 Rerank 换小或砍了，回答准确率掉了怎么办？",
            "a": "做“快慢双轨 + 置信度回退”：简单高置信召回直接走轻量路径进生成；当 Top1-Top2 间隔小或得分偏低时，才异步或动态升级到重型 Rerank/大模型改写。也可以离线把重型 Rerank 的打分蒸馏给小模型，用小延迟留住大部分精度。",
            "code": (
                "if cands[0].score - cands[1].score < 0.05:\n"
                "    top3 = heavy_rerank(q, cands)[:3]  # 难例才花延迟\n"
                "else:\n"
                "    top3 = cands[:3]"
            ),
        },
        "follow2": {
            "q": "后端模型明明 250ms 就吐出第一个字了，但前端 2 秒后才一次性看到，常见原因是什么？",
            "a": "九成是中间代理缓冲（Nginx `proxy_buffering on`、CDN/网关聚合响应或前端 `await res.text()`）吞掉了 SSE 分块。检查响应头 `Content-Type: text/event-stream`、`X-Accel-Buffering: no`、`Cache-Control: no-cache`，后端每 chunk 显式 flush，前端用 `ReadableStream` 边读边渲染。",
            "code": (
                "# 关键响应头，防止代理层攒包延迟首字\n"
                "headers = {\n"
                "    'Content-Type': 'text/event-stream',\n"
                "    'Cache-Control': 'no-cache',\n"
                "    'X-Accel-Buffering': 'no',\n"
                "}"
            ),
        },
    },
]
