# R09 HNSW 底层构建与搜索过程
# 向量库为什么能毫秒级查百万向量？讲讲 HNSW 的多层跳表图原理和三大参数？

from math import log
def assign_level(u, M=16):
    return int(-log(u) * (1.0 / log(M)))
layers = [
    [0, 50, 100],                  # L2 稀疏高铁层
    [0, 20, 40, 50, 70, 90, 100],  # L1 地铁层
    list(range(0, 101, 5)),        # L0 密集街道层
]
def greedy_search(layers, target):
    hops = []
    for li, nodes in enumerate(layers):
        cur = min(nodes, key=lambda x: abs(x - target))
        hops.append((f'L{len(layers)-1-li}', cur))
    return hops
path = greedy_search(layers, target=68)
lvl_sample = [assign_level(u) for u in (0.8, 0.05, 0.002)]
print(path, lvl_sample)
