# 依赖调度 · 拓扑执行
deps = {"车次":set(), "酒店":set(),
        "预算":{"车次","酒店"}}
done = set()
def ready():
    return sorted(k for k,v in deps.items()
                  if v <= done and k not in done)
done.update(ready())
done.update(ready())
print(len(done) == len(deps))
