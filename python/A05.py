# 索引召回 · 精确结果作基准
dist = {"A": .1, "B": .2, "C": .3}
exact = sorted(dist, key=dist.get)[:2]
ann = ["A", "C"]
hit = set(exact) & set(ann)
print(len(hit) / len(exact))
