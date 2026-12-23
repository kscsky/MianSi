# R13 MRR、NDCG 与 RAGAS 自动化评测
# 如何科学定位一个 RAG 问答差，到底是“没召回”还是“模型没答好”？

from math import log2
def mrr(rank_lists):
    rr = [1.0 / (r.index(1) + 1) if 1 in r else 0.0 for r in rank_lists]
    return round(sum(rr) / len(rr), 3)
def dcg(rels):
    return sum((2**r - 1) / log2(i + 2) for i, r in enumerate(rels))
def ndcg(rels):
    ideal = sorted(rels, reverse=True)
    return round(dcg(rels) / dcg(ideal), 3) if dcg(ideal) > 0 else 0.0
def faithfulness(supported_claims, total_claims):
    return round(supported_claims / total_claims, 3)

m = mrr([[0, 1, 0], [1, 0, 0], [0, 0, 1]])
n_good, n_bad = ndcg([3, 2, 1, 0]), ndcg([0, 1, 2, 3])
f = faithfulness(4, 5)
print(m, n_good, n_bad, f)
