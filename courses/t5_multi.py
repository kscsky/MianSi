# -*- coding: utf-8 -*-
"""专题 5：多 Agent 协作（8 章：M01–M08）"""

CHAPTERS = [
    {
        "id": "M01",
        "title": "多 Agent 何时收益大于成本",
        "question": "是不是所有复杂业务都要拆成多 Agent？什么时候单 Agent 更好，什么时候才值得上多 Agent？",
        "tags": ["架构选型", "单 vs 多 Agent", "ROI"],
        "diagram": "compare",
        "diagram_opts": ["单 Agent 基线", "多 Agent 拆解", "成本收益拐点"],
        "nowcoder": "系统设计与面试高频开场题",
        "intuition": {
            "headline": "搬一张椅子别组个委员会，只有造房子才需要分木工、水电和监理",
            "analogy": "你一个人五分钟就能写完一封通知邮件，非要拉个五人项目组开会同步、写交接单、互相评审，结果耗时翻五倍还把原话传变味了。多 Agent 真正赚钱的场景，是那些单人根本装不下（上下文塞爆）、一个人全干会串味（既当选手又当裁判）、或者可以同时开工提速（并查 5 个数据源）的重活。",
            "speech": "感性上千万别为了炫技盲目上多 Agent。就像搬一张椅子不需要组个委员会，开会沟通本身就要耗时间和丢信息。每多加一个 Agent，Token 消耗、延迟、排障难度和出错概率都会往上跳。只有当单 Agent 明显顶不住——比如工具太多选晕了、上下文太长互相污染、需要独立审查员找茬，或者多个子任务能真正并行提速时，拆成多 Agent 才划算。",
        },
        "theory": {
            "headline": "多 Agent 本质是用通信开销换取上下文隔离、并行度与角色解耦",
            "points": [
                "隐藏成本：Token 成本常涨 3~10 倍、串行跳数拉高 P99 延迟、交接摘要带来有损信息压缩（Telephone Game）",
                "四个必拆信号：① 可并行扇出提速 ② 强上下文隔离（防历史噪声污染）③ 权限/工具域分离（>20 工具按域切分）④ 异构模型/独立评审（强模型规划+小模型执行）",
                "优先演进路径：Prompt → 单 Agent + 清晰 Tools/Skills → 确定性 Workflow 编排 → 最后才上自治多 Agent",
                "量化门槛：先在离线评测集用单 Agent 测出基线成功率、延迟和单次成本，拆解后必须证明准确率或 P95 收益显著覆盖成本增量",
            ],
            "formula": "Net_Gain = Δ(Accuracy_Value + Latency_Saved) − (C_tokens + C_handoff_loss + C_ops)",
            "speech": "理性评估要算一笔 ROI 账。多 Agent 的代价非常实在：Token 常暴涨几倍，跨 Agent 传摘要必然损失细节，线上出 Bug 也难复现。所以工程上永远先做单 Agent 配好工具做基线，只有满足四个信号之一才拆：第一任务能并行扇出显著降延迟；第二需要隔离长噪声上下文；第三工具数和权限域太杂需要按领域隔开；第四需要异构模型混搭或独立裁判避免自己审自己。如果只是固定三步流程，直接用代码 Workflow 串联，比自治多 Agent 稳得多。",
        },
        "code_demo": {
            "title": "M01_multi_agent_roi.py",
            "code": (
                "def eval_roi(parallel_tasks, single_acc, multi_acc, t_each, handoff_ms=400):\n"
                "    single_lat = parallel_tasks * t_each\n"
                "    multi_lat = t_each + handoff_ms * 2\n"
                "    token_mult = 1.0 + 0.8 * parallel_tasks\n"
                "    acc_gain = round(multi_acc - single_acc, 3)\n"
                "    worth = (multi_lat < single_lat * 0.7) or (acc_gain >= 0.08)\n"
                "    return {'lat_s': (single_lat/1000, multi_lat/1000), 'tok_x': round(token_mult,1), 'worth': worth}\n"
                "simple = eval_roi(1, 0.88, 0.89, 1200)\n"
                "heavy = eval_roi(4, 0.68, 0.86, 1500)\n"
                "print(simple, heavy)"
            ),
            "steps": [
                (1, 7, "ROI 粗算模型", "callable(eval_roi)", "综合对比串行/并行延迟、多 Agent 通信开销、Token 倍率与准确率提升"),
                (8, 8, "简单任务反例", "simple", "只有一个步骤时，拆多 Agent 延迟反增、Token 变 1.8 倍、准确率只涨 1%，不值得"),
                (9, 9, "复杂并行正例", "heavy", "4 个可并行调研任务准确率涨 18%、延迟从 6 秒压到 2.3 秒，收益远大于成本"),
                (10, 10, "结论锚点", "(simple['worth'], heavy['worth'])", "决策铁律是先建单 Agent 基线，只在有显著并行或准确率跃升时才拆分"),
            ],
        },
        "answer": {
            "headline": "先泼冷水谈成本，再给四大必拆信号与“单→流→多”演进路线",
            "speech": "我不会默认上多 Agent，因为它的 Token 成本常翻几倍、交接有损且难排障。我的选型顺序是：先用单 Agent 加好 Schema 和 Skills 跑出基线；如果是确定性流程，直接用代码 Workflow 编排；只有在四个信号至少命中一个时才拆多 Agent：一是任务可并行扇出降延迟，二是长任务需要隔离上下文防污染，三是工具太多或权限域要隔离，四是需要异构模型协作或独立评审员打破自审盲区。并且必须用离线评测集证明收益盖过成本。",
            "points": [
                "先量化代价：Token 倍增、串行延迟、交接失真、运维复杂度",
                "四信号清晰记忆：并行提速 / 上下文隔离 / 权限工具分域 / 独立评审或异构模型",
                "反过度设计：固定 SOP 用 Workflow，别拿自治多 Agent 当万能锤",
            ],
            "code": (
                "# 架构演进决策树（由简到繁）\n"
                "def pick_arch(is_fixed_sop, tools, can_parallel, need_isolation):\n"
                "    if is_fixed_sop: return 'deterministic_workflow'\n"
                "    if tools <= 12 and not can_parallel and not need_isolation:\n"
                "        return 'single_agent'\n"
                "    return 'multi_agent'"
            ),
        },
        "follow1": {
            "q": "多 Agent 最容易被忽略的“信息传丢（Telephone Game）”具体怎么解决？",
            "a": "不要让 Agent 之间只传自由口语总结！核心解法是共享只读引用（Artifact ID / 黑板指针），交接单里放关键结构化字段、原始证据链接和未解风险；下游需要核实细节时直接按 ID 拉取原文，而不是听上游二手转述。",
            "code": (
                "# 差：自由总结易丢数字和条件\n"
                "'合同看着没啥大问题，金额好像挺高'\n"
                "# 好：结构化摘要 + 原文引用指针\n"
                "{'amount': 285000, 'risks': ['违约金30%'], 'evidence_ref': 'doc://c1#p4'}"
            ),
        },
        "follow2": {
            "q": "如果老板觉得“多 Agent 看起来高级”强行要求拆，你怎么在评审会上说服？",
            "a": "用数据说话：拿 30~50 条真实评测集并排跑单 Agent、Workflow 和多 Agent 三组对比，列出成功率、P95 延迟、单次美元成本和失败归因表。同时指出哪些高价值环节确实适合拆（比如独立 Critic 质检），既尊重目标又保住线上稳定性。",
            "code": (
                "# 评审会必备四列对比账本\n"
                "# arch        | pass@1 | p95_s | cost/req | debug_effort\n"
                "# single+code |  0.84  |  3.1  |  $0.012  |  low\n"
                "# multi(4)    |  0.86  |  8.7  |  $0.068  |  high"
            ),
        },
    },
    {
        "id": "M02",
        "title": "Supervisor-Worker 与 Swarm/Router 协作模式",
        "question": "多 Agent 常见的 Supervisor、Swarm、Router 三种拓扑各有什么优缺点，分别适合什么场景？",
        "tags": ["Supervisor", "Swarm", "Router"],
        "diagram": "multi_agent",
        "diagram_opts": ["Router 意图分流", "Supervisor 总控", "Swarm 网状移交"],
        "nowcoder": "多 Agent 架构设计必考",
        "intuition": {
            "headline": "Router 是前台导医台，Supervisor 是项目经理，Swarm 是接力赛跑团队",
            "analogy": "去医院看病：Router 就是一楼导医，听你说“牙疼”直接把你分给口腔科，说完就不管了。Supervisor 像住院部主治医生，开化验单给检验科、拍片单给影像科，所有报告都必须回到他手里汇总再开药。Swarm 则像客服转接接力：导购聊着聊着发现要退款，直接把客户和对话无缝移交给售后专员，自己退场不再绕回前台。",
            "speech": "感性上用三个角色就能彻底记住三种拓扑。Router 是前台导医台，只做一次意图分类把请求派给对应专家，延迟最低。Supervisor 是项目经理，采用星型中心架构，拆任务、派工、汇总结果、决定下一次派谁，全流程可控但中心节点容易成瓶颈。Swarm 是去中心化的接力赛，每个专家手里有移交工具 handoff，觉得该下一位上就顺手把控制权交过去，省掉反复绕回主管的开销，但路径更难预测。",
        },
        "theory": {
            "headline": "按控制流集中度选型：一次性分流 vs 中心编排 vs 动态 Handoff",
            "points": [
                "Router（单跳分流）：轻量分类器/小模型分发至单一专家，延迟与成本最低，但不擅长跨多域联动任务",
                "Supervisor-Worker（星型编排）：Supervisor 维护全局计划、汇总 Worker 输出并把控终止条件，可审计性最强；缺点是上下文集中易膨胀且多一跳延迟",
                "Swarm/Handoff（网状去中心）：节点通过 transfer_to_X 工具直接移交控制权，交互自然少中转；风险是边数 O(N²) 易绕圈漂移",
                "工业混合态（最稳）：外层用 Router 拦截简单单域流量，复杂跨域任务进入 Supervisor，域内少量强相关子角色用受限 Handoff",
            ],
            "formula": "通信跳数: Router = 1 ;  Supervisor = 2·K（往返） ;  Swarm = K（链式移交）",
            "speech": "理性对比看三条核心指标：延迟、可控性和跨域能力。Router 只有一跳，便宜飞快，最适合意图清晰的客服分流，但遇到跨两域问题就捉襟见肘。Supervisor 是星型往返，K 个子任务要走 2K 跳，好处是全局进度、重试和验收都在主管手里，最符合企业审计要求。Swarm 允许专家通过 handoff 直接转接下一位，少了一半中转，但没有中心约束时容易在 A 和 B 之间来回踢皮球。所以生产里最常用混合架构：外层 Router，复杂单走 Supervisor。",
        },
        "code_demo": {
            "title": "M02_topology_dispatch.py",
            "code": (
                "def run_router(intent):\n"
                "    return [{'bill': 'BillingAgent', 'tech': 'TechAgent'}.get(intent, 'General')]\n"
                "def run_supervisor(tasks):\n"
                "    log = []\n"
                "    for t in tasks:\n"
                "        log.extend([f'sup->{t}', f'{t}->sup'])\n"
                "    return log\n"
                "def run_swarm(start, next_map, limit=4):\n"
                "    cur, path = start, [start]\n"
                "    while cur in next_map and len(path) < limit:\n"
                "        cur = next_map[cur]\n"
                "        path.append(cur)\n"
                "    return path\n"
                "r = run_router('bill')\n"
                "s = run_supervisor(['search', 'verify'])\n"
                "w = run_swarm('triage', {'triage': 'refund', 'refund': 'done'})\n"
                "print(r, len(s), w)"
            ),
            "steps": [
                (1, 2, "Router 单跳分流", "run_router('bill')", "一次查表/分类直接落到 BillingAgent，全程只需一跳"),
                (3, 7, "Supervisor 星型往返", "run_supervisor(['search', 'verify'])", "每个子任务都要主管发出再收回来，可控但跳数是任务的 2 倍"),
                (8, 13, "Swarm 链式移交", "callable(run_swarm)", "节点按 next_map 直接接力 handoff，注意必须加 limit 防止环路"),
                (14, 17, "三拓扑路径对比", "(r, len(s), w)", "Router 1 跳、Supervisor 往返 4 步、Swarm 顺畅接力 3 节点"),
            ],
        },
        "answer": {
            "headline": "三句话定性 + 优缺点对比 + “Router 挡流量 + Supervisor 管复杂”混合范式",
            "speech": "三种模式本质是在延迟和可控性之间做权衡。Router 是导医台，单跳分类派给一个专家，最省钱最快，但解决不了跨多域任务。Supervisor 是项目经理，中心节点拆解、派发并验收 Worker 结果，全局可控易审计，适合企业严肃流程，缺点是主管上下文易膨胀且往返多一跳。Swarm 是去中心化接力，节点间通过 handoff 工具直接移交，对话流畅但路径难控易踢皮球。线上我首选混合模式：简单单域走 Router，复杂跨域走 Supervisor。",
            "points": [
                "精准区分跳数与控制流：Router(1) / Supervisor(2K) / Swarm(K)",
                "点明 Supervisor 最大工程痛点是主管上下文膨胀与单点瓶颈",
                "强调 Swarm 落地必须限制移交白名单与最大跳数防乒乓球",
            ],
            "code": (
                "# Swarm 防乒乓球：显式限制允许移交的有向边 + hop 上限\n"
                "ALLOWED_HANDOFFS = {\n"
                "    'triage': {'billing', 'tech'},\n"
                "    'billing': {'escalation'},\n"
                "    'tech': {'escalation'},\n"
                "}"
            ),
        },
        "follow1": {
            "q": "Supervisor 模式下，Worker 返回 5000 字日志，怎么避免瞬间把 Supervisor 的上下文撑爆？",
            "a": "实行“黑板/引用传址”！Worker 把完整 5000 字产物写进共享状态仓库（Artifact Store），只给 Supervisor 返回 150 字结构化摘要、状态码、关键结论和 artifact_id；同时在 Supervisor 上下文里按需只保留当前活跃步骤，旧步骤折成摘要。",
            "code": (
                "aid = artifact_store.put(raw_5000_words)\n"
                "return {'status': 'ok', 'summary': '发现3处超时错误', 'artifact_id': aid}"
            ),
        },
        "follow2": {
            "q": "Supervisor 本身还能并行派发多个 Worker 吗？",
            "a": "当然可以，这叫 Parallel Fan-out / Map-Reduce 模式！Supervisor 一次性输出互不依赖的子任务清单（DAG 无依赖层），运行时并发调度多个 Worker 执行，等全部完成（或设超时容忍部分失败）后再进入 Reduce 汇总节点。这样既保住中心可控，又拿到并行提速。",
            "code": (
                "# Fan-out 并行执行 + Fan-in 汇总\n"
                "results = await asyncio.gather(*(worker.run(t) for t in plan.parallel_tasks))"
            ),
        },
    },
    {
        "id": "M03",
        "title": "多 Agent 通信协议与结构化交接单",
        "question": "多 Agent 之间怎么通信才不会越聊越歪？一份生产级“结构化交接单”应该包含哪些字段？",
        "tags": ["通信协议", "Handoff 交接单", "黑板模式"],
        "diagram": "multi_agent",
        "diagram_opts": ["聊天记录群聊", "黑板共享状态", "强类型交接单"],
        "nowcoder": "多 Agent 工程落地核心题",
        "intuition": {
            "headline": "部门协作别靠微信群接龙传话，要走带编号和验收标准的派工单",
            "analogy": "把全部聊天记录直接丢给下一个 Agent，就像把几百条微信群扯皮记录甩给新接手的同事，他找半天不知道到底干啥、哪版是最终稿。专业团队用一张固定格式的交接单：任务 ID、目标是什么、已知事实有哪些、原始附件放哪（引用链接）、还差什么未确认项、做到什么程度算完成、最多花多少预算。清清楚楚，谁接手都不踩坑。",
            "speech": "感性上记住：多 Agent 协作最忌讳把冗长聊天记录全量转发，就像在微信群里靠口头传话，越往后越失真。好的做法是“共享黑板加结构化交接单”。大块资料、代码和搜索原文放进共享状态库，交接时只递一张强类型工单，写明任务目标、验收标准、已确认事实、引用链接、风险与剩余预算，下游一看就能干活，而且全程可校验、可追踪、可回放。",
        },
        "theory": {
            "headline": "消息驱动 vs 共享状态（黑板）；强类型 Handoff Schema 消除歧义",
            "points": [
                "两种通信介质：共享状态/黑板（LangGraph State，单机低延迟、支持增量 Reducer）vs 异步消息总线/事件（A2A/MQ，适合跨进程解耦）",
                "交接单必填六要素：task_id/trace_id、goal & acceptance（干什么/怎么算完）、verified_facts（带证据引用）、artifacts（指针而非原文）、open_risks（不确定项）、budget（剩余跳数/Token/超时）",
                "契约校验：交给下游前用 Pydantic/JSON Schema 强校验，缺必填项打回重填，杜绝下游“脑补补全”",
                "隔离上下文原则：下游只收“系统角色 + 精炼交接单 + 按需拉取的证据”，不默认继承上游全部废话轨迹",
            ],
            "formula": "Handoff = (meta, goal, acceptance, facts+refs, artifacts, open_risks, budget)",
            "speech": "理性设计交接单要管住七类字段：第一是元数据，task id 和 trace id 串联全链路日志；第二是目标和可验证的验收标准；第三是已核实的事实，每条都挂证据出处；第四是产物指针，比如文件 URI 或 artifact id，避免重复搬运大文本；第五是未决风险和假设，防止下游把猜测当铁律；第六是预算约束，包括剩余跳数和超时。发出去前必须过 Schema 校验，不合法就拦在上游。",
        },
        "code_demo": {
            "title": "M03_handoff_contract.py",
            "code": (
                "REQUIRED = ('task_id', 'goal', 'acceptance', 'facts', 'budget_left')\n"
                "def make_handoff(task_id, goal, acceptance, facts, artifacts, risks, budget):\n"
                "    return {'task_id': task_id, 'goal': goal, 'acceptance': acceptance,\n"
                "            'facts': facts, 'artifacts': artifacts, 'risks': risks,\n"
                "            'budget_left': budget}\n"
                "def validate_handoff(msg):\n"
                "    missing = [k for k in REQUIRED if k not in msg or msg[k] in (None, '')]\n"
                "    if msg.get('budget_left', 0) <= 0: return 'budget_exhausted'\n"
                "    return 'ok' if not missing else f'missing:{missing}'\n"
                "h1 = make_handoff('T-9', '修复超时', ['单测全过'], [{'k': 'p99', 'v': '4.2s', 'ref': 'log://1'}],\n"
                "                  ['patch://diff-9'], ['未验证高并发'], 3)\n"
                "h2 = make_handoff('T-10', '', ['ok'], [], [], [], 2)\n"
                "print(validate_handoff(h1), validate_handoff(h2))"
            ),
            "steps": [
                (1, 5, "强类型交接单构造", "REQUIRED", "明确规定目标、验收条件、带出处事实、产物指针、风险和剩余预算"),
                (6, 9, "交接门禁校验器", "callable(validate_handoff)", "校验必填项是否完整以及剩余预算是否大于零，缺一项就拦截"),
                (10, 11, "合法交接单放行", "validate_handoff(h1)", "h1 带了验收标准、引用出处和未决风险，校验返回 ok"),
                (12, 13, "拦截空目标交接单", "validate_handoff(h2)", "h2 的 goal 为空，在发往下游之前就被拦截并报出 missing:['goal']"),
            ],
        },
        "answer": {
            "headline": "拒绝全量群聊转发 → 采用“黑板传址 + 强类型六要素交接单”",
            "speech": "多 Agent 通信别把整段聊天记录裸传给下游，既贵又容易把猜测误当事实。生产里我用“共享黑板存原文 + 强类型交接单传意图”。交接单固定六个核心块：一是 trace/task ID 串链路；二是明确目标与验收标准；三是已核实事实并挂证据引用；四是 Artifact 指针代替大文本；五是未决风险与假设列表，避免下游盲信；六是剩余跳数、Token 和超时预算。每次移交前先过 Schema 校验，不达标直接打回上游。",
            "points": [
                "区分黑板共享状态（同进程编排）与消息/A2A 协议（跨服务解耦）",
                "核心字段包含 facts+ref 与 open_risks，专门对抗上游信息幻觉放大",
                "强制 Schema 校验门禁 + 预算透传（hops / tokens / deadline）",
            ],
            "code": (
                "from dataclasses import dataclass, field\n"
                "@dataclass\n"
                "class Handoff:\n"
                "    task_id: str; trace_id: str; goal: str\n"
                "    acceptance: list[str]\n"
                "    verified_facts: list[dict]   # [{'claim': ..., 'ref': 'uri'}]\n"
                "    artifact_refs: list[str]     # 大产物仅传指针\n"
                "    open_risks: list[str] = field(default_factory=list)\n"
                "    hops_left: int = 3; deadline_ts: float = 0.0"
            ),
        },
        "follow1": {
            "q": "交接单里为什么要专门加一个 open_risks / assumptions 字段？",
            "a": "因为 LLM 在总结时有极强的“过度自信”倾向，会把没查证的猜测顺滑地说成既定事实。显式开辟 open_risks 栏位（如“未核实 2024 年税率变更”），就能强制上游把不确定点单独拎出来，下游审查 Agent 会优先核实这些红旗项。",
            "code": (
                "# 将“确定事实”与“待核假设”物理分栏\n"
                "handoff = {\n"
                "    'verified_facts': [{'claim': '接口耗时 4.2s', 'ref': 'trace://abc'}],\n"
                "    'open_risks': ['未确认是否为下游 DB 锁等待导致'],\n"
                "}"
            ),
        },
        "follow2": {
            "q": "多 Agent 并行往共享 State 黑板里写同一个字段，会不会互相覆盖？",
            "a": "会！如果直接 overwrite，后完成的 Worker 会把先完成的覆盖掉。解法是给共享状态字段绑定显式 Reducer：例如列表结果用 append 合并、字典结果按 task_id 分键写入、计数器用 add 累加，或者干脆禁止多节点写同一个槽位。",
            "code": (
                "# LangGraph 风格显式 Reducer 防并行覆盖\n"
                "from typing import Annotated\n"
                "import operator\n"
                "class State(TypedDict):\n"
                "    findings: Annotated[list[str], operator.add]"
            ),
        },
    },
    {
        "id": "M04",
        "title": "多 Agent 冲突解决与共识投票机制",
        "question": "当多个专家 Agent 给出互相矛盾的结论时，系统怎么裁决？投票真的比单判官更准吗？",
        "tags": ["冲突解决", "多数投票", "Debate"],
        "diagram": "multi_agent",
        "diagram_opts": ["加权多数投票", "辩论+裁判裁决", "确定性证据优先"],
        "nowcoder": "多 Agent 决策可靠性追问",
        "intuition": {
            "headline": "三个实习生投票压不过一条铁证，先看工具核验，再开辩论或请裁判",
            "analogy": "三个医生各说各话，到底听谁的？第一顺位永远是“化验单铁证”——如果代码能跑测试、SQL 能查出账目，就根本不需要投票！没有铁证时才用投票：但不能搞绝对平均主义，心血管专家的票权重应高于实习生。如果票数胶着或者事关重大，就让他们各摆论据辩论一轮，最后交由更强的主审裁判拍板，实在谈不拢就转人工。",
            "speech": "感性上记住多 Agent 冲突裁决的铁律：能用确定性工具验证的，绝不靠举手投票。就像算数学题跑一遍 Python 就知道了，十个模型投错也没用。只有在开放性或判断性问题上才引入共识机制，按成本从低到高有三档：第一档是加权投票，按角色专业度和历史准确率赋权；第二档是辩论加裁判，让反方先挑刺再由更强模型裁决；第三档是分歧超阈值时拒答并上报人工。",
        },
        "theory": {
            "headline": "证据优先级金字塔：确定性验证 > 证据加权投票 > 辩论+强裁判 > 人工升级",
            "points": [
                "避坑“同源盲点”：3 个同底座同 Prompt 的 Agent 投票常共享同一幻觉，需引入异构模型/不同视角提示/不同检索源提升独立性",
                "加权共识：按历史校准准确率或领域角色赋权（如安全审查拥有一票否决权 Veto），并计算一致性熵/票差决定是否升级",
                "结构化辩论（Debate）：限定 1~2 轮，强制反方指出证据漏洞而非复读观点；超过 2 轮常出现“顺从漂移（Sycophancy）”",
                "安全底线：高风险决策（医疗/金融/删库）若一致性低于阈值（如 < 0.7）或出现安全否决，严禁硬拍板，直接转人工",
            ],
            "formula": "S(c) = Σ_{i: vote_i = c} w_i · conf_i   ;   若 max(S)/ΣS < τ 或触发 Veto → Escalate",
            "speech": "理性看投票有效的前提是错误彼此独立。如果你拿同一个模型复制三份投票，它们很可能会同时犯一模一样的错。所以工程上有四层设计：最优先跑确定性验证器，比如单测、编译器、规则引擎；其次才用加权投票，按异构模型和领域权重计分，同时给安全审查 Agent 一票否决权；票差接近时触发一到两轮结构化辩论并由强裁判读原始证据裁决——注意辩论别超两轮，否则模型容易互相妥协迎合；最后分歧过大就诚实升级人工。",
        },
        "code_demo": {
            "title": "M04_consensus_vote.py",
            "code": (
                "def resolve(votes):\n"
                "    # votes: [(agent, decision, weight, veto)]\n"
                "    if any(v[3] and v[1] == 'REJECT' for v in votes):\n"
                "        return 'BLOCKED_VETO', 1.0\n"
                "    scores = {}\n"
                "    total = sum(v[2] for v in votes)\n"
                "    for _, dec, w, _ in votes:\n"
                "        scores[dec] = scores.get(dec, 0.0) + w\n"
                "    winner, best = max(scores.items(), key=lambda x: x[1])\n"
                "    ratio = round(best / total, 2)\n"
                "    return (winner, ratio) if ratio >= 0.7 else ('ESCALATE_HUMAN', ratio)\n"
                "case1 = [('a1', 'APPROVE', 1.0, False), ('a2', 'APPROVE', 1.5, False), ('a3', 'REJECT', 0.8, False)]\n"
                "case2 = [('a1', 'APPROVE', 1.0, False), ('a2', 'REJECT', 1.0, False), ('sec', 'REJECT', 1.0, True)]\n"
                "case3 = [('a1', 'A', 1.0, False), ('a2', 'B', 1.0, False)]\n"
                "print(resolve(case1), resolve(case2), resolve(case3))"
            ),
            "steps": [
                (1, 4, "安全一票否决权", "resolve([('sec', 'REJECT', 1.0, True)])", "只要带 veto 标记的安全审查员投反对，直接拦截，无视其他票数"),
                (5, 11, "加权汇总与阈值", "callable(resolve)", "按专家权重累加得分，只有胜出占比达到 0.7 才直接采信"),
                (12, 13, "多数通过与否决", "(resolve(case1), resolve(case2))", "case1 加权占比 0.76 直接通过；case2 触发安全一票否决被拦截"),
                (14, 15, "低共识升级人工", "resolve(case3)", "双方五五开低于阈值 0.7，绝不瞎蒙，返回 ESCALATE_HUMAN"),
            ],
        },
        "answer": {
            "headline": "确定性验证优先 + 异构加权投票（含 Veto）+ 有界辩论与人工升级",
            "speech": "多 Agent 冲突裁决我按四级优先级走：第一级能用确定性工具验证的直接跑工具，比如单测、静态检查、SQL 对账，铁证永远大于投票。第二级是加权投票，尽量用异构模型和不同检索视角防止同源幻觉，按领域权重计分，安全审查节点赋予一票否决权。第三级在票数胶着时启动 1 到 2 轮结构化辩论加更强裁判读取原始证据拍板，避免多轮辩论互相迎合。第四级当置信占比低于阈值（如 0.7），直接挂起交人工裁决。",
            "points": [
                "指出关键误区：同模型多实例投票收益有限，需异构模型或独立证据源",
                "加入 Veto 一票否决权与共识比例阈值，防止少数致命风险被淹没",
                "提醒辩论轮次上限（1~2 轮），规避 Sycophancy 妥协漂移",
            ],
            "code": (
                "# 辩论裁判 Prompt 要点：只看证据，不看语气和票数\n"
                "judge_input = {\n"
                "    'positions': [{'agent': 'A', 'claim': ..., 'evidence_refs': [...]},\n"
                "                  {'agent': 'B', 'claim': ..., 'evidence_refs': [...]}],\n"
                "    'rule': '核验证据引用；无法判定时返回 ESCALATE_HUMAN'\n"
                "}"
            ),
        },
        "follow1": {
            "q": "多轮辩论中经常出现“原本正确的 Agent 被自信的错误 Agent 说服改口”，怎么治？",
            "a": "这就是迎合/顺从漂移（Sycophancy）。解法有三条：一是首轮必须盲审独立作答，看不到他人观点；二是反驳轮要求必须引用新证据或指出逻辑前提错误，禁止空泛认同；三是把裁判和辩手分离，由独立的第三只强模型直接读各方首轮论据和原始引用做判决。",
            "code": (
                "# 盲审隔离：第一轮绝不广播其他 Agent 的草稿\n"
                "drafts = await asyncio.gather(*(a.solve(task, peer_views=None) for a in agents))"
            ),
        },
        "follow2": {
            "q": "加权投票里的“权重”应该怎么科学确定，而不是拍脑袋？",
            "a": "在带标准答案的历史评测集上离线统计每个 Agent/模型在各子领域的校准准确率与误报率，按对数几率（log-odds）或 Brier 分数赋权，并定期随模型版本迭代重算。安全/合规类角色则不走软权重，直接配置硬性 Veto 规则。",
            "code": (
                "# 朴素贝叶斯独立投票最优化权重 ~ log(p / (1 - p))\n"
                "import math\n"
                "def ideal_weight(acc): return round(math.log(acc / (1 - acc)), 2)"
            ),
        },
    },
    {
        "id": "M05",
        "title": "LangGraph、AutoGen、CrewAI、MetaGPT 横向选型",
        "question": "LangGraph、AutoGen、CrewAI、MetaGPT 四个框架核心差异是什么，企业生产怎么选型？",
        "tags": ["LangGraph", "AutoGen", "CrewAI", "MetaGPT"],
        "diagram": "compare",
        "diagram_opts": ["状态图编排", "对话协作驱动", "角色 SOP 模拟"],
        "nowcoder": "框架选型高频对比题",
        "intuition": {
            "headline": "四个工具像四种管理法：流程图、圆桌会议、外包小队、软件公司 SOP",
            "analogy": "LangGraph 像画一张严密的工业流程图，每一步谁接棒、怎么回滚、卡住怎么等人审批都钉死在纸上。AutoGen 像把几个专家围坐圆桌自由讨论、边聊边写代码执行。CrewAI 像很快拉起一支角色明确的外包小队（研究员+写手+编辑），填个 YAML 就能跑。MetaGPT 则直接模拟一家软件公司，把产品经理→架构师→工程师→测试的 SOP 文档流水线固化下来。",
            "speech": "感性上用四个画面就能区分它们。LangGraph 是工业级状态图，最强调可控、持久化和断点恢复；AutoGen 是对话驱动的圆桌协作，擅长动态讨论和沙箱代码交互；CrewAI 是轻量角色小队，上手极快适合快速原型和内容流程；MetaGPT 走的是软件工程 SOP 路线，强调用 PRD 和接口文档传递信息，降低幻觉。真正上核心生产系统时，团队往往最看重可控和可恢复，所以 LangGraph 或薄自研状态机最常见。",
        },
        "theory": {
            "headline": "从“可控性 / 持久化 / 抽象厚重度 / 适用场景”四维精准选型",
            "points": [
                "LangGraph：显式有向有环状态图（StateGraph）+ Checkpoint 持久化 + 原生 HITL interrupt；学习曲线较陡，但生产可控性、可观测与恢复能力最强",
                "AutoGen（AG2/v0.4）：事件驱动异步多 Agent 对话与 GroupChat，擅长开放式探索、代码生成执行；但自由对话流较难严格约束边界",
                "CrewAI：Role/Goal/Backstory + Task 快速装配，语义直观上手快，适合研究报告/营销内容自动化；深层定制与复杂回滚不如状态图",
                "MetaGPT：核心理念 Code = SOP(Team)，强结构化文档产物交接（PRD→Design→Code），偏软件研发垂直场景；通用业务改造较重",
            ],
            "formula": "选型准则: 高确定生产核心 → LangGraph/自研图 ;  探索原型 → AutoGen/CrewAI ;  SOP 研发 → MetaGPT",
            "speech": "理性选型看四个硬指标：控制流确定性、断点持久化、调试成本和业务契合度。如果做企业核心交易、审批、运维这类容错率低的系统，LangGraph 的显式状态图、Checkpointer 持久化以及原生的 interrupt 中断恢复几乎是降维打击，或者干脆参考它的理念薄自研两百行状态机。如果做开放调研或代码头脑风暴，AutoGen 很灵活。做快速 PoC 和内容生产 CrewAI 效率最高。偏软件研发 SOP 流程可以借鉴 MetaGPT 的文档契约思想。",
        },
        "code_demo": {
            "title": "M05_framework_selector.py",
            "code": (
                "FRAMEWORKS = [\n"
                "    {'name': 'LangGraph', 'control': 5, 'persist': 5, 'ease': 3, 'sop': 3},\n"
                "    {'name': 'AutoGen',   'control': 3, 'persist': 3, 'ease': 4, 'sop': 3},\n"
                "    {'name': 'CrewAI',    'control': 3, 'persist': 2, 'ease': 5, 'sop': 4},\n"
                "    {'name': 'MetaGPT',   'control': 4, 'persist': 2, 'ease': 3, 'sop': 5},\n"
                "]\n"
                "def pick(weights):\n"
                "    scored = [(sum(f[k]*w for k, w in weights.items()), f['name']) for f in FRAMEWORKS]\n"
                "    return sorted(scored, reverse=True)\n"
                "prod = pick({'control': 0.5, 'persist': 0.4, 'ease': 0.1})\n"
                "poc = pick({'ease': 0.6, 'sop': 0.3, 'control': 0.1})\n"
                "print(prod[0], poc[0])"
            ),
            "steps": [
                (1, 6, "四维评分矩阵", "len(FRAMEWORKS)", "把四个框架按可控性、持久化、易用性和 SOP 规范度量化打分"),
                (7, 9, "加权选型函数", "callable(pick)", "根据业务阶段传入不同权重，自动排出最匹配的框架"),
                (10, 10, "生产核心首选", "prod[0]", "生产环境重可控与持久化，LangGraph 以 4.8 分拔得头筹"),
                (11, 12, "快速原型首选", "poc[0]", "快速 PoC 重易用和角色编排速度，CrewAI 最省开发时间"),
            ],
        },
        "answer": {
            "headline": "四个比喻定性 + 四维对比 + “核心用图、原型用轻、研发学 SOP”",
            "speech": "我按编排哲学区分这四个框架：LangGraph 是显式状态图，原生支持环路、Checkpoint 持久化和人工中断恢复，可控性最强，适合生产核心链路；AutoGen 是对话与事件驱动，擅长圆桌头脑风暴和代码执行闭环，但边界较松；CrewAI 主打角色+任务声明式装配，上手最快，适合内容流水线和 PoC；MetaGPT 把软件公司 SOP 固化成结构化文档交接，研发场景启发大但通用改造重。面试加分点是补一句：复杂项目有时直接参考 LangGraph 理念薄自研状态机，少背框架升级包袱。",
            "points": [
                "精准对应四种抽象：状态图 / 对话事件 / 角色小队 / 软件公司 SOP",
                "明确生产落地最核心的护城河是 Checkpoint 持久化与 HITL 恢复",
                "体现工程判断力：不盲目绑死重框架，核心状态流可薄自研",
            ],
            "code": (
                "# LangGraph 核心抽象：State + Node + Conditional Edge + Checkpointer\n"
                "g = StateGraph(TaskState)\n"
                "g.add_node('plan', plan_node); g.add_node('act', act_node)\n"
                "g.add_edge('plan', 'act')\n"
                "g.add_conditional_edges('act', should_continue, {'loop': 'act', 'end': END})\n"
                "app = g.compile(checkpointer=postgres_saver)"
            ),
        },
        "follow1": {
            "q": "不少大厂最后选择“不用重框架、自己写状态机”，为什么？",
            "a": "主要出于三点：一是框架更新快、Breaking Change 多且黑盒抽象妨碍排障；二是内部本就有成熟网关、鉴权、Trace 和 MQ，重框架反而难以融合；三是真正跑起来的核心骨架往往就是 200 行“状态转移 + 重试 + 落库 Checkpoint + SSE 推送”，自己写更透明轻量。",
            "code": (
                "# 薄自研状态机内核仅需三样东西\n"
                "while state.status == 'RUNNING' and state.steps < MAX_STEPS:\n"
                "    state = handlers[state.node](state)\n"
                "    db.save_checkpoint(state.run_id, state)"
            ),
        },
        "follow2": {
            "q": "为什么同样强调 SOP，LangGraph 往往还是比 MetaGPT 更容易落地通用业务？",
            "a": "因为 LangGraph 只提供底层状态图原语，不预设“你必须像软件公司一样有 PM/架构师/QA”，业务方可以自由把审批、RAG、并行扇出和外部 Webhook 编成任意拓扑；而 MetaGPT 内置角色耦合度较高，非研发场景需要重写大量提示和产物格式。",
            "code": (
                "# 通用原语（图引擎）可表达任意 SOP，包括 MetaGPT 的文档流水线\n"
                "# prd -> design -> code -> test -> (fail? back to code : done)"
            ),
        },
    },
    {
        "id": "M06",
        "title": "多 Agent 死循环、广播风暴与预算治理",
        "question": "线上两个 Agent 互相礼貌致谢、或群聊广播把 API 账单打爆了，怎么从架构上彻底治住？",
        "tags": ["熔断治理", "预算控制", "防死循环"],
        "diagram": "circuit_breaker",
        "diagram_opts": ["死循环与风暴", "四维预算闸门", "降级熔断收敛"],
        "nowcoder": "线上事故与成本治理必考",
        "intuition": {
            "headline": "给每个任务发一张限额油卡和倒计时闹钟，谁空转原地打转就拉闸",
            "analogy": "两个特别客气的 Agent 对话：“谢谢修正！”“不客气随时找我！”一来一回能聊两百轮直到账单报警；或者群聊里 5 个 Agent 每次说话都 @全体成员，瞬间引发广播风暴。治理方式很简单：给整个请求树发一张总油卡（Token 和美元预算）、一个总跳数上限、一个总超时闹钟，再装个“原地打转探测器”，发现连续两轮干的活几乎一模一样立刻拉闸交卷或转人工。",
            "speech": "感性上看，多 Agent 失控最常见三种事故：一是两个 Agent 客套互吹或来回踢皮球死循环；二是群聊广播引发消息量指数爆炸；三是某个子 Agent 疯狂重试把预算烧穿。治理就是装四道硬闸门：统一共享预算树、全局跳数与超时封顶、重复动作指纹熔断，以及取消无差别全员广播改用显式订阅或路由。绝不能把停止权只交给模型的自觉性。",
        },
        "theory": {
            "headline": "确定性外部护栏（Hard Governor）> 软提示词约束",
            "points": [
                "四维全局预算（Hierarchical Budget）：单个 run_id 共享 max_steps、max_tokens、max_cost_usd、max_wall_time，子 Agent 只能继承剩余配额",
                "防广播风暴：禁止 O(N²) 全员群聊广播，改为单播路由或 Topic 订阅，并加 per-agent 令牌桶限流",
                "循环检测（Loop Detection）：对 (node, tool, args_hash, state_hash) 滑动窗口计频，或检测输出语义相似度 > 0.92 连续出现 2 次即触发熔断",
                "优雅降级（Graceful Degradation）：触顶时不是直接抛 500，而是强制切入 Finalizer 节点用已有事实生成带“未完成说明”的阶段报告",
            ],
            "formula": "Allow(call) ⇔ hops<H ∧ tokens<T ∧ cost<C ∧ elapsed<D ∧ loop_count<2",
            "speech": "理性治理记住一个原则：止损永远由外层确定性代码执行，绝不能靠提示词劝模型别循环。整棵调用树共用一套预算账本，包括最大跳数、Token、美元和墙钟时间，任何子任务只能从剩余额度里切一块。路由层禁止全员广播，改单播或订阅，消灭 N 平方爆炸。同时维护状态哈希滑动窗口，一旦检测到重复调用或高相似空转立刻熔断，但别直接报 500，而是导流进兜底总结节点输出阶段结论。",
        },
        "code_demo": {
            "title": "M06_budget_governor.py",
            "code": (
                "class Governor:\n"
                "    def __init__(self, max_hops=6, max_cost=0.50):\n"
                "        self.hops, self.cost = 0, 0.0\n"
                "        self.max_hops, self.max_cost = max_hops, max_cost\n"
                "        self.seen = {}\n"
                "    def check_and_charge(self, agent, sig, step_cost):\n"
                "        if self.hops >= self.max_hops: return 'TRIP_HOPS'\n"
                "        if self.cost + step_cost > self.max_cost: return 'TRIP_BUDGET'\n"
                "        key = (agent, sig)\n"
                "        self.seen[key] = self.seen.get(key, 0) + 1\n"
                "        if self.seen[key] >= 2: return 'TRIP_LOOP'\n"
                "        self.hops += 1; self.cost = round(self.cost + step_cost, 3)\n"
                "        return 'ALLOW'\n"
                "gov = Governor(max_hops=4, max_cost=0.20)\n"
                "r1 = gov.check_and_charge('A', 'search:err', 0.06)\n"
                "r2 = gov.check_and_charge('A', 'search:err', 0.06)\n"
                "r3 = gov.check_and_charge('B', 'fix:1', 0.25)\n"
                "print(r1, r2, r3, gov.cost)"
            ),
            "steps": [
                (1, 5, "初始化预算闸门", "Governor().max_cost", "整棵多 Agent 调用树共用跳数、美元成本与动作指纹表"),
                (6, 13, "拦截校验与扣费", "callable(Governor.check_and_charge)", "每次模型或工具调用前硬检查跳数、预算和重复签名，违规直接熔断"),
                (14, 16, "重复指纹触发环路熔断", "(r1, r2)", "Agent A 第二次执行完全相同的 search:err 动作，直接返回 TRIP_LOOP"),
                (17, 18, "超额拦截保账单", "(r3, gov.cost)", "单步预估 0.25 超出剩余额度，拦截为 TRIP_BUDGET，总花费稳停 0.06"),
            ],
        },
        "answer": {
            "headline": "硬编码四维预算账本 + 禁用全员广播 + 指纹循环熔断 + 优雅收口",
            "speech": "多 Agent 失控绝不能靠 Prompt 约束，必须靠外层确定性 Governor 硬拉闸。第一是层级共享预算：整棵任务树共享 max_hops、max_tokens、max_cost 和 wall_time，子任务只能申请剩余配额。第二是防广播风暴：禁用 O(N²) 全员群聊广播，改显式单播路由或 Topic 订阅。第三是循环熔断：记录 (agent, action, args_hash) 和状态哈希，连续重复 2 次立刻切断。第四是优雅降级：熔断后不抛 500，转入兜底总结节点交出已有阶段性成果并标注未完成项。",
            "points": [
                "强调“硬护栏在代码不在 Prompt”，预算跨子 Agent 统一扣减",
                "分别击破两类灾难：乒乓/自旋循环（指纹检测）与广播风暴（拓扑降维）",
                "给出用户体验加分项：触顶切 Finalizer 做部分结果优雅交付",
            ],
            "code": (
                "# 优雅收口：熔断不抛 500，转入 Finalizer 输出阶段结论\n"
                "decision = governor.check_and_charge(agent, action_sig, est_cost)\n"
                "if decision != 'ALLOW':\n"
                "    return finalizer.summarize(state, stop_reason=decision)"
            ),
        },
        "follow1": {
            "q": "“乒乓球循环” A 改一点、B 改回来，每次 args_hash 都不完全一样，指纹怎么抓？",
            "a": "单纯靠精确参数哈希不够，要加三招：一是看“状态进展指标”（例如单测通过数、未解问题数），连续 2 轮无正向进展（No-Progress）就判停滞；二是对输出做轻量归一化或 embedding 相似度检测；三是直接靠“最大往返边计数”，任意边 `A→B` 最多允许走 2 次。",
            "code": (
                "# 边计数 + 无进展熔断\n"
                "edge_cnt[(src, dst)] += 1\n"
                "if edge_cnt[(src, dst)] > 2 or progress_delta <= 0: trip('PING_PONG')"
            ),
        },
        "follow2": {
            "q": "预扣费（Reserve）和实扣费（Settle）怎么配合并发子 Agent？",
            "a": "如果 5 个子 Agent 同时跑，只按已发生的实扣费判断会导致同时超支。应该用“先预扣再多退少补”：启动前原子预留该节点估算上限成本，完成后按实际 token 用量结算并把多余额度退回全局预算池。",
            "code": (
                "ok = budget.atomic_reserve(task_id, max_est_usd=0.05)\n"
                "if not ok: return 'BUDGET_EXHAUSTED'\n"
                "actual = run_node()\n"
                "budget.settle(task_id, reserved=0.05, actual=actual.cost_usd)"
            ),
        },
    },
    {
        "id": "M07",
        "title": "Human-in-the-Loop（HITL）审批流与中断恢复",
        "question": "高危操作要停下来等人工审批——人可能 2 小时后才点通过，怎么做到不占线程还能原样恢复执行？",
        "tags": ["HITL", "Checkpoint", "中断恢复"],
        "diagram": "state_machine",
        "diagram_opts": ["高危挂起落盘", "人工批准/改参", "幂等恢复续跑"],
        "nowcoder": "企业级 Agent 核心工程题",
        "intuition": {
            "headline": "别让程序原地干等两小时，存个游戏存档下线，审批点了再读档续玩",
            "analogy": "你玩单机游戏要去吃饭，不会开着电脑让角色站在原地傻等，而是按 Ctrl+S 存个档关机；回来读档，血量、装备、走到第几关分毫不差。HITL 审批也是这样：Agent 准备执行退款或发邮件时，把整份上下文和下一步位置打包写进数据库存档，立刻释放线程去干别的。主管两小时后点了“同意”或者把金额改小了，系统读档直接接着往下跑，而且保证前面查过的步骤不重跑。",
            "speech": "感性上把中断恢复想成游戏存档和读档。高危操作比如大额退款、改线上配置，绝对不能用 sleep 卡住线程等人工，因为审批可能几小时甚至跨天。正确做法是挂起落盘：保存当前图节点、完整状态、待审批动作的快照和校验签名，释放计算资源返回 WAITING_APPROVAL。等人工点击同意、拒绝或者修改参数后，后台校验签名和过期时间，从数据库读档并精确续跑下一节点，绝不重复执行前面的副作用。",
        },
        "theory": {
            "headline": "Durable Execution：Checkpoint 状态快照 + 不可变 Action 哈希防篡改 + 幂等恢复",
            "points": [
                "无阻塞挂起：释放 Worker 线程/连接，持久化 {run_id, node_id, state_json, pending_action, action_hash, expires_at}",
                "防 TOCTOU 与篡改：审批展示内容与执行时参数必须绑定同一个 action_hash；若期间外部数据已漂移或超时，须失效重审",
                "三种人工裁决：Approve（原样执行）、Edit-and-Approve（人工修正参数并重新校验 Schema 与审计留痕）、Reject（带原因回传 Agent 重规划或终止）",
                "幂等防重放：恢复接口必须带 approval_token + CAS 状态迁移（WAITING_APPROVAL → RESUMING），防止双击“通过”执行两次",
            ],
            "formula": "CAS(run_id): WAITING_APPROVAL ──(valid token & hash)──► RESUMING ──► EXECUTED",
            "speech": "理性实现要注意四个生产坑点。第一，真正无阻塞持久化，状态和待执行动作写进 Postgres 或 Redis，容器重启也不能丢。第二，防 TOCTOU 竞态：审批页面看到的参数和真正执行的参数必须通过 action_hash 强绑定，而且要设过期时间，过期就作废重审。第三，审批不止有同意和拒绝，最好支持修改参数后批准，且把谁改了什么记入审计日志。第四，防主管手抖连点两次，恢复接口必须做数据库 CAS 原子状态切换，保证同一个审批单只执行一次。",
        },
        "code_demo": {
            "title": "M07_hitl_checkpoint.py",
            "code": (
                "import hashlib, json\n"
                "DB = {}\n"
                "digest = lambda a: hashlib.sha256(json.dumps(a, sort_keys=True).encode()).hexdigest()[:10]\n"
                "def pause(run_id, action):\n"
                "    DB[run_id] = {'status': 'WAITING', 'action': action, 'hash': digest(action)}\n"
                "    return DB[run_id]\n"
                "def resume(run_id, decision, shown_hash, actor):\n"
                "    cp = DB[run_id]\n"
                "    if cp['status'] != 'WAITING': return 'ALREADY_HANDLED'\n"
                "    if shown_hash != cp['hash']: return 'HASH_MISMATCH'\n"
                "    cp['status'] = 'EXECUTED' if decision == 'APPROVE' else 'REJECTED'\n"
                "    cp['actor'] = actor\n"
                "    return cp['status']\n"
                "cp = pause('run-7', {'tool': 'refund', 'amount': 500})\n"
                "bad = resume('run-7', 'APPROVE', 'deadbeef00', 'boss')\n"
                "ok = resume('run-7', 'APPROVE', cp['hash'], 'boss')\n"
                "dup = resume('run-7', 'APPROVE', cp['hash'], 'boss')\n"
                "print(bad, ok, dup)"
            ),
            "steps": [
                (1, 3, "动作指纹函数", "digest({'tool': 'refund', 'amount': 500})", "对高危待执行参数计算 SHA-256 指纹，把展示内容和执行内容死死绑定"),
                (4, 6, "存档挂起释放线程", "pause('run-7', {'tool': 'refund', 'amount': 500})['status']", "状态置为 WAITING 写入 DB，后台进程立刻释放，可以跨天等待"),
                (7, 13, "CAS 恢复逻辑", "callable(resume)", "校验必须处于 WAITING 且指纹一致，防止篡改和重复提交"),
                (14, 18, "三连边界测试", "(bad, ok, dup)", "篡改指纹被拦、正常批准成功变 EXECUTED、手抖连点第二次返回 ALREADY_HANDLED"),
            ],
        },
        "answer": {
            "headline": "持久化存档释放资源 + Action Hash 防篡改 + 三态裁决 + CAS 防连点",
            "speech": "HITL 审批流核心是持久化执行，绝对不能占着线程等人工。触发高危动作时，系统把当前图节点、上下文状态、待执行动作及其 SHA-256 action_hash 写进数据库存档，状态切为 WAITING_APPROVAL 后释放线程。等人工在前端做出同意、拒绝或改参批准后，恢复接口先校验 token、过期时间和 action_hash（防审批期间参数被篡改或过期），再通过数据库 CAS 原子把状态切到 RESUMING/EXECUTED，彻底杜绝连点重放，最后把谁在何时批准写进审计表。",
            "points": [
                "清晰交代存档要素：node_id / state / pending_action / action_hash / expires_at",
                "防篡改与防过期：action_hash 绑定审批快照，避免 TOCTOU 漏洞",
                "防连点双击：CAS 原子状态迁移保证 Exactly-once 恢复执行",
            ],
            "code": (
                "-- Postgres 原子抢占审批单，彻底防连点并发重放\n"
                "UPDATE hitl_runs\n"
                "SET status = 'RESUMING', approver = :uid, decided_at = now()\n"
                "WHERE run_id = :rid AND status = 'WAITING_APPROVAL'\n"
                "  AND action_hash = :shown_hash AND expires_at > now();"
            ),
        },
        "follow1": {
            "q": "如果主管等了一天才点同意，但系统在这期间已经发布新代码、工作流图节点改了怎么办？",
            "a": "这是经典的“长事务版本兼容（Schema Versioning）”问题。每个 Checkpoint 都要存 `graph_version`。恢复时按旧版本号路由到对应处理器，或者先检查状态迁移兼容性；对于已废弃版本的高危审批单，安全做法是直接失效并提示重新发起评估。",
            "code": (
                "if cp.graph_version != CURRENT_VERSION:\n"
                "    return migrate_or_expire(cp, policy='expire_on_breaking')"
            ),
        },
        "follow2": {
            "q": "人工审批经常出现“点得太多导致审批疲劳，看都不看直接点通过”，工程上怎么优化？",
            "a": "靠风险分层和信息压缩：第一，低风险可逆操作（只读/草稿）免审直接放行，只把不可逆或超金额阈值动作拦截出来；第二，审批卡片不要甩一大坨 JSON，要高亮“变更前 vs 变更后 Diff、影响范围、为什么触发审批”；第三，对重复同模式低风险规则允许升级为白名单策略。",
            "code": (
                "approval_card = {\n"
                "    'summary': '向用户 u1 退款 ¥500（超 ¥200 自动阈值）',\n"
                "    'diff': {'refunded': '0 -> 500'}, 'reversible': False,\n"
                "}"
            ),
        },
    },
    {
        "id": "M08",
        "title": "异构 Agent 协同（Codex + Claude Code + 人工验收契约）",
        "question": "怎么把 Codex、Claude Code 这类异构编码 Agent 和人类评审组合成一条稳健的交付流水线？",
        "tags": ["异构协同", "验收契约", "Git Worktree"],
        "diagram": "state_machine",
        "diagram_opts": ["角色边界分工", "工作区物理隔离", "确定性门禁验收"],
        "nowcoder": "2026 工程实践与简历亮眼题",
        "intuition": {
            "headline": "别让两个工头在同一张桌子上抢一支笔，每人一间独立工位，靠验收单交接",
            "analogy": "你把 Codex 和 Claude Code 塞进同一个目录同时改代码，不出五分钟就会互相覆盖冲突。稳健的做法像建筑队：Claude Code 擅长全局架构阅读和写契约文档，Codex 擅长并行爆改独立模块和写单测；每个 Agent 分配独立的 Git Worktree 隔离工位，谁也不碰谁的文件。改完先过编译、单测、Lint 这些铁面机器裁判，全绿了再打包成简洁的 Diff 和证据清单交给人拍板合并。",
            "speech": "感性上把异构 Agent 协同想成一支配合默契的研发小队。不同模型脾气和长处不一样，比如有的更擅长大范围理解架构和写交接契约，有的更适合在沙箱里并行冲刺实现独立子任务。关键规矩有三条：第一，用 Git Worktree 给每个 Agent 隔离出独立工作目录，绝不互相踩文件；第二，用明确的接口契约和禁止修改的文件清单划清边界；第三，引入机器硬门禁加人工终审，先跑测试全绿，再把最小 Diff 交给人验收合并。",
        },
        "theory": {
            "headline": "专长路由 + Worktree 物理隔离 + 契约化交接 + 确定性验证门禁",
            "points": [
                "专长分工与交叉评审：架构规划/复杂重构、独立模块并行实现、只读 Code Review/红队挑刺分离，避免“自己写自己审”的确认偏差",
                "工作区隔离：每人独立 Git Worktree + 独立分支，只允许修改任务单授权的 owned_files 列表，合入前统一做冲突检查",
                "验收契约（Acceptance Contract）：任务启动前锁死 4 项硬指标——目标范围、允许改动路径、禁止碰触区域、可执行验证命令（test/lint/build）",
                "人工终审聚焦：机器门禁先拦下 80% 语法/测试低级错；人工只需按 Diff 审查架构一致性、边界安全与契约覆盖率，不充当人肉编译器",
            ],
            "formula": "Merge_Ready = Scope_Clean ∧ Tests_Pass ∧ Cross_Review_OK ∧ Human_Signoff",
            "speech": "理性落地这条流水线有四个支柱。第一是职责分离与交叉评审，让生成者和审查者用不同模型或不同会话上下文，破除自审盲区。第二是物理隔离，每个 Agent 跑在独立的 Git Worktree 和分支里，同时在任务契约里写死 owned_files 文件所有权，防止跨界乱改。第三是可执行的验收契约，把“写好了”翻译成“这些单测、校验命令退出码必须为零”。第四是人类角色升级：机器先过一遍硬门禁，人类只在最后盯着最小 Diff 和风险清单做架构与安全拍板。",
        },
        "code_demo": {
            "title": "M08_hetero_contract.py",
            "code": (
                "CONTRACT = {'owned': {'src/auth.py', 'tests/test_auth.py'}, 'require_tests': True}\n"
                "def check_merge_gate(changed_files, tests_ok, peer_review_ok, human_ok):\n"
                "    out_of_scope = set(changed_files) - CONTRACT['owned']\n"
                "    if out_of_scope: return f'SCOPE_VIOLATION:{sorted(out_of_scope)}'\n"
                "    if CONTRACT['require_tests'] and not tests_ok: return 'TESTS_FAILED'\n"
                "    if not peer_review_ok: return 'REVIEW_BLOCKED'\n"
                "    if not human_ok: return 'WAITING_HUMAN'\n"
                "    return 'MERGE_READY'\n"
                "g1 = check_merge_gate(['src/auth.py', 'src/pay.py'], True, True, True)\n"
                "g2 = check_merge_gate(['src/auth.py'], True, True, False)\n"
                "g3 = check_merge_gate(['src/auth.py', 'tests/test_auth.py'], True, True, True)\n"
                "print(g1, g2, g3)"
            ),
            "steps": [
                (1, 1, "文件所有权契约", "CONTRACT['owned']", "预先锁定该 Agent 只允许修改 auth 相关两个文件，且必须通过测试"),
                (2, 8, "四重合并门禁", "callable(check_merge_gate)", "依次硬检越界改动、测试通过、异构交叉审查和人工签收"),
                (9, 10, "拦截越界与待审", "(g1, g2)", "顺手改了 pay.py 立刻报 SCOPE_VIOLATION；门禁全绿但未人工签收则停在 WAITING_HUMAN"),
                (11, 12, "契约闭环放行", "g3", "只在授权文件内改动、测试/评审/人工全绿，才允许返回 MERGE_READY"),
            ],
        },
        "answer": {
            "headline": "角色解耦交叉审 + Worktree 隔离 + 可执行验收契约 + 人盯 Diff 不当编译器",
            "speech": "把 Codex、Claude Code 和人工串成稳健流水线，我抓四个抓手。第一是角色分工与交叉审查：一个负责全局拆解与契约，另一个在独立会话并行实现，再用异构模型做只读 Code Review，消除自己审自己的盲区。第二是物理隔离：每个 Agent 拿独立 Git Worktree，任务单写死 owned_files 防止乱改和覆盖。第三是可执行验收契约：用明确的 test、lint 和 schema 校验命令作为机器硬门禁。第四是人工终审：人只看机器全绿后的最小 Diff、越界检查和风险说明，聚焦架构与安全决策。",
            "points": [
                "Git Worktree + owned_files 彻底解决并发写冲突与顺手乱重构",
                "异构模型交叉只读审查显著提升隐蔽 Bug 检出率",
                "验收契约把主观要求量化为可自动执行的命令退出码与检查清单",
            ],
            "code": (
                "# 异构协同任务契约示例（YAML/JSON）\n"
                "task_contract = {\n"
                "    'branch': 'feat/t4-mcp', 'worktree': '.worktrees/codex-t4',\n"
                "    'owned_files': ['courses/t4_mcp.py', 'courses/t5_multi.py'],\n"
                "    'forbidden': ['courses/__init__.py', 'validate_courses.py'],\n"
                "    'verify_cmd': 'python validate_courses.py t4_mcp t5_multi',\n"
                "    'reviewer': 'different_model_readonly', 'human_gate': 'diff_signoff',\n"
                "}"
            ),
        },
        "follow1": {
            "q": "两个并行 Agent 都需要改一个公共配置文件（如路由注册表 `__init__.py`），怎么避免冲突？",
            "a": "把公共注册文件设为“主协调者独占（Coordinator-only）”，禁止并行 Worker 直接编辑！各 Worker 只往自己的独立模块或配置碎片文件里写代码，等大家都交卷通过验证后，由主协调者统一一次性合并注册，零并发冲突。",
            "code": (
                "# Worker 只产独立文件，公共入口由 Coordinator 单点汇总注册\n"
                "# Worker-A: courses/t4_mcp.py  (allowed)\n"
                "# Worker-B: courses/t5_multi.py (allowed)\n"
                "# Shared:   courses/__init__.py (forbidden for workers)"
            ),
        },
        "follow2": {
            "q": "怎么防止编码 Agent 为了让测试“通过”而偷偷删改测试断言或放宽校验逻辑？",
            "a": "把测试文件或关键契约脚本放进 `forbidden` 只读区，或者由独立评测者维护隐藏验收测试（Holdout Tests）；合并门禁自动检查 `git diff --stat` 若检测到未授权修改 tests/ 或校验脚本，直接拒绝并升级人工审查。",
            "code": (
                "# 合并门禁自动校验测试完整性\n"
                "touched_tests = [f for f in changed_files if f.startswith('tests/')]\n"
                "if touched_tests and not contract.allow_test_edit:\n"
                "    raise GateBlocked('禁止修改验收测试以凑通过')"
            ),
        },
    },
]
