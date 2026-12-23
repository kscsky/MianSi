"""MianSi v3 99-chapter curriculum loader.

Exact track target counts:
- 大模型基础原理: 15 (L01-L15)
- Agent 核心原理: 15 (C01-C15)
- RAG 检索增强: 15 (R01-R15)
- MCP、Skills、工具调用: 8 (T01-T08)
- 多 Agent 协作: 8 (M01-M08)
- Agent 工程化与部署: 15 (E01-E15)
- 系统设计面试题: 10 (S01-S10)
- 简历项目专项追问: 13 (P01-P13)
Total = 99 chapters.
"""

from importlib import import_module

TRACK_TARGETS = [
    ("大模型基础原理", "t1_llm", 15),
    ("Agent 核心原理", "t2_agent", 15),
    ("RAG 检索增强", "t3_rag", 15),
    ("MCP、Skills、工具调用", "t4_mcp", 8),
    ("多 Agent 协作", "t5_multi", 8),
    ("Agent 工程化与部署", "t6_eng", 15),
    ("系统设计面试题", "t7_sys", 10),
    ("简历项目专项追问", "t8_proj", 13),
]

DIAGRAM_TYPES = {
    "transformer",
    "attention",
    "attention_heads",
    "rope",
    "flash_attn",
    "kv_cache",
    "prefill_decode",
    "sampling",
    "lora",
    "rlhf_dpo",
    "hallucination",
    "flow",
    "loop",
    "compare",
    "memory_db",
    "tree_dag",
    "bm25",
    "hnsw",
    "rag_pipeline",
    "graph_rag",
    "metrics",
    "cache_layer",
    "mcp_arch",
    "multi_agent",
    "state_machine",
    "paged_attn",
    "circuit_breaker",
    "queue_sched",
    "sse_stream",
    "k8s_deploy",
    "sys_arch",
    "sandbox",
}


def load_all():
    chapters = []
    for track_name, mod_name, expected in TRACK_TARGETS:
        mod = import_module(f"courses.{mod_name}")
        items = mod.CHAPTERS
        assert len(items) == expected, f"{mod_name}: expected {expected}, got {len(items)}"
        for ch in items:
            ch["track"] = track_name
            chapters.append(ch)
    return chapters
