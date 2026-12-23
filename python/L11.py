# L11 Tokenizer、BPE 与 Token 成本
# 大模型为什么数不清 strawberry 里有几个 r？中文 Token 为什么更贵？

tokens = list("abababc")
def count_pairs(ts):
    c = {}
    for a, b in zip(ts, ts[1:]):
        c[(a, b)] = c.get((a, b), 0) + 1
    return c
pairs = count_pairs(tokens)
best = max(pairs, key=pairs.get)
# 合并最高频字节对
merged, i = [], 0
while i < len(tokens):
    if i + 1 < len(tokens) and (tokens[i], tokens[i+1]) == best:
        merged.append(tokens[i] + tokens[i+1]); i += 2
    else:
        merged.append(tokens[i]); i += 1
print(best, merged)
