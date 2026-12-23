# R08 混合检索与 RRF 倒数排名融合
# Dense 向量分和 BM25 分数量纲完全不同，怎么融合？为什么大家偏爱 RRF？

def rrf_fuse(rankings, weights=None, k=60):
    weights = weights or [1.0] * len(rankings)
    scores = {}
    for rank_list, w in zip(rankings, weights):
        for rank, doc_id in enumerate(rank_list, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + w / (k + rank)
    return sorted(((d, round(s, 5)) for d, s in scores.items()), key=lambda x: -x[1])

dense_rank = ['D1', 'D2', 'D3', 'D4']
bm25_rank  = ['D3', 'D5', 'D1', 'D6']
fused = rrf_fuse([dense_rank, bm25_rank], k=60)
weighted = rrf_fuse([dense_rank, bm25_rank], weights=[0.7, 0.3], k=60)
print(fused[:3], weighted[:3])
