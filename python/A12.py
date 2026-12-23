# 阈值实验 · 分数和人工标签
scores = [.99,.97,.94,.91,.86,.83,.76,.64,.53,.42]
wrong = {5,7,9}
auto = [i for i,s in enumerate(scores)
        if s >= .8]
correct = set(auto) - wrong
print(len(correct) / len(auto))
