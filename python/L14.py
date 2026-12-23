# L14 DPO 与 RLHF 对齐原理
# 有了 SFT 为什么还要做 RLHF 或 DPO？它们核心区别是什么？

from math import exp, log
def dpo_loss(lp_w, lref_w, lp_l, lref_l, beta=0.1):
    margin = (lp_w - lref_w) - (lp_l - lref_l)
    return round(log(1 + exp(-beta * margin)), 4), round(margin, 3)

# 初始策略等于参考模型：margin=0, loss=ln(2)
l0, m0 = dpo_loss(-10.0, -10.0, -12.0, -12.0)
# 好答案相对提升，差答案相对下降
l1, m1 = dpo_loss(-8.0, -10.0, -15.0, -12.0)
print((l0, m0), (l1, m1))
