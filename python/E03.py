# E03 模型量化与推理引擎优化
# INT8、FP8、AWQ、GPTQ 怎么选？vLLM、SGLang、TensorRT-LLM 有什么区别？

def vram_gb(params_b, bits, kv_overhead=1.2):
    raw = params_b * (bits / 8)
    return round(raw * kv_overhead, 2)
fp16 = vram_gb(70, 16)
fp8 = vram_gb(70, 8)
awq4 = vram_gb(70, 4)
cards_fp16 = -(-int(fp16) // 80)
cards_awq4 = -(-int(awq4) // 80)
saved_pct = round((1 - awq4 / fp16) * 100, 1)
print(fp16, fp8, awq4, saved_pct)
