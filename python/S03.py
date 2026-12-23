# S03 如何设计支持百万用户的 Agent 服务
# 如果 Agent 服务要面向百万级用户（高并发峰值），架构上如何设计才能稳住吞吐、成本与体验？

# 教学示例：利特尔法则估算并发与分层路由降本
dau = 1_000_000
turns_per_user = 3
avg_qps = round(dau * turns_per_user / 86400, 1)
peak_qps = round(avg_qps * 6, 1)
avg_latency_s = 4.0
concurrency = int(peak_qps * avg_latency_s)
# 分层路由：40% 缓存/规则, 40% 小模型, 20% 大模型
cost_all_big = 1000 * 0.02
cost_tiered = 1000 * (0.40 * 0.0005 + 0.40 * 0.003 + 0.20 * 0.02)
saving = round((1 - cost_tiered / cost_all_big) * 100, 1)
print(avg_qps, peak_qps, concurrency, saving)
