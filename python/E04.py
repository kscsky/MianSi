# E04 多模型路由与成本分层
# 怎么设计多模型路由（Model Router），在不降体验的前提下把 Token 成本砍掉一半以上？

MODELS = {
    "mini": (0.15, 0.3),   # (每千token成本, 难度上限)
    "mid": (0.8, 0.7),
    "pro": (4.0, 1.0),
}
def route(score, budget_tier="normal"):
    if budget_tier == "strict" and score < 0.85:
        return "mini"
    for name, (_, cap) in MODELS.items():
        if score <= cap:
            return name
    return "pro"
reqs = [0.18, 0.25, 0.55, 0.82, 0.91]
chosen = [route(s) for s in reqs]
routed_cost = round(sum(MODELS[m][0] for m in chosen), 2)
all_pro = round(len(reqs) * MODELS["pro"][0], 2)
print(chosen, routed_cost, all_pro)
