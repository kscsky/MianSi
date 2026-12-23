# 评测 · 同一批候选的三种分母
gold = {"A","B","C"}
top = ["A","D","C","F","G"]
hits = len(gold.intersection(top))
hit = int(hits > 0)
recall = hits / len(gold)
print(hits / len(top))
