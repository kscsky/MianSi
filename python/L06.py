# L06 FlashAttention 分块优化
# FlashAttention 明明没有减少计算量，为什么却快好几倍还省显存？

from math import exp
scores = [1.0, 3.0, 2.0, 4.0]
# 标准全局 Softmax
gm = max(scores)
std_l = round(sum(exp(x - gm) for x in scores), 4)
# 分两块 Online Softmax（不一次看到全序列）
m, l = -1e9, 0.0
for blk in (scores[:2], scores[2:]):
    bm = max(blk)
    nm = max(m, bm)
    l = l * exp(m - nm) + sum(exp(x - nm) for x in blk)
    m = nm
print(std_l, round(l, 4), abs(std_l - l) < 1e-3)
