# 重排前后 · 模拟交叉编码器分数
docs = ["A", "B", "C", "D"]
score = dict(A=.2, B=.6, C=.5, D=.9)
rank = sorted(docs, key=score.get,
              reverse=True)
print("D" in rank[:3])
