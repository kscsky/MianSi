# S10 如何设计低延迟（<500ms 首字）检索与生成链路
# 如何把端到端 RAG/Agent 链路的 TTFT（首字延迟）压到 500ms 以内？

# 教学示例：各阶段耗时（ms）
t = {'gate': 20, 'acl': 35, 'rewrite': 220, 'embed': 60,
     'vec': 45, 'bm25': 30, 'rerank': 180, 'prefill': 380, 'sse': 20}
# 串行全链路
serial_ms = sum(t.values())
# 优化后：省掉 LLM 改写，acl/embed 并行，vec/bm25 并行，轻量 rerank 70ms，PrefixCache prefill 210ms
opt_ms = t['gate'] + max(t['acl'], 40) + max(t['vec'], t['bm25']) + 70 + 210 + t['sse']
saved_pct = round((1 - opt_ms / serial_ms) * 100, 1)
print(serial_ms, opt_ms, opt_ms < 500, saved_pct)
