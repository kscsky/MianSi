# 有限循环 · 重复动作检测
actions = ["logs", "code", "code"]
seen = set()
limit = 3
for action in actions[:limit]:
    if action in seen: break
    seen.add(action)
print(len(seen))
