# R10 Rerank 交叉编码器重排与延迟预算
# 为什么初召已经用了 Embedding，还要再加一层 Cross-Encoder Rerank？延迟怎么控？

def estimate_rerank_ms(k, avg_tokens=300, base_ms=15, ms_per_doc_100tok=0.8):
    return round(base_ms + k * (avg_tokens / 100) * ms_per_doc_100tok, 1)
def select_with_threshold(scored_docs, top_n=3, min_score=0.35):
    kept = [d for d in scored_docs if d[1] >= min_score]
    return sorted(kept, key=lambda x: -x[1])[:top_n]

t_200 = estimate_rerank_ms(200, 400)
t_30 = estimate_rerank_ms(30, 300)
raw = [('docA', 0.91), ('docB', 0.12), ('docC', 0.78), ('docD', 0.65)]
final = select_with_threshold(raw, top_n=3, min_score=0.35)
print(t_200, t_30, final)
