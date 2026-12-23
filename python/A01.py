# 条件路由 · 纯函数模拟
state = {"hits": 0, "allowed": True}
def route(s):
    if not s["allowed"]: return "human"
    if s["hits"]: return "reply"
    return "logs"
state["hits"] = 2
state["allowed"] = False
print(route(state))
