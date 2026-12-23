# R04 Embedding 向量原理与距离度量
# 余弦相似度、点积和欧氏距离有什么区别，Embedding 归一化后它们等价吗？

from math import sqrt
def l2_norm(v):
    n = sqrt(sum(x*x for x in v))
    return [x/n for x in v]
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def l2_sq(a, b): return sum((x-y)**2 for x, y in zip(a, b))
a, b = [3.0, 4.0], [6.0, 8.0]
raw_dot, raw_l2 = dot(a, b), l2_sq(a, b)
na, nb = l2_norm(a), l2_norm(b)
norm_dot = round(dot(na, nb), 4)
norm_l2_sq = round(l2_sq(na, nb), 4)
check = round(2 - 2 * norm_dot, 4)
print(raw_dot, raw_l2, norm_dot, norm_l2_sq, check)
