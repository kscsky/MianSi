# E05 熔断、限流与负载均衡
# LLM 网关如何做熔断、限流与负载均衡，避免上游抖动拖垮整个 Agent 平台？

class Breaker:
    def __init__(self, limit=2):
        self.state, self.fails, self.limit = "CLOSED", 0, limit
    def record(self, ok):
        if ok:
            self.fails, self.state = 0, "CLOSED"
        else:
            self.fails += 1
            if self.fails >= self.limit:
                self.state = "OPEN"
cb = Breaker(limit=2)
cb.record(False)
s1 = cb.state
cb.record(False)
s2 = cb.state
cb.record(True)
print(s1, s2, cb.state)
