# E13 模型服务全链路压测与容量估算
# 上线一个日活百万的 Agent 服务，怎么估算需要多少张 GPU 卡，怎么做全链路压测？

from math import ceil
peak_qps = 20
avg_in_tok, avg_out_tok = 800, 400
avg_lat_s = 6.0
concurrency = peak_qps * avg_lat_s
tok_per_sec = peak_qps * (avg_in_tok + avg_out_tok)
gpu_tps = 3000
min_gpus = ceil(tok_per_sec / gpu_tps)
safe_gpus = max(2, ceil(min_gpus * 1.3))
print(concurrency, tok_per_sec, min_gpus, safe_gpus)
