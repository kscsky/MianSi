# 分位数 · 最近秩法
from math import ceil
ms = [100]*90 + [2000]*5 + [12000]*5
rank = ceil(.95 * len(ms))
p95 = sorted(ms)[rank-1]
print(max(ms))
