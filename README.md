# Agent 面试图解 99 讲 · 第三版（HTML 图解视频版）

[开始学习](index.html) · [99 个可运行 Python 示例](python/) · [牛客 80 题全覆盖对照表](牛客80题对照.md)

参照 [图解面试题](https://moubing.github.io/study/) 的 **HTML 动态图解视频** 方式全面重构，扩充为 **8 大专题 × 99 章** 完整面试复习体系，每章配 **晓晓中文 TTS 配音 + 句级时间轴字幕同步 + 真实运行 Python 快照 + 感性/理性双线教学 + 带代码的面试主答与两轮追问**。

双击 `index.html` 即可在浏览器本地观看学习（旧版 31 章单文件备份在 `.build/v2/index.html`）。

## 核心设计特点

1. **感性 + 理性双线教学**
   - `① 感性直觉`：面试官提问气泡 + 生活化类比故事（先秒懂“干嘛用的、为什么需要它”）
   - `② 理性原理`：核心公式 + 底层机制拆解（讲清参数、复杂度、边界条件）
2. **全链路配代码（不再只讲空洞术语）**
   - `③ 核心图解`：32 套定制动态 SVG 原理图，支持点击切换场景/参数交互
   - `④ 代码演示`：暗色 macOS IDE 逐行高亮 + 右侧真实 `exec()` 计算的变量快照（支持一键复制、下载 `.py`）
   - `⑤ 面试主答`：**左栏口述三要点 + 右栏配套核心代码锚点** 双栏对照
   - `⑥ 追问一` / `⑦ 追问二`：深度机制追问 + 边界/故障追问 + 关键代码对照
3. **高效复习体验**
   - `Ctrl+K` 全局检索 99 章知识点、章号、问题或标签
   - 首页交互式 **ReAct 最小闭环** 小玩具，先玩再学
   - `模拟面试` 遮罩模式：先脱稿回答再揭晓答案与代码
   - 进度与待复习星标保存在本地浏览器 `localStorage`
   - 快捷键：`Space` 播放/暂停、`← →` 快退/快进 5 秒、`↑ ↓` 切换场景、`R` 重听本章、`F` 全屏、`M` 返回目录

## 99 章体系分布

| 专题 | 章节范围 | 章节数 | 核心内容 |
| :--- | :--- | :---: | :--- |
| 大模型基础原理 | L01–L15 | 15 | Transformer、Self-Attention、MHA/MQA/GQA、RoPE、FlashAttention、KV Cache、Prefill/Decode、采样、Structured Output、BPE、SFT、LoRA/QLoRA、DPO/RLHF、幻觉治理 |
| Agent 核心原理 | C01–C15 | 15 | Agent vs Workflow、ReAct、Reflection、Self-Correction、Plan-and-Execute/ReWOO、DAG 调度、行动一致性、长期记忆表设计、上下文压缩、LangGraph、执行回放、沙箱隔离、提示注入防护、全链路评测 |
| RAG 检索增强 | R01–R15 | 15 | 版面与表格解析、父子切片、去噪、Embedding 度量、多语言召回、TF-IDF、BM25、RRF 混合检索、HNSW、Rerank、Query Rewrite/HyDE/Multi-Query、GraphRAG、MRR/NDCG/RAGAS、百万级扩容、增量更新与缓存一致性 |
| MCP、Skills、工具调用 | T01–T08 | 8 | Function Calling Schema、MCP 架构、stdio/SSE/Streamable HTTP、A2A vs MCP、Skills 渐进加载、权限传递与脱敏、幂等与纠错、副作用核对 |
| 多 Agent 协作 | M01–M08 | 8 | 收益边界、Supervisor-Worker/Swarm、结构化交接单、冲突解决与投票、框架横评、死循环与预算治理、HITL 审批流、异构 Agent 协同 |
| Agent 工程化与部署 | E01–E15 | 15 | Python 异步、vLLM/PagedAttention/Continuous Batching、量化与推理引擎、多模型路由、熔断/限流/负载均衡、容灾降级、Redis 语义缓存、公平队列、SSE 与取消传播、跨服务流式顺序、流式审核、Token 结算防重、全链路压测、Docker/K8s 部署、灰度发布 |
| 系统设计面试题 | S01–S10 | 10 | 企业级知识库问答、Text2SQL Agent、百万用户 Agent 服务、多 Agent 协作平台、自动化运维 Agent、统一大模型网关、权限与审计系统、断点恢复工作流、多角色 AI 客服、低延迟检索生成链路 |
| 简历项目专项追问 | P01–P13 | 13 | 企微群咨询助手（ERP 问答）（LangGraph/ReAct/混合检索/Rerank/pgvector/MCP/会话隔离/RetryPolicy/Langfuse/Prometheus/评测集/0.8 阈值与 30%+ 口径）+ Hot Potato（Go 状态机/结构化交接单/自检 vs 实测） |
| **合计** | | **99** | |

## 本地重新构建与校验

```powershell
$py = 'C:/Users/kk/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
$env:PYTHONPATH = 'D:/again/Study/.tts-deps'
$env:AGENT_STUDY_FFMPEG = 'D:/again/Folia/resources/ffmpeg-audio/ffmpeg.exe'

# 1. 仅校验 99 章结构与全部 Python 代码演示
& $py -X utf8 validate_courses.py

# 2. 全量构建（含中文 Edge TTS 配音缓存到 audio/）
& $py -X utf8 build_v3.py

# 3. 浏览器自动化 QA 校验与截图
$env:NODE_PATH = 'D:/again/Agent/apps/web/node_modules'
node qa_v3.cjs
```
