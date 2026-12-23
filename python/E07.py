# E07 Redis 语义缓存与精确缓存分层
# 如何用 Redis 做精确缓存和语义缓存分层？语义缓存有哪些误命中风险？

from math import sqrt
exact_cache = {"退货流程是什么": "7天无理由退货"}
vec_cache = [("退款多久到账", [0.9, 0.1], "1-3个工作日")]
def cosine(a, b):
    na = sqrt(sum(x*x for x in a))
    nb = sqrt(sum(y*y for y in b))
    return round(sum(x*y for x, y in zip(a, b)) / (na * nb), 3)
def query_cache(text, emb, th=0.92):
    if text in exact_cache:
        return "L1_EXACT", exact_cache[text]
    for q, v, ans in vec_cache:
        if cosine(emb, v) >= th:
            return "L2_SEMANTIC", ans
    return "MISS_LLM", None
r1 = query_cache("退货流程是什么", [0.0, 1.0])
r2 = query_cache("多久能收到退款", [0.95, 0.05])
r3 = query_cache("今天天气如何", [0.1, 0.9])
print(r1, r2, r3)
