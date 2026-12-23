# 单头注意力 · 一维缩放后分数
from math import exp, log
logits = [0, log(3)]
e = [exp(x) for x in logits]
w = [x / sum(e) for x in e]
v = [2, 6]
parts = [a*b for a,b in zip(w,v)]
print(round(sum(parts),2))
