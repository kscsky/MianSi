# R07 BM25 原理与计算公式
# 手写 BM25 公式，解释参数 k1 和 b 的物理意义及工程调参方向？

from math import log
def bm25_tf(f, dl, avgdl, k1=1.2, b=0.75):
    norm = 1 - b + b * (dl / avgdl)
    return round((f * (k1 + 1)) / (f + k1 * norm), 3)
def bm25_idf(N, df):
    return round(log(1 + (N - df + 0.5) / (df + 0.5)), 3)
# 观察 TF 饱和：1 -> 3 -> 20 次
sat = [bm25_tf(f, dl=100, avgdl=100) for f in (1, 3, 20)]
# 观察长度惩罚：同出现 2 次，短文 vs 长文
len_cmp = (bm25_tf(2, dl=40, avgdl=100), bm25_tf(2, dl=400, avgdl=100))
idf_rare = bm25_idf(N=1000, df=5)
print(sat, len_cmp, idf_rare)
