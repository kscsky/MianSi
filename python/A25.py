# 余弦相似度 · 长度影响
from math import hypot
q, a, b = (1,0), (1,0), (10,1)
def dot(x,y):
    return sum(i*j for i,j in zip(x,y))
def cos(x,y):
    return dot(x,y)/(hypot(*x)*hypot(*y))
print(cos(q,a) > cos(q,b))
