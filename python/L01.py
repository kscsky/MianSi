# L01 Transformer 完整结构
# Transformer 由哪些核心模块组成，数据流是怎么走的？

def rms_norm(x, eps=1e-6):
    ms = sum(v * v for v in x) / len(x)
    scale = (ms + eps) ** -0.5
    return [round(v * scale, 3) for v in x]

x = [2.0, 4.0, 4.0, 2.0]
nx = rms_norm(x)
attn_out = [0.2, -0.1, 0.3, -0.2]
h = [round(a + b, 3) for a, b in zip(x, attn_out)]
ffn_out = [0.1 * v for v in rms_norm(h)]
y = [round(a + b, 3) for a, b in zip(h, ffn_out)]
print(y)
