# R06 TF-IDF 原理、局限与工程定位
# 都有大模型和向量了，面试为什么还要问 TF-IDF？它的局限是什么？

from math import log
docs = [
    ['退款', '订单', '的'],
    ['退款', '退款', '退款', '流程', '的'],
    ['发票', '报销', '的'],
]
N = len(docs)
def idf(term):
    df = sum(1 for d in docs if term in d)
    return round(log((N + 1) / (df + 1)) + 1, 3)
def tfidf(doc, term):
    tf = doc.count(term) / len(doc)
    return round(tf * idf(term), 3)
w_stop, w_key = idf('的'), idf('退款')
scores = [tfidf(d, '退款') for d in docs]
print(w_stop, w_key, scores)
