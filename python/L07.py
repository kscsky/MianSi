# L07 KV Cache 与 Prefix Caching
# 为什么首字慢，后面吐字快？System Prompt 还能重复缓存吗？

prompt = 100
gen = 20
# 无缓存：每吐 1 个新字都要重算整个历史长度
no_cache = sum(prompt + t for t in range(gen))
# 有 KV Cache：Prefill 算一次 prompt，Decode 每次只算 1
with_cache = prompt + gen
# Prefix Cache 命中 80 token 公共前缀
prefix_cache = (prompt - 80) + gen
speedup = round(no_cache / with_cache, 1)
print(no_cache, with_cache, prefix_cache, speedup)
