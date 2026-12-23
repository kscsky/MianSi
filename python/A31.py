# 重复投递 · 进程内去重演示
deliveries = ["t1","t1","t2"]
done = set()
runs = 0
for task in deliveries:
    if task in done: continue
    runs += 1
    done.add(task)
print(runs)
