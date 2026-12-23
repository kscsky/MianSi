# 动态路由 · 用规则模拟模型的提议
goal = {"city": "杭州", "direct": False}
def choose(g):
    if not g["city"]: return "ask"
    if not g["direct"]: return "transfer"
    return "show"
tools = {"transfer": "上海换乘"}
plan = tools.get(choose(goal))
confirmed = False
print(plan if confirmed else "待确认")
