# 并行协作 · 关键路径估算
work = [4, 6, 3]
serial = sum(work)
dispatch, merge = 2, 3
parallel = dispatch + max(work) + merge
print(serial - parallel)
