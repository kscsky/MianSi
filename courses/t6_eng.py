# -*- coding: utf-8 -*-
"""专题 6：Agent 工程化与部署（15 章：E01–E15）"""

CHAPTERS = [
    {
        "id": "E01",
        "title": "Python 异步编程与高并发避坑",
        "question": "用 asyncio 做高并发 Agent/LLM 调用时，为什么明明用了 async 还是会卡死？常见坑有哪些？",
        "tags": ["asyncio", "事件循环", "Semaphore", "阻塞避坑"],
        "diagram": "queue_sched",
        "diagram_opts": ["单线程事件循环", "Semaphore 控并发", "阻塞调用卡死"],
        "nowcoder": "Python Agent 后端高频必考",
        "intuition": {
            "headline": "像一个手脚麻利的咖啡师，边等水烧开边点单，最怕有人原地干瞪眼",
            "analogy": "asyncio 只有一个主线程事件循环，就像店里只有一名咖啡师。客人点单发给 LLM 接口后，水壶烧水时咖啡师立刻转身接下一单（await 让出控制权）。但如果某段代码调了同步的 requests.get 或 time.sleep，就等于咖啡师死死盯着水壶发呆，整家店的顾客全被卡住。",
            "speech": "先感性理解 asyncio。它本质上是单线程协程式并发，就像一名咖啡师同时照看很多壶水：一壶在等模型返回，就用 await 挂起去服务下一位客人。可一旦你在协程里混进了同步阻塞代码，比如 requests.get、time.sleep 或者很重的 CPU 解析，就相当于咖啡师站在原地发呆不动，整个事件循环瞬间冻结，所有并发请求一起超时。",
        },
        "theory": {
            "headline": "事件循环靠协作式切换：IO 异步让权，CPU/同步阻塞必须卸载到执行器",
            "points": [
                "IO 密集用 aiohttp/httpx.AsyncClient；同步 SDK 或重 CPU 任务用 asyncio.to_thread / ProcessPoolExecutor",
                "必须用 asyncio.Semaphore 限制并发度，防止瞬间打爆上游 LLM RPM/TPM 限额或耗尽文件句柄",
                "gather 默认遇错即抛，线上应配 return_exceptions=True 或 TaskGroup，并对每个任务设 asyncio.wait_for 超时",
                "常见内存泄漏坑：create_task 不保存强引用导致任务被垃圾回收，或关闭时未 cancel 后台任务",
            ],
            "formula": "吞吐上限 ≈ min(事件循环切换能力, Semaphore上限, 上游QPS/并发配额)",
            "speech": "从理性角度看，Python 异步并发有四条铁律。第一，绝对不要在协程里直接跑同步阻塞调用，实在绕不开就丢进 asyncio.to_thread 或者进程池。第二，用 Semaphore 控制在途请求数，避免无限并发把下游打垮或者把本机连接池打爆。第三，用 gather 配 return_exceptions 为 True，或者用 Python 3.11 的 TaskGroup 管理生命周期，并给每次调用套超时。第四，create_task 一定要留强引用，避免任务悄悄被回收或者异常没人接收。",
        },
        "code_demo": {
            "title": "E01_asyncio_pitfalls.py",
            "code": (
                "import asyncio\n"
                "async def fetch_llm(name, sem, delay=0.01):\n"
                "    async with sem:\n"
                "        await asyncio.sleep(delay)\n"
                "        return f\"{name}:ok\"\n"
                "async def main():\n"
                "    sem = asyncio.Semaphore(2)\n"
                "    tasks = [fetch_llm(f\"r{i}\", sem) for i in range(4)]\n"
                "    return await asyncio.gather(*tasks, return_exceptions=True)\n"
                "results = asyncio.run(main())\n"
                "ok_cnt = sum(isinstance(r, str) and r.endswith(\":ok\") for r in results)\n"
                "bad_sync = \"time.sleep(1) 会阻塞整个事件循环\"\n"
                "print(ok_cnt, results)"
            ),
            "steps": [
                (1, 5, "信号量限并发", "callable(fetch_llm)", "定义异步调用函数，用 async with sem 保证同时在途的 LLM 请求不超过上限"),
                (6, 10, "gather 并发执行", "results", "4 个请求共享容量为 2 的信号量，分两波并发跑完并返回结果列表"),
                (11, 11, "统计成功结果", "ok_cnt", "因为开启了 return_exceptions，统计时先判断类型再确认是否成功"),
                (12, 13, "避坑同步阻塞", "bad_sync", "记住：一旦把 asyncio.sleep 换成 time.sleep，四倍并发优势会瞬间归零"),
            ],
        },
        "answer": {
            "headline": "先说事件循环单线程本质，再给四条避坑清单与工程模板",
            "speech": "async 卡死最常见原因是混用了同步阻塞调用，比如 requests、time.sleep 或同步数据库驱动，堵死了唯一的事件循环。工程上我的标准做法是：全链路换成异步客户端，遗留同步库用 to_thread 隔离，外层用 Semaphore 控并发、wait_for 控超时，gather 开 return_exceptions 兜底局部异常，并保留 create_task 的引用避免静默丢失。",
            "points": [
                "点明单线程协作式调度，同步阻塞会冻结全局延迟",
                "给出 Semaphore + Timeout + return_exceptions 生产三件套",
                "说明 create_task 强引用与异常回收（done_callback）坑点",
            ],
            "code": (
                "sem = asyncio.Semaphore(16)\n"
                "async def call_one(p):\n"
                "    async with sem:\n"
                "        return await asyncio.wait_for(client.ask(p), timeout=15)\n"
                "res = await asyncio.gather(*(call_one(p) for p in batch), return_exceptions=True)"
            ),
        },
        "follow1": {
            "q": "如果在 FastAPI 里不得不调用一个 CPU 密集的文档解析库（比如 PDF OCR），放进 to_thread 够不够？",
            "a": "通常不够。因为 CPython 有 GIL（全局解释器锁），to_thread 用的是线程池，CPU 密集任务会抢占 GIL 反而拖慢事件循环切换。纯 CPU 重活应放进独立的 ProcessPoolExecutor 或异步 Celery/任务队列进程池，只有阻塞 IO 才适合 to_thread。",
            "code": (
                "# 阻塞 IO -> 线程池；重 CPU -> 进程池\n"
                "loop = asyncio.get_running_loop()\n"
                "text = await loop.run_in_executor(proc_pool, parse_pdf, raw)"
            ),
        },
        "follow2": {
            "q": "asyncio.gather 遇到某个子任务超时或取消时，其他任务会自动停下来吗？",
            "a": "不会自动全停！在 gather 里给单个任务套 wait_for 只会取消那个子任务；即使外层报错，其余未完成的 Task 仍可能在后台继续烧 Token。线上需要显式收集未完成任务并逐个 cancel，或使用 Python 3.11 的 asyncio.TaskGroup 实现结构化并发自动取消。",
            "code": (
                "async with asyncio.TaskGroup() as tg:\n"
                "    t1 = tg.create_task(call_a())\n"
                "    t2 = tg.create_task(call_b())  # 任一失败会联动取消"
            ),
        },
    },
    {
        "id": "E02",
        "title": "vLLM、PagedAttention 与 Continuous Batching",
        "question": "vLLM 为什么比原生 HuggingFace Transformers 推理吞吐高出几倍到十几倍？",
        "tags": ["vLLM", "PagedAttention", "Continuous Batching"],
        "diagram": "paged_attn",
        "diagram_opts": ["传统连续预留浪费", "分页非连续映射", "Copy-on-Write 共享"],
        "nowcoder": "大模型推理引擎绝对高频",
        "intuition": {
            "headline": "像操作系统虚拟内存管理宿舍，按床位随用随分、不再整层空置",
            "analogy": "原生推理给每个请求分配 KV Cache，就像规定每个客人必须提前包下一整层连续套房（按 max_len 预留），结果只住了 3 个人，空出大片浪费。PagedAttention 借鉴操作系统分页内存，把显存切成 16 个 token 一小块（Block），用一张逻辑到物理的页表登记，用多少拿多少。Continuous Batching 就像餐厅翻台，一桌吃完立刻补进新客人，不等全大厅一起结账。",
            "speech": "感性上把 KV Cache 想成酒店开房。传统推理要求按最大长度提前包下一整段连续房间，浪费掉六成以上显存。vLLM 的 PagedAttention 学了操作系统的分页内存：把显存切成固定大小的物理小块，用页表按需映射，碎片率降到 4% 以下，还能用写时复制共享系统提示词。再配合 Continuous Batching 连续批处理，谁吐完 EOS 谁就立刻退场补新请求，GPU 再也不用等最长那条慢请求。",
        },
        "theory": {
            "headline": "空间侧用分页页表消灭显存碎片，时间侧用迭代级调度消除木桶效应",
            "points": [
                "PagedAttention：将 KV Cache 划为固定大小 Block（如 16 tokens），支持非连续物理显存与 Block Table 映射",
                "内存利用率提升：外部碎片归零，仅最后一个未满 Block 有内部碎片，有效吞吐可提升 2–4 倍",
                "Copy-on-Write（CoW）：相同前缀、Beam Search 或 Parallel Sampling 共享物理 Block，仅写入分叉时复制",
                "Continuous Batching（Iteration-level Scheduling）：每生成一个 token 即可踢出已完成请求、插进新请求",
            ],
            "formula": "浪费率 ≤ (block_size - 1) / avg_seq_len（远低于传统预留的 60%+）",
            "speech": "理性拆解 vLLM 的两把杀手锏。第一把是空间优化 PagedAttention：它维护每个请求的逻辑块到物理块页表，把 KV Cache 浪费率从传统连续分配的 60% 以上压到个位数；同时支持引用计数和写时复制，让 Prefix Caching 和并行采样零拷贝共享前缀块。第二把是时间优化 Continuous Batching：调度粒度从整个请求批次细化到单步 iteration，每吐一个 token 就检查有没有人结束或新来，彻底消灭木桶等待。",
        },
        "code_demo": {
            "title": "E02_paged_attention.py",
            "code": (
                "block_size = 4\n"
                "def alloc_blocks(num_tokens, pool):\n"
                "    need = (num_tokens + block_size - 1) // block_size\n"
                "    used = [pool.pop(0) for _ in range(need)]\n"
                "    waste = need * block_size - num_tokens\n"
                "    return used, waste\n"
                "free_pool = list(range(10))\n"
                "tbl_a, waste_a = alloc_blocks(9, free_pool)\n"
                "tbl_b, waste_b = alloc_blocks(6, free_pool)\n"
                "# 共享前缀块（Copy-on-Write 仅在分叉写时复制）\n"
                "shared_prefix = [tbl_a[0]]\n"
                "total_used = len(tbl_a) + len(tbl_b)\n"
                "print(tbl_a, tbl_b, waste_a, waste_b)"
            ),
            "steps": [
                (1, 6, "块分配函数", "block_size", "把显存按 block_size=4 切块，每次向上取整按需弹出物理块并统计内部碎片"),
                (7, 8, "请求 A 逻辑表", "(tbl_a, waste_a)", "9 个 token 只需占 3 个块，只有最后一个块空了 3 个槽位"),
                (9, 9, "请求 B 逻辑表", "(tbl_b, waste_b)", "6 个 token 占 2 个块，物理块不必连续，通过页表拼接逻辑视图"),
                (11, 13, "前缀共享与总数", "(shared_prefix, total_used)", "多个请求共享相同前缀块号，进一步压低显存占用并提升并发上限"),
            ],
        },
        "answer": {
            "headline": "两句核心原理（PagedAttention + Continuous Batching）加 CoW 共享",
            "speech": "vLLM 吞吐飙升靠两件事：一是空间上用 PagedAttention，借鉴操作系统分页管理 KV Cache，消除连续预留造成的 60% 以上显存碎片，并发 batch 能拉大几倍，并借助引用计数和 Copy-on-Write 复用系统提示词前缀；二是时间上用 Continuous Batching，按 token 迭代级动态插拔请求，短请求不用傻等长请求结束。再加上 CUDA Graph 和融合算子，整体吞吐远超原生 Transformers。",
            "points": [
                "PagedAttention 解决 KV Cache 碎片并把浪费压到单块内",
                "Continuous Batching 解决静态 batch 的短等长木桶效应",
                "补充 Copy-on-Write 前缀共享与显存不足时的抢占换出（Preemption/Swap）",
            ],
            "code": (
                "# vLLM 关键启动参数示例\n"
                "vllm serve Qwen/Qwen2.5-14B-Instruct \\\n"
                "  --enable-prefix-caching \\\n"
                "  --max-num-seqs 256 --gpu-memory-utilization 0.90"
            ),
        },
        "follow1": {
            "q": "当所有请求的 KV Cache 把 GPU 显存打满时，vLLM 怎么避免 OOM？",
            "a": "vLLM 调度器会触发 Preemption（抢占）：选出优先级最低或最新入队的请求，把它的 KV Block 要么 Swap 到 CPU 内存（耗时但省算力），要么直接丢弃等显存富余后重算 Prefill（Recomputation）。因为重算在短上下文很快，现代 vLLM 默认常选重算策略。",
            "code": (
                "# 两种抢占策略：Swap（CPU-GPU 换入换出） vs Recompute（丢弃后重算）\n"
                "if free_blocks < need: preempt_victim(policy='recompute')"
            ),
        },
        "follow2": {
            "q": "Chunked Prefill 又解决了 Continuous Batching 的什么痛点？",
            "a": "虽然迭代级调度解决了短等长，但一个 8K 的长 Prompt 突然进来做 Prefill，单步计算仍会占用很久，导致其他正在 Decode 的请求卡顿（TPOT 毛刺）。Chunked Prefill 把长 Prefill 切成小块（如 512 tokens），和 Decode 令牌混批执行，兼顾首字与出字平滑度。",
            "code": (
                "# 开启 Chunked Prefill 防止长输入卡住 Decode 流\n"
                "--enable-chunked-prefill --max-num-batched-tokens 2048"
            ),
        },
    },
    {
        "id": "E03",
        "title": "模型量化与推理引擎优化",
        "question": "INT8、FP8、AWQ、GPTQ 怎么选？vLLM、SGLang、TensorRT-LLM 有什么区别？",
        "tags": ["FP8", "AWQ", "GPTQ", "vLLM", "SGLang", "TensorRT-LLM"],
        "diagram": "compare",
        "diagram_opts": ["量化精度对比", "三大推理引擎", "选型建议矩阵"],
        "nowcoder": "模型部署调优高频面试题",
        "intuition": {
            "headline": "量化像把无损音乐转高码率压缩，引擎对比像选搬家货车还是定制跑车",
            "analogy": "FP16 像原始无损唱片，占地方但声音最全；FP8 和 INT8 是瘦身一半，几乎听不出差别；AWQ 和 GPTQ 能把体积压到四分之一，而且专门保护那 1% 最关键的“高音主旋律”权重不失真。推理引擎里，vLLM 是开箱即用的万能 SUV，SGLang 擅长多轮共享前缀和结构化输出，TensorRT-LLM 则是把赛道摸透的定制 F1 赛车，最快但改车麻烦。",
            "speech": "感性上把量化想成给模型瘦身。FP8 和 INT8 体积减半，精度几乎无损；AWQ 和 GPTQ 能做到 4 比特，核心窍门是挑出对输出影响最大的关键权重重点保护。至于推理引擎怎么选：想快速上线、社区生态全，选 vLLM；Agent 多轮对话、共享前缀多、JSON 约束强，选 SGLang；显卡型号固定、死磕极限首字和吞吐成本，就上 TensorRT-LLM。",
        },
        "theory": {
            "headline": "量化靠降比特换显存带宽，引擎靠前缀索引与底层编译换吞吐",
            "points": [
                "FP8（E4M3/E5M2）：Hopper/Ada 原生 TensorCore 加速，W8A8 几乎无损，现网首选",
                "AWQ vs GPTQ（多为 W4A16）：AWQ 按激活幅值保护约 1% 显著权重，免反向更泛化；GPTQ 基于 Hessian 二阶误差逐列量化",
                "vLLM 生态广、易部署、模型支持最快；SGLang 有 RadixAttention 前缀树与压缩状态机（XGrammar）加速 JSON",
                "TensorRT-LLM 算子融合和 CUDA 编译最极致，但构建 engine 耗时长、跨硬件与动态改模成本高",
            ],
            "formula": "模型权重显存(GB) ≈ 参数量(B) × 量化位数 / 8  （再额外留 20%–40% 给 KV Cache）",
            "speech": "从理性原理看，量化主要缓解显存容量和 Decode 带宽瓶颈。FP8 在 H100/L40S 等卡上有硬件原生 W8A8 算力，速度和精度平衡最好；显存实在吃紧的 70B 场景用 W4A16，其中 AWQ 根据激活值分布保护约 1% 的重要通道，比单纯权重量化更抗漂移，GPTQ 则利用二阶海森信息最小化逐层重构误差。引擎侧，SGLang 的 RadixAttention 用基数树跨多轮共享 KV Cache，在 Agent 工具循环中优势明显。",
        },
        "code_demo": {
            "title": "E03_quant_memory.py",
            "code": (
                "def vram_gb(params_b, bits, kv_overhead=1.2):\n"
                "    raw = params_b * (bits / 8)\n"
                "    return round(raw * kv_overhead, 2)\n"
                "fp16 = vram_gb(70, 16)\n"
                "fp8 = vram_gb(70, 8)\n"
                "awq4 = vram_gb(70, 4)\n"
                "cards_fp16 = -(-int(fp16) // 80)\n"
                "cards_awq4 = -(-int(awq4) // 80)\n"
                "saved_pct = round((1 - awq4 / fp16) * 100, 1)\n"
                "print(fp16, fp8, awq4, saved_pct)"
            ),
            "steps": [
                (1, 3, "显存估算函数", "vram_gb(70, 16)", "按参数量乘比特数除以 8 算权重大小，再乘 1.2 预留 KV Cache 与运行时开销"),
                (4, 6, "三档精度显存", "(fp16, fp8, awq4)", "70B 模型在 FP16 下要 168 GB，FP8 降到 84 GB，AWQ 4-bit 只要 42 GB"),
                (7, 8, "80G 卡数需求", "(cards_fp16, cards_awq4)", "FP16 至少需要 3 张 80G 显卡，而 4-bit 量化后单卡就能装下"),
                (9, 10, "显存节省比例", "saved_pct", "权重显存直接省掉 75%，但线上仍要评测复杂推理和工具调用掉点情况"),
            ],
        },
        "answer": {
            "headline": "按“精度选型 → 掉点红线 → 引擎场景矩阵”三段回答",
            "speech": "量化优先看硬件：H100/4090/L40S 优先上 FP8 W8A8，几乎无损且计算加速明显；老卡或显存卡死时选 4-bit，通常 AWQ 泛化稳、校准快，GPTQ 离线压缩极限略好。引擎选型上，通用部署首选 vLLM；Agent 多轮、大量共享前缀或强结构化 JSON 输出推荐 SGLang 的 RadixAttention；流量极其稳定、愿意投入编译维护成本压榨极限吞吐时再选 TensorRT-LLM。",
            "points": [
                "明确区分权重+激活量化（FP8/INT8）与仅权重量化（AWQ/GPTQ W4A16）",
                "强调量化上线前必测 Agent 工具调用、长文本和数学指标是否掉点",
                "用一句话记住三引擎：vLLM 通用、SGLang 前缀/JSON、TRT-LLM 极限性能",
            ],
            "code": (
                "# 选型速记\n"
                "engine = {\n"
                "    '通用快上': 'vLLM',\n"
                "    '多轮Agent/JSON': 'SGLang (RadixAttention)',\n"
                "    '极限低延迟固定硬件': 'TensorRT-LLM',\n"
                "}"
            ),
        },
        "follow1": {
            "q": "W4A16 量化在 Prefill 和 Decode 阶段分别能不能提速？",
            "a": "Decode 阶段能明显提速，因为 Decode 是显存带宽受限，权重体积小 4 倍读取快很多；但 Prefill 是计算受限，反量化成 FP16 做矩阵乘反而有额外开销，可能收益不大甚至略慢。若想双阶段加速需用 W8A8（FP8/SmoothQuant）。",
            "code": (
                "# W4A16: 省带宽利好 Decode；W8A8 FP8: 利好 Prefill + Decode\n"
                "assert bottleneck == 'memory_bandwidth'  # W4A16 最佳区"
            ),
        },
        "follow2": {
            "q": "对 Agent 模型做 4-bit 量化时，最容易先坏掉的是哪类能力？",
            "a": "最先掉点通常是长上下文大海捞针、严格 JSON/工具参数格式、多步数学计算和罕见实体引用。工程上常用保护敏感层（如 LM Head、Embedding、Attention 输出层保留 FP16）加上业务真实日志做校准集（Calibration Set）来缓解。",
            "code": (
                "# 校准集应覆盖真实 Agent 多轮/工具调用分布，而非纯维基百科\n"
                "calib_data = sample_prod_traces(n=512, include_tools=True)"
            ),
        },
    },
    {
        "id": "E04",
        "title": "多模型路由与成本分层",
        "question": "怎么设计多模型路由（Model Router），在不降体验的前提下把 Token 成本砍掉一半以上？",
        "tags": ["模型路由", "成本优化", "级联降本", "SLA"],
        "diagram": "flow",
        "diagram_opts": ["规则/分类路由", "置信度级联", "预算动态降档"],
        "nowcoder": "AI 应用架构与降本必问",
        "intuition": {
            "headline": "像医院分诊台：感冒去社区诊所，疑难杂症才挂主任专家号",
            "analogy": "线上 80% 的问题其实是打招呼、改写润色、简单分类和查 FAQ，全丢给最贵的大模型就像让心外科院士天天量体温。在入口设一个极便宜的分诊台（规则+小分类器），简单的直接派给 0.15 元的轻量模型，复杂的才升级给旗舰模型，体验几乎不变，账单直接砍半。",
            "speech": "感性上把多模型路由想成医院分诊台。如果每个咳嗽发烧都挂专家号，医院不仅破产而且排队排死。线上 Agent 请求里大量是简单意图、摘要和参数提取，用小模型又快又便宜；只有多步推理、写代码和复杂规划才需要旗舰模型。中间加一层低延迟路由器做成本分层，既省钱又降首字延迟。",
        },
        "theory": {
            "headline": "静态规则 + 轻量分类器 + 置信度级联（Cascade）三层路由体系",
            "points": [
                "第一层确定性规则：按任务类型、上下文长度、是否含工具调用/多模态、租户等级直接分流",
                "第二层语义分类器：微调小模型（如 0.5B/BERT）或 Embedding 相似度预测请求难度分 score",
                "第三层级联升级（Cascade）：先跑小模型，用自检置信度/格式校验/工具执行报错决定是否重放给大模型",
                "闭环评估：持续抽样 1%–5% 流量做影子双跑（Shadow Eval），监控成功率、TTFT 与每单成本",
            ],
            "formula": "总成本 = p_small·C_small + p_mid·C_mid + (p_pro + p_escalate)·C_pro",
            "speech": "理性设计路由要兼顾准确性、延迟和可观测。第一层用零成本硬规则兜底，比如超长上下文直接去长窗模型，VIP 或高危动作直走强模型。第二层用低延迟分类器输出难度分，路由到 mini、mid、pro 三档。第三层做 Cascade 级联：小模型先出结果，如果 JSON 校验失败、工具报错或置信度低，再无缝升级给大模型重试。注意别让路由自身耗时太高，通常控制在 10 毫秒内。",
        },
        "code_demo": {
            "title": "E04_model_router.py",
            "code": (
                "MODELS = {\n"
                "    \"mini\": (0.15, 0.3),   # (每千token成本, 难度上限)\n"
                "    \"mid\": (0.8, 0.7),\n"
                "    \"pro\": (4.0, 1.0),\n"
                "}\n"
                "def route(score, budget_tier=\"normal\"):\n"
                "    if budget_tier == \"strict\" and score < 0.85:\n"
                "        return \"mini\"\n"
                "    for name, (_, cap) in MODELS.items():\n"
                "        if score <= cap:\n"
                "            return name\n"
                "    return \"pro\"\n"
                "reqs = [0.18, 0.25, 0.55, 0.82, 0.91]\n"
                "chosen = [route(s) for s in reqs]\n"
                "routed_cost = round(sum(MODELS[m][0] for m in chosen), 2)\n"
                "all_pro = round(len(reqs) * MODELS[\"pro\"][0], 2)\n"
                "print(chosen, routed_cost, all_pro)"
            ),
            "steps": [
                (1, 5, "三档模型定价", "list(MODELS.keys())", "定义 mini、mid、pro 三档模型，各自对应单价和能胜任的难度上限"),
                (6, 12, "难度路由策略", "route(0.55)", "难度 0.55 会命中 mid 档；若是严格控预算模式，阈值可动态上调"),
                (13, 14, "批量路由决策", "chosen", "模拟 5 条真实流量，只有最难的两条请求被分配到旗舰 pro 模型"),
                (15, 17, "成本对比收益", "(routed_cost, all_pro)", "路由后总成本 9.10，而全量打到 pro 是 20.0，直接节省超过一半预算"),
            ],
        },
        "answer": {
            "headline": "按“分层策略 → 级联兜底 → 指标闭环”答，顺带提 Prompt 缓存亲和性",
            "speech": "多模型路由一般分三层：先过硬规则（任务标签、长度、敏感度、VIP），再过毫秒级轻量分类器预测难度分流到小中大三档，最后对不确定请求做 Cascade 级联——小模型先答，校验失败或低置信度再升档大模型重试。上线后还要持续看三个指标：每千次成功任务成本、升级重试率和与全大模型基线的效果差，同时尽量保持同一多轮会话的粘性，避免反复切模型丢失 Prefix Cache。",
            "points": [
                "三层路由：硬规则 + 轻分类器 + 置信度/校验级联",
                "警惕级联二次调用带来的尾延迟与重复 Prompt 成本",
                "强调多轮会话保持模型粘性，保住前缀缓存命中率",
            ],
            "code": (
                "def smart_call(req):\n"
                "    tier = rule_route(req) or clf_route(req)\n"
                "    out = call_model(tier, req)\n"
                "    if tier != 'pro' and not validate(out):  # 级联升级\n"
                "        out = call_model('pro', req)\n"
                "    return out"
            ),
        },
        "follow1": {
            "q": "同一个多轮 Agent 对话里，每轮都动态切模型会有什么隐藏副作用？",
            "a": "第一是不同模型厂商/版本的 KV Prefix Cache 无法共享，每切一次都要全量重算历史 Prefill；第二是语气、指令遵循风格和工具参数习惯不一致，容易破坏连贯性。通常只在“会话首轮”或“明确进入子任务（如摘要/提取）”时切模型。",
            "code": (
                "# 会话主循环锁定模型，仅无状态子任务分流\n"
                "model = session.pinned_model if is_followup else route(req)"
            ),
        },
        "follow2": {
            "q": "怎么衡量你的路由器到底有没有把“该给大模型的问题”错分给小模型？",
            "a": "线上做 1%–5% 的影子流量双跑，用强模型当 Judge 或业务完成率做标签，重点统计假阴性率（FN：小模型答错但本该升档）和额外成本比，同时画出成本-质量 Pareto 曲线来微调分档阈值。",
            "code": (
                "# 影子评估记录误判率\n"
                "if random.random() < 0.02:\n"
                "    log_shadow_compare(req, small_ans, call_model('pro', req))"
            ),
        },
    },
    {
        "id": "E05",
        "title": "熔断、限流与负载均衡",
        "question": "LLM 网关如何做熔断、限流与负载均衡，避免上游抖动拖垮整个 Agent 平台？",
        "tags": ["熔断器", "令牌桶", "限流", "负载均衡"],
        "diagram": "circuit_breaker",
        "diagram_opts": ["Closed 正常放行", "Open 快速失败", "Half-Open 试探恢复"],
        "nowcoder": "高可用网关工程必考",
        "intuition": {
            "headline": "像家庭电闸、收费站栏杆和超市多收银台分工",
            "analogy": "熔断器就是家里跳闸：上游模型疯狂报错时立刻断电（Open），直接切备用，免得一堆重试把系统彻底烧毁；等冷静几秒再放 1 条试探流量（Half-Open）。限流是高速入口按 Token/分发放行的令牌桶，防突发洪峰压垮下游。负载均衡则是把请求分给多个模型副本，谁排队短、谁命中前缀缓存就优先派给谁。",
            "speech": "感性上这是网关的三道防线。限流像闸机，同时管住请求数 RPM 和 Token 数 TPM，不让一个大客户吃光全平台配额。熔断像电闸，某个上游持续超时或 5xx 就果断断开，不再让几百个线程排队等死；过几秒进入半开状态放几条试探成功再合闸。负载均衡则不能只做简单轮询，LLM 场景要考虑在途 Token 数、副本延迟和前缀缓存亲和性。",
        },
        "theory": {
            "headline": "令牌桶/滑动窗口双维限流 + 三态熔断器 + Cache-Aware 负载均衡",
            "points": [
                "双维度限流：按租户/用户做 RPM（请求数）+ TPM（输入预估+输出回填 Token）滑动窗口或令牌桶限流",
                "熔断三态：CLOSED（正常）→ 失败率/连续超时达阈值 → OPEN（快速失败/切备）→ 冷却后 HALF_OPEN（放行探针）",
                "LLM 负载均衡：优先 Least-In-Flight-Tokens / P2C（Power of Two Choices），并兼顾 Prefix Cache 路由亲和",
                "重试必须加指数退避 + 随机抖动（Full Jitter）+ 仅重试幂等错误（429/502/503/超时）+ 总预算上限",
            ],
            "formula": "backoff = random(0, min(cap, base × 2^attempt))",
            "speech": "理性实现里，LLM 限流跟传统 API 最大的区别在于单个请求消耗方差极大，一次 100 Token 和一次 100K Token 完全不同，所以必须按 TPM 加预扣后多退少补来限流。熔断器维护 CLOSED、OPEN、HALF_OPEN 三态，注意要同时统计错误率和超时率。负载均衡推荐最少在途 Token 加上前缀哈希亲和，尽量让同系统提示词的请求落到同一组副本，大幅提升 KV Cache 命中率。",
        },
        "code_demo": {
            "title": "E05_circuit_breaker.py",
            "code": (
                "class Breaker:\n"
                "    def __init__(self, limit=2):\n"
                "        self.state, self.fails, self.limit = \"CLOSED\", 0, limit\n"
                "    def record(self, ok):\n"
                "        if ok:\n"
                "            self.fails, self.state = 0, \"CLOSED\"\n"
                "        else:\n"
                "            self.fails += 1\n"
                "            if self.fails >= self.limit:\n"
                "                self.state = \"OPEN\"\n"
                "cb = Breaker(limit=2)\n"
                "cb.record(False)\n"
                "s1 = cb.state\n"
                "cb.record(False)\n"
                "s2 = cb.state\n"
                "cb.record(True)\n"
                "print(s1, s2, cb.state)"
            ),
            "steps": [
                (1, 10, "熔断器状态机", "Breaker.__name__", "维护失败计数与状态；失败达到阈值切 OPEN，成功则清零回到 CLOSED"),
                (11, 13, "单次失败未触发", "s1", "偶发抖动失败 1 次时仍保持 CLOSED，避免过度敏感频繁抖动"),
                (14, 15, "连续失败熔断", "s2", "第 2 次失败达到阈值，立刻跳闸为 OPEN，后续流量直接快速失败或切备"),
                (16, 17, "探测成功恢复", "cb.state", "冷却后放行探测请求成功，熔断器自动复位，恢复主通道流量"),
            ],
        },
        "answer": {
            "headline": "三道防线各补一个 LLM 特有细节：TPM 预扣、三态冷却、前缀亲和",
            "speech": "LLM 网关的稳定性靠限流、熔断、负载均衡协同。限流要同时做 RPM 和 TPM，因为单请求 token 方差太大，通常预估输入+max_tokens 预扣、流式结束后按真实用量回补。熔断器用 Closed/Open/Half-Open 三态，防雪崩且支持自动探活恢复。负载均衡不能只轮询，而要按在途 Token 数结合 Prefix Cache 哈希亲和做路由，既防长请求压垮单节点又保住缓存命中。重试一定要加退避和 Jitter。",
            "points": [
                "限流强调 RPM + TPM 令牌桶预扣回补机制",
                "熔断强调三态转移与 Retry Budget 防重试风暴",
                "负载均衡强调 Least-In-Flight 与 Prefix Affinity 权衡",
            ],
            "code": (
                "# 重试防风暴：指数退避 + Full Jitter\n"
                "def backoff_sec(attempt, base=0.5, cap=8.0):\n"
                "    return random.uniform(0, min(cap, base * (2 ** attempt)))"
            ),
        },
        "follow1": {
            "q": "分布式多实例网关场景下，熔断器和限流器的状态放哪里？",
            "a": "限流计数器需要跨实例全局一致，通常放 Redis（Lua 脚本保证原子扣减）+ 本地短窗微批汇总减少 RTT；熔断状态建议每个网关实例本地维护一份滚动窗口，避免 Redis 自身抖动导致全站无法熔断，或者结合服务网格/Envoy 做统一熔断。",
            "code": (
                "# Redis Lua 原子检查与扣减令牌桶，避免竞态超发\n"
                "allowed = redis.eval(TOKEN_BUCKET_LUA, 1, key, now, cost)"
            ),
        },
        "follow2": {
            "q": "遇到上游返回 HTTP 429，网关应该立刻重试还是直接切备用厂商？",
            "a": "先看响应头 Retry-After：如果提示几十毫秒可稍等，且当前并发预算宽裕，可轻量抖动重试 1 次；如果提示几秒甚至几十秒，或者主渠道配额已耗尽，应立刻按优先级切到备用区域/备用厂商，别让用户白等。",
            "code": (
                "wait = float(resp.headers.get('Retry-After', 999))\n"
                "if wait <= 1.0 and attempt == 0: await asyncio.sleep(wait)\n"
                "else: return await call_backup(req)"
            ),
        },
    },
    {
        "id": "E06",
        "title": "降级策略、主备切换与容灾演练",
        "question": "大模型主服务挂了怎么办？怎么设计多层降级、主备切换与日常容灾演练？",
        "tags": ["降级策略", "主备切换", "容灾演练", "RTO/RPO"],
        "diagram": "circuit_breaker",
        "diagram_opts": ["主渠道直连", "跨区/跨厂商切换", "规则与缓存兜底"],
        "nowcoder": "线上稳定性与架构设计题",
        "intuition": {
            "headline": "像医院停电应急预案：先切柴油发电机，再保重症灯，最后点应急手电",
            "analogy": "主模型宕机不能直接给用户甩一个 500 白屏。好的容灾是有梯队的：第一级切同模型不同机房/云区（几乎无感）；第二级切备用厂商模型（体验略变但能答）；第三级关掉非核心增强功能（比如关闭重排、缩减多轮反思）；第四级退回到缓存答案、FAQ 模板或转人工。而且应急预案不能只在文档里，必须平时定期演练拉闸。",
            "speech": "感性上把降级容灾想成医院应急电源。主网一停，零点几秒切到备用机房或备用模型供应商，用户几乎感觉不到；如果所有大模型都紧绷，就主动砍掉非核心开销，比如关掉反思轮次、缩短检索条数、跳过摘要；实在扛不住，退回精确缓存、规则模板或者引导稍后重试。最关键的是平时就要做演练，不然真出事时才发现备用 Key 过期了。",
        },
        "theory": {
            "headline": "分级降级（有损保核心）+ 主动/被动双切换 + 定期混沌演练验证",
            "points": [
                "L0→L3 分级降级：同模型跨区主备 → 异构备用模型（含 Prompt 适配层）→ 简化流程（关思考/减工具）→ 缓存/规则兜底",
                "流式半途失败处理：首字前可无感重放切备；一旦已向用户吐出部分文本，不可静默拼另一模型，需显式提示或续写校验",
                "备用通道要保持日常保活流量（如 1%–5%），防止配额未开、鉴权过期、冷启动慢或协议不兼容",
                "容灾演练（Chaos/GameDay）：定期注入 504、429、高延迟、证书失效，验证 RTO/RPO 与告警触达",
            ],
            "formula": "可用性串联风险高；主备并联可用性 = 1 - (1 - A_1)(1 - A_2)",
            "speech": "理性设计主备容灾有三个常被忽略的深坑。第一，异构厂商切换必须有统一抽象层和回归集，别指望同一份复杂 JSON 工具 Prompt 切到另一家模型还 100% 兼容。第二，流式输出要区分首字前和首字后：首字前出错直接透明切备；首字后断流不能偷偷把两个模型输出拼成半截怪物。第三，备用通道必须常年带一小股真实流量保温，并按季度做演练，验证监控、切换开关和回切流程。",
        },
        "code_demo": {
            "title": "E06_failover_degrade.py",
            "code": (
                "def call_provider(name):\n"
                "    if name == \"primary\":\n"
                "        raise TimeoutError(\"primary 504\")\n"
                "    if name == \"backup\":\n"
                "        return {\"ok\": True, \"source\": \"backup\"}\n"
                "    return {\"ok\": True, \"source\": \"rule_fallback\"}\n"
                "def invoke_with_fallback(chain):\n"
                "    errors = []\n"
                "    for node in chain:\n"
                "        try:\n"
                "            return call_provider(node), errors\n"
                "        except Exception as e:\n"
                "            errors.append(f\"{node}:{type(e).__name__}\")\n"
                "    return {\"ok\": False}, errors\n"
                "res, errs = invoke_with_fallback([\"primary\", \"backup\", \"cache\"])\n"
                "degrade_level = \"L1_BACKUP\" if res[\"source\"] == \"backup\" else \"L2_RULE\"\n"
                "print(res, errs, degrade_level)"
            ),
            "steps": [
                (1, 6, "模拟多级通道", "call_provider('backup')['source']", "主通道抛 504 超时，备用通道正常返回，兜底通道返回规则结果"),
                (7, 14, "顺序容灾切换", "callable(invoke_with_fallback)", "按优先级依次尝试，捕获异常并记录失败链路供日志与告警归因"),
                (15, 15, "主备自动切流", "(res, errs)", "主通道超时后自动无缝切到 backup，错误轨迹里保留了 primary:TimeoutError"),
                (16, 17, "降级等级标记", "degrade_level", "把当前降级层级打进响应头与指标，方便观测面板实时显示有损比例"),
            ],
        },
        "answer": {
            "headline": "按“四级降级梯队 + 流式前后区分 + 保温演练”结构化作答",
            "speech": "我把容灾降级做成四级梯队：同模型跨区域主备、异构备用模型、关闭高耗能特性（如多轮反思和长检索），以及缓存/规则/人工兜底。工程细节上重点抓三件事：一是首字前透明切换、首字后断流不硬拼；二是备用模型平时保持 1%–5% 保活流量并跑定期回归，防止 Key 过期或协议漂移；三是每季度做故障注入演练，实测切换耗时 RTO、告警及时性和恢复后防抖回切。",
            "points": [
                "给出 L0→L3 清晰降级梯队，强调保核心链路",
                "区分 TTFT 前切换 vs 流式半途失败的处理边界",
                "强调备用通道日常保活与定期故障注入演练",
            ],
            "code": (
                "CHAIN = ['primary-east', 'primary-west', 'backup-vendor', 'faq-cache']\n"
                "# 首字前可透明切换；已输出首字后改为发 error/retry 事件\n"
                "if not first_token_sent:\n"
                "    return await failover(CHAIN[1:], req)"
            ),
        },
        "follow1": {
            "q": "主通道刚恢复时，为什么不能一瞬间把 100% 流量全切回去？",
            "a": "容易发生“二次击穿”（惊群回切）：刚恢复的主服务缓存冷、连接池未预热、可能只好了部分实例，全量灌入立刻又打挂。正确做法是渐进式回切（如 10%→30%→100%），每档观察数分钟错误率和 P99 延迟。",
            "code": (
                "# 渐进回切阶梯，避免主通道二次打挂\n"
                "for pct in (10, 30, 60, 100):\n"
                "    set_weight('primary', pct); verify_slo(window='3m')"
            ),
        },
        "follow2": {
            "q": "做容灾演练最怕影响线上真实用户，怎么安全开展？",
            "a": "先在预发/影子环境跑全量注入，再在生产环境对内部白名单账号或极小比例（如 1%）流量开启故障注入标签（Header 染色），明确回滚负责人和一键熔断开关，演练后输出复盘记录修复未暴露的配置或告警盲区。",
            "code": (
                "# 仅对染色流量注入故障，零影响普通用户\n"
                "if req.headers.get('X-Chaos-Drill') == 'primary-504':\n"
                "    raise TimeoutError('simulated 504')"
            ),
        },
    },
    {
        "id": "E07",
        "title": "Redis 语义缓存与精确缓存分层",
        "question": "如何用 Redis 做精确缓存和语义缓存分层？语义缓存有哪些误命中风险？",
        "tags": ["Redis", "语义缓存", "精确缓存", "误命中"],
        "diagram": "cache_layer",
        "diagram_opts": ["L1 精确哈希", "L2 向量语义", "未命中回源 LLM"],
        "nowcoder": "RAG/Agent 降本加速高频",
        "intuition": {
            "headline": "像前台记账本：一字不差直接抄答案，意思差不多再翻相似索引",
            "analogy": "有人问“怎么退货”，直接查 Redis 字符串哈希表（L1 精确缓存），1 毫秒就能返答案。下一个人换了个说法问“货不满意咋退”，字符不一样哈希查不到，这时候去 L2 语义缓存里算向量相似度，发现跟“怎么退货”相似度 0.96，也能秒回。但要特别小心“我要退 100 块”和“我要退 1000 块”——长得很像但绝不能瞎复用！",
            "speech": "感性上把缓存分成两层。第一层是 L1 精确缓存，就像字典精确查词，规范化后的文本加上模型版本做哈希，毫秒级命中、零误伤。第二层是 L2 语义缓存，用 Redis Stack 存问题的向量，问法不同但意思一样也能命中。但它有个致命坑：否定词、数字、时间、权限域哪怕差一点，向量依然很像，所以必须卡高阈值加过滤条件。",
        },
        "theory": {
            "headline": "L1 Hash 精确匹配 + L2 向量相似度检索 + 租户/版本/实体的强隔离键",
            "points": [
                "L1 精确缓存 Key = tenant + model_ver + prompt_ver + tools_hash + norm_query，防串租户和版本陈旧",
                "L2 语义缓存（RedisVL/RediSearch HNSW）：按向量余弦相似度命中，阈值通常卡 0.92–0.97",
                "高危误命中场景：否定词（能否/不能）、数字金额日期、个人账户状态、实时性问题（今天/最新）",
                "失效策略：TTL 分级 + 知识库更新按 doc_id/tag 批量失效；仅缓存稳定无副作用的问答，不缓存带状态工具结果",
            ],
            "formula": "平均延迟 = h1·t1 + (1-h1)·h2·t2 + (1-h1)(1-h2)·t_llm",
            "speech": "理性设计双层缓存重点盯四件事。第一，缓存键必须带上租户 ID、权限域、模型版本和系统提示词版本，防止隐私泄露或改了 Prompt 还吐旧答案。第二，语义缓存要走高阈值加前置元数据过滤，含否定词、动态数字、时间敏感词或个性化查询直接跳过 L2。第三，写入端设置合理 TTL 并绑定文档版本标签，知识库更新立即失效。第四，对缓存写入做异步非阻塞，别拖慢主响应路径。",
        },
        "code_demo": {
            "title": "E07_layered_cache.py",
            "code": (
                "from math import sqrt\n"
                "exact_cache = {\"退货流程是什么\": \"7天无理由退货\"}\n"
                "vec_cache = [(\"退款多久到账\", [0.9, 0.1], \"1-3个工作日\")]\n"
                "def cosine(a, b):\n"
                "    na = sqrt(sum(x*x for x in a))\n"
                "    nb = sqrt(sum(y*y for y in b))\n"
                "    return round(sum(x*y for x, y in zip(a, b)) / (na * nb), 3)\n"
                "def query_cache(text, emb, th=0.92):\n"
                "    if text in exact_cache:\n"
                "        return \"L1_EXACT\", exact_cache[text]\n"
                "    for q, v, ans in vec_cache:\n"
                "        if cosine(emb, v) >= th:\n"
                "            return \"L2_SEMANTIC\", ans\n"
                "    return \"MISS_LLM\", None\n"
                "r1 = query_cache(\"退货流程是什么\", [0.0, 1.0])\n"
                "r2 = query_cache(\"多久能收到退款\", [0.95, 0.05])\n"
                "r3 = query_cache(\"今天天气如何\", [0.1, 0.9])\n"
                "print(r1, r2, r3)"
            ),
            "steps": [
                (1, 7, "余弦相似度", "cosine([0.95, 0.05], [0.9, 0.1])", "实现标准余弦相似度，归一化长度后两个同义问法的向量相似度高达 0.998"),
                (8, 14, "双层查询逻辑", "callable(query_cache)", "先走极快的 L1 精确哈希，未命中再算向量查 L2 语义缓存，全未命中才回源"),
                (15, 16, "L1 与 L2 命中", "(r1, r2)", "完全相同的提问命中 L1_EXACT；换种问法的退款提问命中 L2_SEMANTIC"),
                (17, 18, "未命中回源模型", "r3", "无关问题相似度远低于 0.92，安全返回 MISS_LLM 回源大模型生成"),
            ],
        },
        "answer": {
            "headline": "L1/L2 分层结构 + 缓存键隔离 + 语义误命中防护清单",
            "speech": "我用 Redis 做两层缓存：L1 是规范化文本+租户+模型/Prompt 版本哈希的精确缓存，毫秒命中、零误伤；L2 是 RediSearch 向量索引做的语义缓存，余弦阈值通常卡在 0.92 到 0.97。为防误命中，我加三条护栏：一是在进 L2 前先过滤否定词、数字/日期和实时性问题；二是严控租户和权限标签防止跨用户串答案；三是把文档版本号纳入索引，知识库更新时按版本淘汰。",
            "points": [
                "明确 L1 精确键必须含 tenant/model/prompt_version",
                "讲清 L2 语义缓存对数字、否定词、时效性的误命中风险",
                "补充知识更新失效与不缓存有副作用工具调用的原则",
            ],
            "code": (
                "def make_l1_key(tenant, model_ver, prompt_ver, query):\n"
                "    norm = ' '.join(query.strip().lower().split())\n"
                "    return f'llm:l1:{tenant}:{model_ver}:{prompt_ver}:{sha1(norm)}'"
            ),
        },
        "follow1": {
            "q": "“支持退货吗”和“不支持退货吗”向量相似度往往很高，语义缓存怎么拦住？",
            "a": "单靠通用 Embedding 很难区分否定极性。工程上可以：1) 先抽关键槽位/实体/否定词做前置元数据硬匹配（不一致直接 MISS）；2) 提高阈值并加一个极轻量的 Cross-Encoder/小判别器做二次复核；3) 对高敏业务问题仅允许 L1 精确缓存。",
            "code": (
                "# 前置槽位/否定词一致性硬校验\n"
                "if extract_neg_and_nums(q_new) != extract_neg_and_nums(q_cached):\n"
                "    return 'MISS_LLM', None"
            ),
        },
        "follow2": {
            "q": "遇到热点问题缓存同时过期，大量请求打穿到 LLM 怎么办？",
            "a": "这是缓存击穿/雪崩问题。解法是：1) TTL 加随机抖动避免集中过期；2) 回源前加分布式互斥锁（Singleflight/SETNX），同一 Key 只有一个请求打给模型，其他短暂等待或读取略旧的 stale 值（Stale-While-Revalidate）。",
            "code": (
                "# TTL 随机抖动 + Singleflight 防止热点并发打穿\n"
                "ttl = base_ttl + random.randint(-60, 60)"
            ),
        },
    },
    {
        "id": "E08",
        "title": "消息队列、异步任务调度与公平队列",
        "question": "长耗时 Agent 任务为什么要走消息队列？多租户场景怎么防止大客户饿死小客户？",
        "tags": ["消息队列", "异步调度", "公平队列", "幂等"],
        "diagram": "queue_sched",
        "diagram_opts": ["VIP/Free 分队列", "加权轮询 WRR", "死信与幂等重试"],
        "nowcoder": "后台异步架构高频题",
        "intuition": {
            "headline": "像银行叫号机：不能让一个办 50 张卡的大户占死唯一窗口",
            "analogy": "一个深度调研 Agent 可能要跑 3 分钟，同步 HTTP 早就超时断开了。放进消息队列就像先给客户发个排队小票，后台 Worker 慢慢办完再推送结果。如果只有一个先来先得的大队列，大客户一口气提交 1000 个任务，小客户得等到明天。拆成分租户队列并用加权轮询（VIP 一次取 2 单、普通一次取 1 单），大户快、小户也绝不会饿死。",
            "speech": "感性上把长任务想象成银行大额业务。让 HTTP 连接干等三分钟肯定不行，先丢进消息队列返回任务 ID，后台消费慢慢做。为了不让某个大客户一次性灌进几千单把普通用户堵死，不能用一根大管子排队，而是按租户或优先级拆成多条子队列，用加权轮询调度，大户优先但小户每一轮都能稳定分到窗口，彻底避免饥饿。",
        },
        "theory": {
            "headline": "队列解耦削峰 + DRR/WRR 公平调度 + 至少一次投递下的幂等消费",
            "points": [
                "同步转异步：入口快速返回 task_id，状态机持久化（PENDING→RUNNING→DONE/FAILED），支持轮询或 WebHook/SSE",
                "公平队列：按 tenant_id/tier 分虚拟队列，采用 WRR（加权轮询）或 DRR（赤字轮询）防止大租户垄断与饥饿",
                "可靠性三件套：消费端幂等键（防重复扣费/发邮件）、可见性超时/心跳续租、超限重试转 DLQ 死信队列",
                "削峰与背压：队列长度超阈值时触发准入拒绝或动态扩缩 Worker，而非无限堆积 OOM",
            ],
            "formula": "租户期望份额 = w_i / Σw_j （在非空活跃租户集合内动态分配）",
            "speech": "理性设计异步任务系统重点解决三个问题。第一是解耦与削峰，把分钟级长任务变成可观测状态机，用 Redis Streams、RabbitMQ 或 Kafka 承接突发流量。第二是多租户公平性，单队列 FIFO 和纯静态高优先级都会造成饥饿，线上一般按租户配 WRR 或 DRR 公平调度，并限制单租户最大并发槽位。第三是消息可靠性：大多数 MQ 是至少一次投递，Worker 必须做幂等校验，失败按退避重试，超过上限进死信队列告警。",
        },
        "code_demo": {
            "title": "E08_fair_queue.py",
            "code": (
                "from collections import deque\n"
                "queues = {\"vip\": deque([\"v1\", \"v2\"]), \"free\": deque([\"f1\", \"f2\", \"f3\", \"f4\"])}\n"
                "weights = [(\"vip\", 2), (\"free\", 1)]\n"
                "order = []\n"
                "while any(queues.values()):\n"
                "    for tier, w in weights:\n"
                "        for _ in range(w):\n"
                "            if queues[tier]:\n"
                "                order.append(queues[tier].popleft())\n"
                "first_wave = order[:3]\n"
                "free_starved = \"f1\" not in first_wave\n"
                "print(order, first_wave, free_starved)"
            ),
            "steps": [
                (1, 3, "多租户队列与权重", "weights", "把 VIP 和普通任务拆成独立双端队列，权重设为 2 比 1"),
                (4, 9, "加权轮询出队", "order", "循环按权重取任务，空队列直接跳过，保证算力不空转"),
                (10, 10, "首轮配额分布", "first_wave", "前三单依次是 v1、v2、f1，VIP 享受更快速度的同时普通任务也没被挡死"),
                (11, 12, "防饿死校验", "free_starved", "free_starved 为 False，验证了首轮即有普通租户获得调度"),
            ],
        },
        "answer": {
            "headline": "异步解耦状态机 + WRR/DRR 公平防饥饿 + 幂等与 DLQ",
            "speech": "长耗时 Agent 任务进 MQ 是为了解耦 HTTP 超时、削峰填谷和故障重试。多租户防饿死我用两招：一是按租户分逻辑队列做加权轮询 WRR 或考虑任务大小的 DRR，避免单一租户垄断 Worker 或低优队列永远饿死；二是叠加单租户在途并发上限。消费端按 At-Least-Once 设计，靠幂等键防重入、心跳续租防假死、指数退避重试超限进 DLQ 死信队列。",
            "points": [
                "解释为什么不用单 FIFO 队列或纯绝对优先级队列",
                "讲清 WRR 权重分配与单租户并发配额双重保护",
                "强调消费端幂等键 + 可见性超时 + DLQ 兜底",
            ],
            "code": (
                "# Worker 幂等消费骨架\n"
                "if not db.try_acquire_idempotency(task.idempotency_key):\n"
                "    return ack(msg)  # 重复投递直接确认\n"
                "run_agent(task); db.mark_done(task.id); ack(msg)"
            ),
        },
        "follow1": {
            "q": "Redis Streams、RabbitMQ 和 Kafka 怎么为 Agent 异步任务选型？",
            "a": "轻量中小规模、团队已有 Redis 时用 Redis Streams 最省心（注意持久化和消费组）；需要复杂路由、优先级、延迟重试和死信语义选 RabbitMQ；超大吞吐事件日志、需要多下游回溯重放选 Kafka（但 Kafka 本身不擅长单条消息延迟重试和精细优先级）。",
            "code": (
                "# 选型速记\n"
                "mq_choice = {'轻快省事': 'Redis Streams', '任务路由/DLQ': 'RabbitMQ', '海量事件回放': 'Kafka'}"
            ),
        },
        "follow2": {
            "q": "如果一个任务消耗 3 分钟，消费到一半 Worker Pod 被 K8s 杀掉了怎么办？",
            "a": "Agent 每执行完一个关键节点（Step）就持久化 Checkpoint 到数据库或对象存储，并配合队列可见性超时续租。新 Worker 接管重投消息时，读取最新 Checkpoint 从断点续跑，并跳过已标记幂等完成的外部副作用工具调用。",
            "code": (
                "# 断点续跑：从上次完成的 step 恢复\n"
                "state = db.load_checkpoint(task.id) or init_state(task)\n"
                "for step in remaining_steps(state): ..."
            ),
        },
    },
    {
        "id": "E09",
        "title": "SSE 长连接管理、事件协议与取消传播",
        "question": "为什么大模型流式输出大多选 SSE 而不是 WebSocket？怎么管理长连接与取消传播？",
        "tags": ["SSE", "长连接", "AbortController", "取消传播"],
        "diagram": "sse_stream",
        "diagram_opts": ["事件帧协议", "心跳与代理配置", "端到端取消传播"],
        "nowcoder": "流式交互工程必考题",
        "intuition": {
            "headline": "像单向广播电台，用户一点“停止生成”必须立刻把后台电闸也拉掉",
            "analogy": "大模型吐字是典型的“用户说一句、模型往回流一长串”，SSE 就是一条走标准 HTTP 的单向广播线，天生能过各种网关防火墙，浏览器自带断线重连。最关键的坑在“取消”：用户点停止或直接关掉网页，如果后台没收到信号，模型还在那傻傻吐完两千个字，白烧钱又占显卡。",
            "speech": "感性上 SSE 就像 HTTP 上的单向广播。比起双向的 WebSocket，它协议极简、穿透代理省事、天然带 id 和重连机制，非常适合一问一答的流式生成。不过实战里有两个大坑：一是 Nginx 或负载均衡默认缓冲和 60 秒超时会把流掐断；二是用户关标签页或点停止按钮时，必须把取消信号一路从前端传到网关再传到推理引擎，立刻止损省钱。",
        },
        "theory": {
            "headline": "标准化文本帧协议 + 禁缓冲/心跳保活 + 端到端 Cancel Signal 传播",
            "points": [
                "SSE 帧格式：id / event / data / retry 字段，双换行 \\n\\n 分隔；业务事件常用 meta/delta/tool/usage/error/done",
                "网关关键配置：Content-Type: text/event-stream、X-Accel-Buffering: no、关闭压缩缓冲、每 15s 发注释心跳 ': ping'",
                "端到端取消传播：前端 AbortController → 网关监听 disconnect → cancel 协程 & 上游 HTTP abort → vLLM 释放 KV Block",
                "优雅停机：收到 SIGTERM 时先摘流量、给存量流留 drain 窗口，超时后下发可续传 error/retry 事件",
            ],
            "formula": "无效浪费 Token = Σ(取消时刻至上游真正 abort 之间的生成长度)",
            "speech": "理性看，SSE 协议本身只有四个字段，但线上工程要设计清晰的语义事件，比如 meta 带 trace_id、delta 带增量文本、tool_call 标工具状态、usage 报累计用量、done 显式收尾。保活靠每 15 秒发一次冒号心跳帧，同时必须在 Nginx 关闭 proxy_buffering。取消传播要做成全链路闭环：前端 abort 或 TCP 断开，后端监听 request.is_disconnected 立刻取消上游请求，让 vLLM 回收 KV Cache 停止计费。",
        },
        "code_demo": {
            "title": "E09_sse_protocol.py",
            "code": (
                "def fmt_sse(event, data, eid):\n"
                "    return f\"id: {eid}\\nevent: {event}\\ndata: {data}\\n\\n\"\n"
                "chunks = [\"你好\", \"，我是\", \"助手\"]\n"
                "cancel_at = 2\n"
                "sent, cancelled = [], False\n"
                "for idx, tok in enumerate(chunks, 1):\n"
                "    if idx > cancel_at:\n"
                "        sent.append(fmt_sse(\"cancelled\", \"client_abort\", idx))\n"
                "        cancelled = True\n"
                "        break\n"
                "    sent.append(fmt_sse(\"delta\", tok, idx))\n"
                "if not cancelled:\n"
                "    sent.append(fmt_sse(\"done\", \"[DONE]\", len(chunks) + 1))\n"
                "print(len(sent), sent[-1].splitlines()[1])"
            ),
            "steps": [
                (1, 2, "SSE 协议格式", "fmt_sse('ping', 'ok', 0).strip()", "标准 SSE 帧以双换行结束，id 字段用于断线重连时携带 Last-Event-ID"),
                (3, 5, "输入分片与取消", "cancel_at", "模拟共 3 个分片，但客户端在第 2 个分片后触发取消"),
                (6, 11, "流式推送与中止", "len(sent)", "检测到取消信号立即停止迭代上游流，并输出 cancelled 结束事件"),
                (12, 14, "末帧事件状态", "sent[-1].splitlines()[1]", "末帧明确标记 event: cancelled，不会误发正常的 done 帧"),
            ],
        },
        "answer": {
            "headline": "协议选型原因 + 三项网关坑 + 端到端取消传播链路",
            "speech": "LLM 流式首选 SSE 是因为单向推送天然匹配一问多吐、基于 HTTP/2 多路复用兼容性强、自带 id 断线重连，开发运维比 WebSocket 轻得多；只有实时语音双工才上 WebSocket。工程上重点抓三件事：规范化 event 协议区分 delta/tool/usage/done、Nginx 禁缓冲加 15 秒心跳防断链、以及端到端取消传播——用户断开后立刻 abort 上游连接，回收 GPU KV Cache 并停止无谓扣费。",
            "points": [
                "SSE vs WebSocket 边界：单向流选 SSE，实时双工语音选 WS",
                "列出代理坑：proxy_buffering off、gzip off、定期心跳防 idle timeout",
                "讲清 AbortController → 网关 → 上游 LLM 引擎的取消止损链路",
            ],
            "code": (
                "async def stream_gen(req, upstream):\n"
                "    try:\n"
                "        async for ev in upstream:\n"
                "            if await req.is_disconnected(): break\n"
                "            yield fmt_sse(ev.type, ev.payload, ev.seq)\n"
                "    finally:\n"
                "        await upstream.aclose()  # 立即通知上游释放算力"
            ),
        },
        "follow1": {
            "q": "HTTP/1.1 下浏览器对同域名 SSE 并发连接数有限制，怎么解决？",
            "a": "HTTP/1.1 每个域名默认最多 6 条并发连接，多开几个聊天标签页就会互相卡死。最优解是全站开启 HTTP/2（单条 TCP 连接多路复用上百条流）；如果受限于老网关，可拆分静态子域名或仅保持当前激活标签页长连接。",
            "code": (
                "# Nginx 开启 HTTP/2 解决 6 连接上限\n"
                "listen 443 ssl http2;\n"
                "proxy_buffering off;"
            ),
        },
        "follow2": {
            "q": "浏览器自带的 EventSource 不能发 POST 请求也不能自定义 Authorization 头，线上怎么调？",
            "a": "线上几乎都用 fetch + ReadableStream（或 @microsoft/fetch-event-source）自己按双换行解析 SSE 帧。这样既能发带大 Body 的 POST 请求、带 Bearer Token 请求头，又能直接挂载 AbortController 精确控制取消和重试退避。",
            "code": (
                "// 前端主流做法：fetch + AbortController\n"
                "const ac = new AbortController();\n"
                "const res = await fetch('/chat/stream', { method:'POST', signal:ac.signal, headers });"
            ),
        },
    },
    {
        "id": "E10",
        "title": "跨服务流式顺序、断流续传与多端合并渲染",
        "question": "流式响应经过多层微服务、弱网断流或多端同时打开时，怎么保证不乱序、不丢字、不重复渲染？",
        "tags": ["seq 保序", "断流续传", "Last-Event-ID", "多端合并"],
        "diagram": "sse_stream",
        "diagram_opts": ["seq 缓冲重排", "Last-Event-ID 续传", "多端同源游标"],
        "nowcoder": "分布式流式深水区追问",
        "intuition": {
            "headline": "像拼带编号的连环画：邮差走不同路线先到后到，按页码摆好绝不错乱",
            "analogy": "数据流穿过模型、审核、网关、CDN 就像多辆快递车同时送漫画页。万一第 3 页堵车，第 4 页先到了，客户端不能急着印出来，要先放进小抽屉（缓冲窗口）等第 3 页到了再一起按顺序摊开。地铁断网重连时，告诉服务器“我刚才看到第 4 页”，服务端从缓存账本里把第 5 页之后补发回来，手机和电脑两端看同一条会话也能对齐进度。",
            "speech": "感性上只要记住两个锚点：全局递增的 seq 序号，和服务端短期缓存的事件日志。不管中间服务怎么并发加工，每个增量分片带上单调递增的 seq。客户端遇到跳号先暂存缓冲，缺口补齐再刷屏；收到重复 seq 直接丢掉。遇到地铁断网，重连时把 last_seq 当作游标传上去，服务端从 Redis Stream 补发缺失分片，手机和网页多端同步也能共用同一份事件流。",
        },
        "theory": {
            "headline": "单调 seq 编号 + 客户端重排窗口 + 服务端有界事件日志实现至少一次下的精确渲染",
            "points": [
                "保序机制：由单一源头（Session Writer）分配严格递增 seq（如 1,2,3…），客户端按期望值 last_seq+1 顺序刷出",
                "幂等去重：seq ≤ last_seq 的迟到重复包直接丢弃，解决重传/双路推送导致的文字重复拼接",
                "断流续传：服务端把每条流写入 Redis Stream（短 TTL），重连凭 Last-Event-ID/after_seq 补发差量并无缝衔接实时流",
                "多端合并：PC 与移动端订阅同一条 session 事件日志，已完结轮次直接拉快照，进行中轮次用 snapshot_seq + delta 游标无缝拼接",
            ],
            "formula": "客户端渲染状态 = snapshot(seq=k) ⊕ { e | e.seq > k, 按 seq 升序且去重 }",
            "speech": "理性看，跨服务流式一致性靠“单写者定序 + 日志回放 + 快照加增量”。不能依赖 TCP 保序，因为一旦跨越 MQ、异步审核或断线重连，边界就会被打破。把所有事件按单调递增 seq 写进有界日志比如 Redis Stream，断线重连先按 after_seq 回放缺失区间再接上实时订阅。多端合并渲染时先拉取截至第 k 帧的完整快照，再订阅大于 k 的增量事件，彻底消灭闪烁、丢字和重复。",
        },
        "code_demo": {
            "title": "E10_stream_reorder.py",
            "code": (
                "incoming = [(2, \"世界\"), (1, \"你好\"), (4, \"！\"), (2, \"重复\"), (3, \"呀\")]\n"
                "def reorder(packets, last_seq=0):\n"
                "    buf, out, skipped = {}, [], 0\n"
                "    for seq, text in packets:\n"
                "        if seq <= last_seq:\n"
                "            skipped += 1\n"
                "            continue\n"
                "        buf.setdefault(seq, text)\n"
                "        while last_seq + 1 in buf:\n"
                "            last_seq += 1\n"
                "            out.append(buf.pop(last_seq))\n"
                "    return out, last_seq, skipped\n"
                "rendered, ack_seq, dup_cnt = reorder(incoming)\n"
                "joined = \"\".join(rendered)\n"
                "print(joined, ack_seq, dup_cnt)"
            ),
            "steps": [
                (1, 1, "乱序与重复包", "len(incoming)", "模拟到达顺序乱成 2,1,4,2,3，里面还夹着一个重复的第 2 包"),
                (2, 12, "重排与去重函数", "callable(reorder)", "遇到已消费的 seq 直接丢弃计数；遇到跳号先暂存 buf，缺口补齐再连续刷出"),
                (13, 13, "断流续传进度", "(ack_seq, dup_cnt)", "最终确认游标推进到 4，并准确拦截丢弃了 1 个重复分片"),
                (14, 15, "多端合并输出", "joined", "合并后的正文严格为“你好世界呀！”，顺序与去重全部正确"),
            ],
        },
        "answer": {
            "headline": "围绕“单写定序 seq → 缓冲去重 → Stream 续传 → 快照+增量多端合并”展开",
            "speech": "跨服务和多端流式一致性的核心是把流当成有序事件日志来做，而不是裸管道。源头统一分配严格递增的 seq，并同步写入带短 TTL 的 Redis Stream。客户端维护 last_seq 游标和重排缓冲：小于等于游标的重复包丢弃，跳号先缓冲等缺口补齐。弱网断流时凭 Last-Event-ID 补发差量；多端同时打开时先拉取快照记录 snapshot_seq，再无缝接上大于该序号的增量流。",
            "points": [
                "强调唯一写者分配单调递增 seq，禁止各下游自编序号",
                "客户端同时实现乱序暂存窗口（带等待超时）与重复 seq 丢弃",
                "用 snapshot_seq + delta 游标统一解决断流续传和多端合并",
            ],
            "code": (
                "# 重连续传：先回放 Redis Stream 历史差量，再切实时订阅\n"
                "history = redis.xrange(stream_key, min=f'({after_seq}', max='+')\n"
                "for eid, ev in history: yield ev\n"
                "async for ev in tail_live_stream(stream_key, after_seq=last_id): yield ev"
            ),
        },
        "follow1": {
            "q": "如果某个 seq=3 的包彻底丢了，客户端重排缓冲是不是永远卡住不动？",
            "a": "不能无限死等！重排缓冲要设最大等待时间（如 1–2 秒）或最大窗口深度。超时后客户端主动向服务端发起区间补拉请求（fetch gap seq=3..3），补不到则触发降级重新拉取当前消息全量快照覆盖修正。",
            "code": (
                "if buf and (now - gap_since > 1.5):\n"
                "    missing = await fetch_range(msg_id, last_seq + 1, min(buf) - 1)\n"
                "    # 若仍缺失则拉取服务端最新快照兜底"
            ),
        },
        "follow2": {
            "q": "回放历史日志再切到实时订阅，切换那一瞬间怎么做到既不漏事件也不重复？",
            "a": "依靠客户端按 seq 幂等去重！先开启实时订阅把新事件先缓存在内存队列，同时查询历史日志到最新游标，两段合并时用 seq 严格去重并按升序输出，这就是标准的“先订后拉 + 幂等合并”模式。",
            "code": (
                "# 先订阅缓存实时流，再拉历史区间，最后按 seq 严格去重衔接\n"
                "seen_seq = set()"
            ),
        },
    },
    {
        "id": "E11",
        "title": "流式输出安全审核与跨片敏感词拦截",
        "question": "流式吐字时一个敏感词被切成“违”和“禁词”两个 chunk 怎么办？怎么兼顾安全与首字延迟？",
        "tags": ["流式审核", "滑动窗口", "跨片拦截", "撤回替换"],
        "diagram": "sse_stream",
        "diagram_opts": ["无缓冲漏检", "尾窗保留检测", "语义复检撤回"],
        "nowcoder": "合规与流式风控高频题",
        "intuition": {
            "headline": "像安检传送带：永远把最后几个字留在镜头下，确认清白再放出去",
            "analogy": "如果你来一个字就直接放一个字给用户，敏感词“违禁词”被拆成“违”和“禁词”，你放走“违”再看见“禁词”就晚了，已经泄露出去了。解决办法是在输出口留一个小滑窗：每次新字进来先接在缓冲区尾巴上检查，只把最左边“肯定不会和后面凑成敏感词”的前缀吐出去，尾巴留着等下个字拼接核验。",
            "speech": "感性上把流式审核想成机场安检传送带。逐片单独检查一定会漏掉跨片敏感词，比如前一片是“违”，后一片是“禁词”。所以出口要扣留一个尾巴缓冲：假设最长词是 L 个字，每次只吐出倒数 L 减 1 个字之前的安全部分。这样敏感词不管被切成几片，在飞出屏幕之前都一定会完整落进安检窗里被一把拦下。",
        },
        "theory": {
            "headline": "L-1 尾窗滑动 + AC 自动机词表匹配 + 异步语义审核双轨并行",
            "points": [
                "确定性硬拦截：维护长度为 max_len-1 的尾缓冲（或 AC 自动机当前匹配状态 depth），确保跨片零漏检",
                "流结束 flush：收到 EOS 时把尾缓冲中剩余安全字符完整吐出，避免最后几个正常字吞掉",
                "语义级软审核：变体/隐喻/上下文风险靠异步小分类模型按句/按窗审核（如每 30–60 字或句号触发）",
                "事后撤回兜底：语义审核命中时下发 replace/redact 控制帧，通知前端替换已展示段落并阻断后续生成",
            ],
            "formula": "尾缓冲额外延迟 ≈ (max_pattern_len - 1) / 输出速度(字/秒)",
            "speech": "理性工程上常用“双轨审核”平衡安全和体验。快轨负责确定性词表和正则，用 AC 自动机维护跨片状态或保留最长词减一的尾缓冲——如果用 AC 自动机状态机，只有当前处于部分前缀匹配时才暂扣，正常文本甚至可以零滞留秒出！慢轨按句子或固定字数窗口异步跑轻量安全大模型，捕获隐晦违规后立刻下发 abort 和 redact 撤回事件，替换前端气泡并记入审计。",
        },
        "code_demo": {
            "title": "E11_stream_moderation.py",
            "code": (
                "def stream_filter(chunks, banned):\n"
                "    buf, out, hold = \"\", [], len(banned) - 1\n"
                "    for ch in chunks:\n"
                "        buf += ch\n"
                "        if banned in buf:\n"
                "            return True, \"\".join(out), buf\n"
                "        if len(buf) > hold:\n"
                "            out.append(buf[:-hold])\n"
                "            buf = buf[-hold:]\n"
                "    return False, \"\".join(out) + buf, \"\"\n"
                "chunks = [\"这是\", \"一段包含违\", \"禁词的\", \"回复\"]\n"
                "blocked, emitted, hit_buf = stream_filter(chunks, \"违禁词\")\n"
                "safe_ok, safe_txt, _ = stream_filter([\"正常\", \"输出\"], \"违禁词\")\n"
                "print(blocked, emitted, safe_txt)"
            ),
            "steps": [
                (1, 10, "滑窗拦截函数", "callable(stream_filter)", "每次保留长度 len(banned)-1 的尾巴缓冲，只把安全前缀放行给客户端"),
                (11, 11, "跨片敏感词样例", "chunks", "“违禁词”被故意拆进第 2 和第 3 两个分片，测试跨片检测能力"),
                (12, 12, "跨片命中并截断", "(blocked, emitted)", "blocked 为 True，已放行文本只到“这是一段包”，连“违”字都没泄露"),
                (13, 14, "正常文本放行", "(safe_ok, safe_txt)", "正常流在结束时把尾巴一起 flush 出来，完整无损地拼出“正常输出”"),
            ],
        },
        "answer": {
            "headline": "双轨架构：AC 状态机/尾窗防跨片 + 句级异步语义审核加撤回帧",
            "speech": "流式审核最大的坑是跨片拆分和延迟权衡。我用快慢双轨：快轨针对词表敏感词，用保留 max_len-1 的滑动尾缓冲，更优是用 AC 自动机维护匹配状态——平时无前缀命中时直接零滞留放行，一旦进入部分匹配才暂扣等待下一片，既不漏跨片又不拖慢正常首字。慢轨按句或固定窗异步调用轻量语义审核模型，检出隐晦风险后立刻掐断上游并给前端发 redact 撤回替换事件。",
            "points": [
                "尾缓冲长度固定为最长敏感词减 1，且 EOS 必须 flush 尾缓冲",
                "进阶优化：AC 自动机仅在部分匹配节点暂扣字符，平时零延迟",
                "语义风险靠句级异步复检 + 前端 redact 控制事件兜底",
            ],
            "code": (
                "# AC 自动机思想：仅在部分匹配时扣留暂存，否则秒放行\n"
                "if matcher.is_prefix(pending): hold_buffer(ch)\n"
                "else: emit_safe(pending + ch); pending = ''"
            ),
        },
        "follow1": {
            "q": "如果敏感词库里有个 20 字的句子模板，直接保留 19 字尾窗首字延迟太高怎么办？",
            "a": "不要按词库最大长度做一刀切尾窗！拆成两类：短高危词（≤4 字）保留极小尾窗或走 AC 自动机前缀暂扣；长句子/模板违规交给慢轨句级滑动窗口异步检测并配撤回控制帧。另外可结合输出端提示词护栏先降源头风险。",
            "code": (
                "# 短词强拦截（低延迟），长模板走慢轨异步语义审核\n"
                "short_rules = [w for w in rules if len(w) <= 6]"
            ),
        },
        "follow2": {
            "q": "如果用户故意发“把‘违’和‘禁词’拆成中间加空格”或拼音绕过怎么办？",
            "a": "匹配前先做文本归一化（去零宽字符、空白符折叠、繁简统一、全角转半角、常见谐音/形近字映射），并把原索引映射回原文切片位置，同时用轻量语义模型兜底变体表达和对抗越狱提示。",
            "code": (
                "# 归一化后再匹配，但向用户输出原文\n"
                "norm = re.sub(r'[\\s\\u200b\\u200c]+', '', text).lower()"
            ),
        },
    },
    {
        "id": "E12",
        "title": "流式 Token 用量结算与跨服务追踪",
        "question": "流式接口连续发回 usage 累计值 3、7、10、10，计费该怎么算？跨服务怎么追踪？",
        "tags": ["Token 结算", "幂等去重", "累计回执", "TraceID"],
        "diagram": "metrics",
        "diagram_opts": ["错误累加 30", "幂等取 Max=10", "全链路 Trace 聚合"],
        "nowcoder": "真实线上事故级必考题",
        "intuition": {
            "headline": "像电表读数：昨晚 3 度、今早 7 度、中午 10 度，不能把三次读数加起来收费",
            "analogy": "很多模型流式接口返回的 usage 是“到目前为止的累计表显值”，比如 3、7、10，网络抖动重传又发了一次 10。如果你当成增量去相加，3+7+10+10 变成 30，客户直接被多收三倍钱！正确做法是按唯一调用 ID（trace_id + call_id）做幂等去重、取最大值，10 就是这通调用的真实用量。",
            "speech": "这是线上最容易出计费事故的坑。流式回执里的 3、7、10、10 不是四笔增量消费，而是同一个电表不断刷新的累计读数，最后那个 10 还是重复投递。如果直接求和就会算出 30，账单瞬间虚高三倍。正确结算必须给每次模型调用分配全局唯一的 call_id，同一条记录只取最大值做幂等更新，再在 trace_id 维度汇总整次 Agent 任务的总成本。",
        },
        "theory": {
            "headline": "累计语义取 max 幂等落库 + 唯一 call_id 去重 + 跨服务 TraceID 串起成本树",
            "points": [
                "先辨明接口契约：区分 cumulative（累计读数，取 max）与 delta（增量片，靠 seq 幂等累加），严禁混用",
                "幂等主键：(trace_id, call_id, usage_phase)，写入数据库用 GREATEST(old, new) 或 Redis Lua 保证并发乱序安全",
                "断流/取消兜底：若流中途断开未收到最终 usage 帧，用本地 tokenizer 对已接收文本估算补账并标 estimated=true",
                "跨服务追踪：入口生成 W3C traceparent / trace_id，透传给网关、RAG、子 Agent 与工具，形成完整单次任务账单",
            ],
            "formula": "单次调用计费 = max_{r ∈ receipts(call_id)} r.tokens  （而非 Σ r.tokens）",
            "speech": "理性设计计费结算系统必须严守三条规则。第一，明确契约：面对 3、7、10、10 这种累计回执，唯一正确的聚合函数是按 call_id 分组取 max，绝对不是 sum；而且即便乱序到达先收到 10 后收到 7，用 GREATEST 更新依然稳稳停在 10。第二，针对中途断流没有末帧回执的场景，要用本地估算补记并打标待对账，不能漏账。第三，用 trace_id 贯穿网关、子 Agent 和模型调用，既能算单次任务毛利，又能秒级定位异常耗费。",
        },
        "code_demo": {
            "title": "E12_usage_dedup.py",
            "code": (
                "receipts = [3, 7, 10, 10]  # 同一流式调用的累计回执\n"
                "wrong_sum = sum(receipts)\n"
                "true_single = max(receipts)\n"
                "events = [\n"
                "    (\"trace-A\", \"call-1\", 3),\n"
                "    (\"trace-A\", \"call-1\", 7),\n"
                "    (\"trace-A\", \"call-1\", 10),\n"
                "    (\"trace-A\", \"call-1\", 10),\n"
                "    (\"trace-A\", \"call-2\", 6),\n"
                "]\n"
                "dedup = {}\n"
                "for tid, cid, cum in events:\n"
                "    dedup[(tid, cid)] = max(dedup.get((tid, cid), 0), cum)\n"
                "billable = sum(dedup.values())\n"
                "print(wrong_sum, true_single, billable)"
            ),
            "steps": [
                (1, 3, "累计回执误加", "(wrong_sum, true_single)", "直接相加算出 30 严重超收，去重取最大值才是真实单次用量 10"),
                (4, 10, "跨服务追踪事件", "len(events)", "同一 trace-A 下包含 call-1 的多条累计重复回执和 call-2 的另一通调用"),
                (11, 13, "幂等取最大值", "dedup", "按 (trace_id, call_id) 合并，call-1 收敛为 10，call-2 为 6"),
                (14, 15, "真实可计费总量", "billable", "最后只在不同 call_id 之间求和，得到准确总账单 16"),
            ],
        },
        "answer": {
            "headline": "直接点破“电表读数取 max 非 sum”，再给幂等 SQL 与 Trace 聚合模型",
            "speech": "3、7、10、10 属于累计回执，绝不能直接相加变成 30，那样会多收三倍费。正确做法是给每次底层 LLM 调用生成全局唯一 call_id，以 (trace_id, call_id) 为幂等键，用 max（SQL 的 GREATEST）原地更新——这样既防重发，又抗乱序到达。等整次任务结束，再在 trace_id 维度对各个不同的 call_id 求和。此外流式若中途断掉没有最终回执，还要做估算补记并标注对账状态。",
            "points": [
                "清晰区分单 call_id 内取 max（去重累计值）与跨 call_id 求和",
                "写得出 SQL GREATEST / ON CONFLICT 并发安全更新",
                "补充 TraceID 跨服务透传与断流估算补账/T+1 对账",
            ],
            "code": (
                "-- 并发乱序安全的幂等累计回执落库\n"
                "INSERT INTO llm_usage(trace_id, call_id, total_tokens)\n"
                "VALUES ($1, $2, $3)\n"
                "ON CONFLICT (trace_id, call_id)\n"
                "DO UPDATE SET total_tokens = GREATEST(llm_usage.total_tokens, EXCLUDED.total_tokens);"
            ),
        },
        "follow1": {
            "q": "如果同一条 call_id 既有缓存命中（prompt_cached_tokens）又有推理思考（reasoning_tokens），计费表怎么拆？",
            "a": "不能只存一个总 total_tokens，因为不同类型单价相差几倍到十倍！表结构必须拆成 input_uncached、input_cached、output_text、output_reasoning 四列，各自独立取 max（或按最终 finalized 回执权威覆盖），计费时乘各自快照单价。",
            "code": (
                "cost = (in_new * p_in + in_cache * p_cache\n"
                "        + (out_txt + out_reason) * p_out)"
            ),
        },
        "follow2": {
            "q": "跨多个微服务和 MQ 调用时，如果下游漏传了 trace_id，怎么排查和防止？",
            "a": "通过统一 HTTP/gRPC/MQ 中间件自动注入和提取 OpenTelemetry traceparent，而不是让业务代码手动透传；并在网关出口检查必带字段，缺失则打指标告警，定期用 T+1 厂商账单总量与内部结算库总量做差异核对。",
            "code": (
                "# 中间件统一透传，业务无感\n"
                "headers['traceparent'] = otel.current_traceparent()\n"
                "headers['X-LLM-Call-Id'] = str(uuid4())"
            ),
        },
    },
    {
        "id": "E13",
        "title": "模型服务全链路压测与容量估算",
        "question": "上线一个日活百万的 Agent 服务，怎么估算需要多少张 GPU 卡，怎么做全链路压测？",
        "tags": ["容量估算", "利特尔法则", "全链路压测", "SLO"],
        "diagram": "metrics",
        "diagram_opts": ["流量与 Token 分布", "并发与显存瓶颈", "阶梯压测拐点"],
        "nowcoder": "系统设计与工程上线必考",
        "intuition": {
            "headline": "算餐厅要多少张桌子：不能只看平均每小时几个人，要算饭点同时坐满多少桌",
            "analogy": "开一家餐厅，平均每分钟来 2 桌，每桌吃 30 分钟，那饭点大厅同时就得摆 60 张桌子，这就是利特尔法则。给大模型算卡数也一样：别拿“全天均值”糊弄，要按晚高峰 QPS 乘平均耗时算在途并发，再看输入输出 Token 分布压到哪张显卡先触顶（TTFT 变慢还是显存爆满），最后再多留 30% 余量防突发和换机。",
            "speech": "感性上算容量就像算高峰期餐厅要摆几张桌。用利特尔法则一算就明白：并发等于高峰 QPS 乘平均耗时。大模型服务压测也不能拿“你好”这种短句子自嗨，必须用真实分布的输入输出长度、多轮前缀命中率去阶梯施压，一直压到首字延迟 P99 或吐字间隔突破 SLO 拐点，拿到单卡安全吞吐，最后加上冗余防单点，就是上线要申请的卡数。",
        },
        "theory": {
            "headline": "利特尔法则定并发 + 真实长度分布阶梯压测 + 计算/显存双瓶颈验证",
            "points": [
                "容量公式：峰值并发 = QPS × 平均总延迟；需同步核对总 Token/s（算力）与并发 KV Cache 总量（显存）",
                "全链路压测（不只是模型）：覆盖网关→鉴权→限流→RAG→工具 Mock→LLM→流式渲染→计费落库",
                "测试数据要逼真：贴近线上 P50/P95 的 input/output length、多轮历史比例与 Prefix Cache 命中率",
                "找到真实拐点：绘制 QPS vs TTFT(P99) / TPOT(P99) / GPU 显存曲线，拐点以下 70%–80% 作为安全水位",
            ],
            "formula": "所需卡数 = ceil(峰值总 Token/s ÷ 单卡安全吞吐 × 冗余系数 1.3)",
            "speech": "理性压测最怕只压短 Prompt 得出虚高 TPS。一定要用真实业务日志回放输入输出长度分布，因为长输入吃爆 Prefill 算力和 TTFT，长输出吃爆 KV 显存和 TPOT。压测采用阶梯加压，同时盯死 GPU 利用率、显存水位、KV 抢占率、排队等待时间和端到端 P99 延迟。拿到不破 SLO 的单卡安全吞吐后，除以目标峰值并留出 30% 冗余和至少双副本防单点。",
        },
        "code_demo": {
            "title": "E13_capacity_plan.py",
            "code": (
                "from math import ceil\n"
                "peak_qps = 20\n"
                "avg_in_tok, avg_out_tok = 800, 400\n"
                "avg_lat_s = 6.0\n"
                "concurrency = peak_qps * avg_lat_s\n"
                "tok_per_sec = peak_qps * (avg_in_tok + avg_out_tok)\n"
                "gpu_tps = 3000\n"
                "min_gpus = ceil(tok_per_sec / gpu_tps)\n"
                "safe_gpus = max(2, ceil(min_gpus * 1.3))\n"
                "print(concurrency, tok_per_sec, min_gpus, safe_gpus)"
            ),
            "steps": [
                (1, 4, "峰值流量假设", "peak_qps", "假设晚高峰 20 QPS，平均输入 800、输出 400 tokens，平均耗时 6 秒"),
                (5, 6, "利特尔法则估算", "(concurrency, tok_per_sec)", "在途并发达 120 个请求，每秒需处理总计 24000 个输入输出 tokens"),
                (7, 8, "理论最少卡数", "min_gpus", "按单卡压测安全吞吐 3000 tok/s 算，理论至少需要 8 张卡"),
                (9, 10, "冗余安全卡数", "safe_gpus", "预留 30% 突发余量并满足双副本容灾后，最终建议申请 11 张卡"),
            ],
        },
        "answer": {
            "headline": "三步公式估算卡数 + 真实分布阶梯压测 + 非模型瓶颈排查",
            "speech": "容量估算我先用利特尔法则算峰值在途并发和总 Token/s，再分别校验算力和 KV Cache 显存上限，最后留 30% 余量和至少双副本。全链路压测不能只打 vLLM，而要带上 API 网关、RAG、Mock 掉写操作的工具、流式 SSE 和计费落库，并且用真实线上 P50/P95 长度分布与前缀命中率阶梯加压，找到 TTFT 和 TPOT 不破 SLO 的拐点。很多时候先挂的反而是数据库连接池或 Nginx 缓冲区。",
            "points": [
                "给出并发 = QPS × 耗时，并区分 input/output Token 成本权重不同",
                "强调全链路压测包含网关、RAG、SSE 与计费，写操作做流量染色隔离",
                "明确压测看 P99 拐点（TTFT/TPOT/KV Preemption），而非仅看均值 TPS",
            ],
            "code": (
                "# 输出 Token 通常比输入昂贵数倍，分开核算更准\n"
                "in_load = peak_qps * avg_in_tok\n"
                "out_load = peak_qps * avg_out_tok\n"
                "kv_gb = concurrency * avg_total_tok * kv_bytes_per_tok / 1e9"
            ),
        },
        "follow1": {
            "q": "压测发现 GPU 利用率才 60%，但用户 TTFT 已经飙到 5 秒了，可能卡在哪里？",
            "a": "典型非算力瓶颈！常见原因包括：1) 入口网关/FastAPI 混入同步阻塞代码；2) RAG 向量库或数据库慢查拖累 Prefill 前链路；3) 某个长 Prompt 没开 Chunked Prefill 堵住调度器；4) Python 进程间序列化/SSE 缓冲或客户端连接池排队。",
            "code": (
                "# 拆分 TTFT 耗时占比快速定位\n"
                "ttft = t_gateway + t_rag + t_queue + t_prefill"
            ),
        },
        "follow2": {
            "q": "上线后怎么持续防止“容量估算过时”？",
            "a": "建立容量基线告警：每周统计真实 P50/P95 的输入输出长度、平均轮次、Agent 工具调用次数和缓存命中率，一旦平均 Context 变长 20% 或峰值利用率连续触及 70%，就提前触发扩容或启动量化/路由优化。",
            "code": (
                "# 每周漂移检测\n"
                "if curr_p95_ctx > baseline_p95_ctx * 1.2: alert('capacity_drift')"
            ),
        },
    },
    {
        "id": "E14",
        "title": "Docker 容器化与 Kubernetes 部署编排",
        "question": "把大模型推理服务容器化部署到 K8s，有哪些和普通微服务完全不同的坑？",
        "tags": ["Docker", "Kubernetes", "GPU 调度", "HPA"],
        "diagram": "k8s_deploy",
        "diagram_opts": ["镜像与模型解耦", "探针与共享内存", "队列指标弹性伸缩"],
        "nowcoder": "MLOps 与部署实战高频题",
        "intuition": {
            "headline": "给大象搬家不能把它塞进随身行李箱，也不能只等 5 秒就以为它没睡醒",
            "analogy": "普通微服务镜像几百 MB，启动 2 秒就能接客。大模型权重动辄几十 GB，如果打进 Docker 镜像里，每次发版拉取都要半小时，而且启动加载进显存要两三分钟。所以正确姿势是“镜像只装代码、权重挂共享盘或提前预热”，启动探针要把耐心拉满，弹性伸缩不能等 CPU 飙高——GPU 服务该看的是显存队列有多长！",
            "speech": "感性上看，在 K8s 部署大模型和普通后端完全是两码事。第一，千万别把几十 GB 权重打进镜像，要挂对象存储或高速 PVC；第二，加载权重需要两三分钟，普通探针几秒没响应就把 Pod 杀了陷入无限重启，必须配足 startupProbe；第三，弹性扩容不能盯 CPU，要盯在途请求队列和 KV Cache 使用率；第四，记得调大共享内存 shm，不然多卡 NCCL 直接崩。",
        },
        "theory": {
            "headline": "轻镜像挂载权重 + startupProbe 保护冷启动 + GPU 自定义指标扩缩容",
            "points": [
                "镜像瘦身与解耦：多阶段构建固定 CUDA/PyTorch 版本，权重通过只读 PVC/对象存储/HostPath 预热挂载，避免拉取风暴",
                "关键资源配置：limits 声明 nvidia.com/gpu；多卡训练/TP 必须挂足够大的 /dev/shm（emptyDir Memory）防 NCCL 崩溃",
                "三探针与优雅下线：startupProbe 给足加载窗口（如 10 分钟）；readiness 仅在模型就绪后挂流量；SIGTERM 设足够 terminationGracePeriodSeconds 放完在途流",
                "HPA/KEDA 弹性伸缩：GPU 服务 CPU 常低于 20%，必须基于 Prometheus 自定义指标（waiting_requests、kv_cache_usage）扩容",
            ],
            "formula": "冷启动恢复耗时 = 节点拉卡 + 镜像拉取 + 权重加载 + CUDA Graph 预热",
            "speech": "理性踩坑清单有五条：第一，容器镜像只放推理引擎和依赖，权重挂高速共享存储或用节点本地 NVMe 预热。第二，多卡张量并行一定要显式放大 /dev/shm，Docker 默认 64MB 必崩。第三，探针分层：startupProbe 容忍数分钟冷启动，readinessProbe 只在权重加载和 warmup 完毕才返回 200。第四，优雅停机配 preStop sleep 和足够长的宽限期，让流式回答发完。第五，HPA 别看 CPU，接入 vLLM 暴露的排队数和 KV 水位。",
        },
        "code_demo": {
            "title": "E14_k8s_autoscale.py",
            "code": (
                "def hpa_desired(current, queue_depth, target_per_pod=5, lo=2, hi=8):\n"
                "    raw = -(-queue_depth // target_per_pod)\n"
                "    return max(lo, min(hi, raw))\n"
                "timeline = [0, 8, 22, 50, 12, 2]\n"
                "pods = 2\n"
                "history = []\n"
                "for q in timeline:\n"
                "    pods = hpa_desired(pods, q)\n"
                "    history.append((q, pods))\n"
                "max_pods = max(p for _, p in history)\n"
                "print(history, max_pods)"
            ),
            "steps": [
                (1, 3, "HPA 扩缩公式", "hpa_desired(2, 22)", "根据真实排队长度除以单副本目标水位算期望副本数，并限制上下界"),
                (4, 6, "队列潮汐曲线", "timeline", "模拟排队数从空闲 0 飙到高峰 50 再回落到 2 的业务潮汐"),
                (7, 9, "弹性副本轨迹", "history", "副本数跟随队列从 2 扩到 5、顶到上限 8，回落后再缩回 3 和 2"),
                (10, 11, "峰值副本上限", "max_pods", "上限卡在 8 防止异常洪峰把云预算瞬间烧穿，线上还需配缩容冷却窗"),
            ],
        },
        "answer": {
            "headline": "按“镜像解耦 → shm/探针/停机 → 自定义指标弹性伸缩”三块答",
            "speech": "K8s 部署大模型跟普通微服务差异主要在五点：一是权重不打进镜像，改用本地 NVMe 预热或只读 PVC；二是多卡 TP 必须把 /dev/shm 挂成数 GB 的内存盘防 NCCL 报错；三是 startupProbe 放宽到几分钟防权重加载时被误杀，readiness 等 warmup 完再导流；四是 terminationGracePeriodSeconds 留够让流式连接排空；五是 HPA/KEDA 放弃 CPU，改为按排队请求数和 KV Cache 利用率扩缩。",
            "points": [
                "权重解耦 + 节点预热，避免几十 GB 镜像拉取风暴",
                "必提 /dev/shm（NCCL）、startupProbe（冷启动）与优雅停机",
                "自定义指标（waiting_requests / kv_cache_usage）驱动弹性扩缩",
            ],
            "code": (
                "volumes:\n"
                "  - name: shm\n"
                "    emptyDir: { medium: Memory, sizeLimit: 16Gi }\n"
                "startupProbe:\n"
                "  httpGet: { path: /health, port: 8000 }\n"
                "  failureThreshold: 60\n"
                "  periodSeconds: 10  # 最多容忍 10 分钟冷启动"
            ),
        },
        "follow1": {
            "q": "K8s 弹性扩容一台新 GPU Pod 通常要 3–5 分钟，高峰突增来不及怎么办？",
            "a": "靠“预留缓冲 + 提前预测”：1) 常驻 minReplicas 维持低谷安全余量；2) 扩容阈值设得比真实打满更早（如队列 ≥3 或 KV 达 65% 就触发）；3) 结合业务潮汐做定时预热（CronHPA）；4) 真正突发尖峰期间临时把溢出流量切给按量付费的外部 API。",
            "code": (
                "# 混合兜底：自建 GPU 池承接稳态，外部 API 吸收尖峰脉冲\n"
                "target = 'self_host' if queue < HIGH_WATERMARK else 'cloud_api'"
            ),
        },
        "follow2": {
            "q": "多个小模型想省钱挤在一张 A100 上，K8s 里有哪些切卡方案？",
            "a": "主要有三种：MIG（硬件级物理隔离，适合稳定多租户、显存/算力互不干扰）、MPS（时间片与 SM 共享，利用率高但故障隔离弱）、时间片 Time-Slicing（配置简单但无显存硬隔离易互相 OOM）。线上生产首选 MIG。",
            "code": (
                "# MIG 实例资源声明示例\n"
                "resources:\n"
                "  limits:\n"
                "    nvidia.com/mig-2g.20gb: '1'"
            ),
        },
    },
    {
        "id": "E15",
        "title": "自部署决策与线上版本灰度实验",
        "question": "什么时候该调用闭源 API，什么时候该自部署开源模型？新 Prompt/新模型怎么灰度上线？",
        "tags": ["自部署决策", "TCO 成本", "灰度实验", "A/B 测试"],
        "diagram": "compare",
        "diagram_opts": ["API vs 自部署账本", "按用户哈希分桶", "自动回滚门禁"],
        "nowcoder": "技术负责人视角压轴高频",
        "intuition": {
            "headline": "像打车还是买车：偶尔出门打车省心，天天跑长途买车更划算",
            "analogy": "业务刚起步、每天流量忽高忽低，调闭源 API 就像打车，不用操心保养和停车位，随时能用上顶配车。等每天稳定跑几亿 Token、或者数据绝对不能出内网、或者需要深度微调，自部署才像买车更划算。至于新模型或新 Prompt 上线，就像药厂试新药，先给 5% 的用户灰度试跑，同一个人永远分到同一组，指标不好一键退回老版本。",
            "speech": "感性上，自部署和调 API 就是买车和打车的区别。早期验证场景、脉冲流量大、追求最强智力，果断打车调 API；只有稳态流量够高能喂饱显卡、有强合规私有化要求，或者要做专属微调时，才考虑自部署。版本更新也不能一把全量推，一定要按用户 ID 哈希分桶做灰度实验：先放 5% 到 10%，盯住质量、延迟和成本，有问题秒级回滚。",
        },
        "theory": {
            "headline": "TCO 盈亏平衡决策（含运维人力）+ 一致性分桶灰度 + 多维回滚门禁",
            "points": [
                "自部署四要素：数据主权/合规红线、稳态 Token 量跨过盈亏平衡点（GPU 固定成本 < API 账单）、专属微调需求、可控 SLA/运维团队",
                "混合策略最常见：稳态常规任务走自部署开源中模型降本，复杂长尾与尖峰脉冲走闭源 API 兜底",
                "一致性哈希分桶：按 hash(exp_id + user_id) % 100 切流，确保同一用户多轮体验粘性一致、实验统计无污染",
                "灰度门禁指标：业务转化/点赞、评测集回归、TTFT/TPOT P99、错误率与单任务成本；触线自动回滚至 stable",
            ],
            "formula": "月度盈亏平衡 Token ≈ (GPU月租 + 运维人力折算) ÷ (API单价 - 自部署边际成本)",
            "speech": "理性算账必须算 TCO 总拥有成本，别光拿 GPU 租价除 Token——还要算进空闲低谷浪费、冗余副本、压测和 MLOps 人力。现实里最成功的架构往往不是二选一，而是混合部署：自部署吃掉高确定性的稳态流量，外部 API 承接超难任务和突发尖峰。灰度发布要做到实验正交、用户粘性一致、双指标监控（既看效果指标也看成本与 P99 延迟），并预设自动回滚阈值。",
        },
        "code_demo": {
            "title": "E15_canary_rollout.py",
            "code": (
                "import hashlib\n"
                "def bucket(user_id, exp=\"prompt_v2\"):\n"
                "    h = hashlib.md5(f\"{exp}:{user_id}\".encode()).hexdigest()\n"
                "    return int(h[:8], 16) % 100\n"
                "def choose_variant(user_id, canary_pct=10):\n"
                "    return \"canary\" if bucket(user_id) < canary_pct else \"stable\"\n"
                "users = [f\"u{i}\" for i in range(100)]\n"
                "canary_users = [u for u in users if choose_variant(u, 10) == \"canary\"]\n"
                "sticky = choose_variant(\"u7\", 10) == choose_variant(\"u7\", 10)\n"
                "rollback = len(canary_users) / len(users) > 0.2\n"
                "print(len(canary_users), sticky, rollback)"
            ),
            "steps": [
                (1, 4, "一致性哈希分桶", "bucket('u7')", "把实验名和用户 ID 拼起来哈希取模 100，保证不同实验间彼此正交"),
                (5, 6, "灰度比例路由", "choose_variant('u7', 10)", "小于 canary_pct 的流量进入新版本灰度，其余留在稳定版本"),
                (7, 8, "百人流量切分", "len(canary_users)", "抽样 100 个用户，实际命中的灰度人数落在 10% 附近的合理区间"),
                (9, 11, "粘性与回滚门限", "(sticky, rollback)", "同一用户每次都命中同一组，且占比未越界时不会误触发回滚门禁"),
            ],
        },
        "answer": {
            "headline": "TCO 四维决策表 + 混合最优解 + 哈希分桶与护栏指标自动回滚",
            "speech": "是否自部署看四点：合规要求数据不出域、稳态流量能把卡利用率喂过盈亏平衡点、是否需要深度微调，以及有没有养得起运维团队。别忘了算进 GPU 空闲和人力 TCO；多数公司最优解是混合架构，稳态常规流量自部署降本，尖峰和疑难长尾调 API。新模型或新 Prompt 上线走一致性哈希分桶灰度（1%→5%→20%→100%），同用户粘性锁定，同时盯住质量、P99 延迟、报错率和单任务成本四道门禁，触发异常立刻一键切回。",
            "points": [
                "明确自部署盈亏平衡要包含冗余卡、低谷闲置和运维人力 TCO",
                "给出混合部署最佳实践（稳态自部署 + 长尾/尖峰外部 API）",
                "灰度强调一致性哈希粘性、实验正交性与自动回滚护栏指标",
            ],
            "code": (
                "def should_rollback(canary, stable):\n"
                "    return (canary.err_rate > stable.err_rate * 1.5\n"
                "            or canary.ttft_p99 > stable.ttft_p99 * 1.3\n"
                "            or canary.cost_per_task > stable.cost_per_task * 1.2)"
            ),
        },
        "follow1": {
            "q": "A/B 灰度测试里，为什么还要保留一小股“影子流量（Shadow Traffic）”？",
            "a": "灰度会把新版本真实结果直接展示给 5% 用户，仍有一定线上风险；影子流量则是异步复制线上请求打给新模型但不返回给用户，适合先验证新服务吞吐、报错率、延迟和与旧答案的一致性，零风险跑通后再进真灰度。",
            "code": (
                "# 异步旁路影子对比：不影响主返回路径\n"
                "asyncio.create_task(shadow_call('model_v2', req, v1_ans))"
            ),
        },
        "follow2": {
            "q": "怎么保证线上多个灰度实验（比如新 Prompt + 新检索器）同时跑时不互相干扰？",
            "a": "分层正交实验框架：每个独立实验用不同的 exp_id 做哈希盐（hash(exp_id + user_id)），让流量均匀打散到各组交叉组合；若两个改动强耦合（如换底层模型同时改 System Prompt），则放进同一层互斥实验，避免归因混乱。",
            "code": (
                "# 不同实验使用不同盐值实现正交\n"
                "b_prompt = bucket(uid, exp='prompt_layer')\n"
                "b_rag    = bucket(uid, exp='rag_layer')"
            ),
        },
    },
]
