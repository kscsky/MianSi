# 倒数排名融合 · RRF
lex = ["A", "C", "B"]
vec = ["B", "A", "D"]
scores = {}
for lane in (lex, vec):
    for i, doc in enumerate(lane, 1):
        old = scores.get(doc, 0)
        scores[doc] = old + 1 / (60 + i)
rank = sorted(scores, key=scores.get,
              reverse=True)
print(rank[:2])
