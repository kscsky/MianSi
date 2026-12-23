# L02 Self-Attention 与缩放点积
# 模型是怎么算出“它”指代哪个词，为什么要除以根号 d_k？

from math import exp, sqrt
q = [1.0, 2.0]
keys = [[1.0, 1.5], [0.0, 0.2]]
vals = [10.0, 2.0]
d = len(q)
scores = [round(sum(a*b for a,b in zip(q,k))/sqrt(d), 3) for k in keys]
mx = max(scores)
exps = [exp(s - mx) for s in scores]
weights = [round(e / sum(exps), 3) for e in exps]
out = round(sum(w * v for w, v in zip(weights, vals)), 3)
print(weights, out)
