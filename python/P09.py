# P09 【ERP 问答】用 Langfuse 追踪节点耗时与 Token 用量，怎么定位慢请求？
# 线上反馈企微助手偶尔回复很慢，你是怎么用 Langfuse 追踪节点耗时和 Token 用量来定位慢请求的？

# 教学示例：根据单次 Trace 的 Span 耗时定位慢请求瓶颈
trace_spans = [
    {'name': 'intent', 'ms': 190, 'in_tok': 420},
    {'name': 'hybrid_rag', 'ms': 110, 'in_tok': 0},
    {'name': 'mcp_logs', 'ms': 3800, 'in_tok': 0},
    {'name': 'llm_answer', 'ms': 2100, 'in_tok': 6400},
]
total_ms = sum(s['ms'] for s in trace_spans)
top_span = max(trace_spans, key=lambda x: x['ms'])
top_share = round(top_span['ms'] / total_ms * 100, 1)
fat_prompt = [s['name'] for s in trace_spans if s['in_tok'] > 4000]
print(total_ms, top_span['name'], top_share, fat_prompt)
