# M06 多 Agent 死循环、广播风暴与预算治理
# 线上两个 Agent 互相礼貌致谢、或群聊广播把 API 账单打爆了，怎么从架构上彻底治住？

class Governor:
    def __init__(self, max_hops=6, max_cost=0.50):
        self.hops, self.cost = 0, 0.0
        self.max_hops, self.max_cost = max_hops, max_cost
        self.seen = {}
    def check_and_charge(self, agent, sig, step_cost):
        if self.hops >= self.max_hops: return 'TRIP_HOPS'
        if self.cost + step_cost > self.max_cost: return 'TRIP_BUDGET'
        key = (agent, sig)
        self.seen[key] = self.seen.get(key, 0) + 1
        if self.seen[key] >= 2: return 'TRIP_LOOP'
        self.hops += 1; self.cost = round(self.cost + step_cost, 3)
        return 'ALLOW'
gov = Governor(max_hops=4, max_cost=0.20)
r1 = gov.check_and_charge('A', 'search:err', 0.06)
r2 = gov.check_and_charge('A', 'search:err', 0.06)
r3 = gov.check_and_charge('B', 'fix:1', 0.25)
print(r1, r2, r3, gov.cost)
