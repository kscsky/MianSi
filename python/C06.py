# C06 任务规划、DAG 依赖与并行调度
# 如何把复杂用户请求拆成 DAG 并行调度，缩短端到端延迟？

from collections import deque
tasks = {'sales': [], 'cost': [], 'margin': ['sales', 'cost'], 'report': ['margin']}
indeg = {k: len(v) for k, v in tasks.items()}
children = {k: [] for k in tasks}
for k, deps in tasks.items():
    for d in deps: children[d].append(k)
ready = deque([k for k, d in indeg.items() if d == 0])
waves = []
while ready:
    wave = list(ready)
    ready.clear()
    waves.append(wave)
    for u in wave:
        for v in children[u]:
            indeg[v] -= 1
            if indeg[v] == 0: ready.append(v)
print(waves)
