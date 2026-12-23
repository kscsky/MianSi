# 稳定性评测 · 假设各次独立
p, k = .8, 3
failed = (1-p)**k
once = 1-failed
every = p**k
print(round(every,3))
