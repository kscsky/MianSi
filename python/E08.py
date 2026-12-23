# E08 消息队列、异步任务调度与公平队列
# 长耗时 Agent 任务为什么要走消息队列？多租户场景怎么防止大客户饿死小客户？

from collections import deque
queues = {"vip": deque(["v1", "v2"]), "free": deque(["f1", "f2", "f3", "f4"])}
weights = [("vip", 2), ("free", 1)]
order = []
while any(queues.values()):
    for tier, w in weights:
        for _ in range(w):
            if queues[tier]:
                order.append(queues[tier].popleft())
first_wave = order[:3]
free_starved = "f1" not in first_wave
print(order, first_wave, free_starved)
