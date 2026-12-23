# L09 采样参数与解码策略
# 把 Temperature 调成 0，模型就一定不会答错吗？

from math import exp
logits = [3.0, 2.0, 0.5]
def sample_dist(logits, T=1.0, top_p=0.8):
    scaled = [z / T for z in logits]
    m = max(scaled)
    ex = [exp(s - m) for s in scaled]
    ps = sorted([round(e / sum(ex), 3) for e in ex], reverse=True)
    acc, kept = 0.0, []
    for p in ps:
        kept.append(p); acc += p
        if acc >= top_p: break
    return ps, kept

low_t = sample_dist(logits, T=0.5)
high_t = sample_dist(logits, T=2.0)
print(low_t, high_t)
