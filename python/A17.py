# KV Cache · 单序列显存估算
layers, heads, width = 32, 8, 128
bytes_each = 2
token = 2 * layers * heads * width * bytes_each
seq = token * 4096 / 1024**2
print(seq * 8 / 1024)
