# E02 vLLM、PagedAttention 与 Continuous Batching
# vLLM 为什么比原生 HuggingFace Transformers 推理吞吐高出几倍到十几倍？

block_size = 4
def alloc_blocks(num_tokens, pool):
    need = (num_tokens + block_size - 1) // block_size
    used = [pool.pop(0) for _ in range(need)]
    waste = need * block_size - num_tokens
    return used, waste
free_pool = list(range(10))
tbl_a, waste_a = alloc_blocks(9, free_pool)
tbl_b, waste_b = alloc_blocks(6, free_pool)
# 共享前缀块（Copy-on-Write 仅在分叉写时复制）
shared_prefix = [tbl_a[0]]
total_used = len(tbl_a) + len(tbl_b)
print(tbl_a, tbl_b, waste_a, waste_b)
