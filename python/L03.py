# L03 Multi-Head Attention 多头注意力
# 为什么要拆成多个头，直接用一个大维度头不行吗？

x = [1, 2, 3, 4, 5, 6, 7, 8]
num_heads = 4
d_head = len(x) // num_heads
heads = [x[i*d_head:(i+1)*d_head] for i in range(num_heads)]
# 模拟每个头独立缩放处理
proc = [[v * (idx + 1) for v in h] for idx, h in enumerate(heads)]
merged = [v for h in proc for v in h]
params_mha = 4 * len(x) * len(x)
print(d_head, merged, params_mha)
