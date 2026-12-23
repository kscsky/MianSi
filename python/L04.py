# L04 MHA、MQA、GQA 对比与显存账本
# 为什么要从 MHA 演进到 MQA 和 GQA？

def kv_mib(layers, kv_heads, d_head, seq_len, bytes_per=2):
    total_bytes = 2 * layers * kv_heads * d_head * seq_len * bytes_per
    return round(total_bytes / (1024 ** 2), 1)

mha = kv_mib(32, 32, 128, 8192)
gqa = kv_mib(32, 8, 128, 8192)
mqa = kv_mib(32, 1, 128, 8192)
ratio = round(1 - gqa / mha, 2)
print(mha, gqa, mqa, ratio)
