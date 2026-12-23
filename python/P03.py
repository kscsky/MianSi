# P03 【ERP 问答】为什么口语+错误码必须做混合检索？
# ERP 咨询里，用户经常既说大白话又贴错误码，为什么单用向量检索不行，必须做混合检索？

# 教学示例：错误码查询下 RRF 融合补救纯向量错配
vec_rank = ['ERR_2042', 'ERR_2043', 'ERR_2041']
bm25_rank = ['ERR_2041', 'ERR_9900']
def rrf(rankings, k=60):
    scores = {}
    for r in rankings:
        for idx, doc_id in enumerate(r, 1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + idx)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)
merged = rrf([vec_rank, bm25_rank])
top1 = merged[0][0]
print(top1, [(d, round(s, 5)) for d, s in merged])
