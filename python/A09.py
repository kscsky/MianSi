# 追踪拆账 · 模拟生成节点
calls = [500, 3000, 3500]
total = sum(calls)
peak = max(range(len(calls)),
           key=calls.__getitem__)
print(calls[peak] / total)
