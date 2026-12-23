# 温度与核采样 · 概率已经降序
p = [.6, .3, .1]
temp = .5
raw = [x**(1/temp) for x in p]
q = [x/sum(raw) for x in raw]
keep = []
for x in q:
    keep.append(x)
    if sum(keep) >= .8: break
print([round(x/sum(keep),2) for x in keep])
