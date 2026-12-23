# P10 【ERP 问答】Prometheus 监控 P95 + Alertmanager 合并告警怎么配置？
# 你用 Prometheus + Alertmanager 监控超时率、工具失败率和 P95，具体指标怎么设计、怎么避免半夜告警轰炸？

# 教学示例：模拟分位 P95 计算与 Alertmanager 分组合并
latencies_ms = [400, 450, 500, 520, 600, 700, 850, 900, 1200, 4800]
s = sorted(latencies_ms)
avg_ms = round(sum(s) / len(s), 1)
p95_idx = min(len(s) - 1, int(0.95 * len(s)))
p95_ms = s[p95_idx]
alerts = [
    {'alertname': 'LLMTimeoutHigh', 'service': 'wecom-bot', 'inst': 'pod-1'},
    {'alertname': 'LLMTimeoutHigh', 'service': 'wecom-bot', 'inst': 'pod-2'},
    {'alertname': 'MCPToolFail', 'service': 'wecom-bot', 'inst': 'pod-1'},
]
grouped = {}
for a in alerts:
    grouped.setdefault((a['alertname'], a['service']), []).append(a['inst'])
print(avg_ms, p95_ms, grouped)
