# P04 【ERP 问答】召回 20 条后再 Rerank 3 条，收益与延迟怎么权衡？
# 混合检索已经拿到了结果，为什么还要先召回 20 条再 Rerank 成 3 条？这个 20→3 的数字怎么权衡？

# 教学示例：不同粗排候选数 N 的 Recall、延迟与收益权衡
curve = [
    (5,  0.68, 25),
    (10, 0.80, 48),
    (20, 0.90, 92),
    (50, 0.92, 230),
]
budget_ms = 120
feasible = [row for row in curve if row[2] <= budget_ms]
best = max(feasible, key=lambda x: x[1])
gain_20_to_50 = round(curve[3][1] - curve[2][1], 2)
cost_20_to_50 = curve[3][2] - curve[2][2]
print(best, gain_20_to_50, cost_20_to_50)
