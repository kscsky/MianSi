# P05 【ERP 问答】PostgreSQL + pgvector 向量索引（HNSW vs IVFFlat）选型与调优
# 你用 PostgreSQL 存 Embedding，为什么不单独上 Milvus/Qdrant？HNSW 和 IVFFlat 怎么选和调优？

# 教学示例：按场景约束对比 HNSW 与 IVFFlat 选型打分
def recommend(rows, incremental, mem_tight):
    if rows < 10_000:
        return 'EXACT_SCAN'
    if incremental and not mem_tight:
        return 'HNSW (m=16, ef_c=64, ef_s=64)'
    if mem_tight:
        lists = int((rows / 1000) ** 0.5 * 32)
        return f'IVFFlat (lists={lists}, probes=10)'
    return 'HNSW (m=16, ef_c=128, ef_s=80)'
c1 = recommend(80_000, True, False)
c2 = recommend(5_000_000, False, True)
c3 = recommend(3_000, True, False)
print(c1, c2, c3)
