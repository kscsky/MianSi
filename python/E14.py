# E14 Docker 容器化与 Kubernetes 部署编排
# 把大模型推理服务容器化部署到 K8s，有哪些和普通微服务完全不同的坑？

def hpa_desired(current, queue_depth, target_per_pod=5, lo=2, hi=8):
    raw = -(-queue_depth // target_per_pod)
    return max(lo, min(hi, raw))
timeline = [0, 8, 22, 50, 12, 2]
pods = 2
history = []
for q in timeline:
    pods = hpa_desired(pods, q)
    history.append((q, pods))
max_pods = max(p for _, p in history)
print(history, max_pods)
