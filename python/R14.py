# R14 百万级知识库架构与水平扩容
# 知识库从 10 万条涨到 1 亿条 Chunk，架构怎么平滑扩容保证高并发低延迟？

def est_ram_gb(num_vecs, dim=1024, b_dim=1, overhead=1.35):
    return round((num_vecs * dim * b_dim) / (1024 ** 3) * overhead, 1)
def estimate_cluster(num_vecs, dim=1024, b_dim=1, shard_gb=32, qps=200, s_qps=80):
    total_gb = est_ram_gb(num_vecs, dim, b_dim)
    shards = max(1, int((total_gb + shard_gb - 1) // shard_gb))
    replicas = max(1, int((qps + s_qps - 1) // s_qps))
    return {'ram_gb': total_gb, 'shards': shards, 'replicas': replicas, 'nodes': shards * replicas}

fp32 = estimate_cluster(50_000_000, dim=1024, b_dim=4)
int8 = estimate_cluster(50_000_000, dim=1024, b_dim=1)
print(fp32, int8)
