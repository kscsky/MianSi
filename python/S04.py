# S04 如何设计多 Agent 协作平台
# 如何设计一个支持多 Agent 分工协作、可观测、防死循环的编排平台？

handoffs = [
    {'from': 'planner', 'to': 'coder', 'tokens': 800, 'ok': True},
    {'from': 'coder', 'to': 'reviewer', 'tokens': 1500, 'ok': True},
    {'from': 'reviewer', 'to': 'coder', 'tokens': 900, 'ok': False},
    {'from': 'coder', 'to': 'reviewer', 'tokens': 1400, 'ok': True},
]
def simulate(events, max_hops=3, budget=4000):
    used, hops = 0, 0
    for e in events:
        if hops + 1 > max_hops:
            return {'stop': 'MAX_HOPS', 'hops': hops, 'used': used}
        if used + e['tokens'] > budget:
            return {'stop': 'BUDGET_EXCEEDED', 'hops': hops, 'used': used}
        hops += 1
        used += e['tokens']
    return {'stop': 'DONE', 'hops': hops, 'used': used}
res = simulate(handoffs)
print(res)
