# L13 LoRA 与 QLoRA 参数高效微调
# 显存装不下全量微调，LoRA 和 QLoRA 为什么能省 90% 显存？

d = 4096
r = 8
full_params = d * d
lora_params = d * r + r * d
ratio_pct = round(lora_params / full_params * 100, 3)
# QLoRA 4-bit vs FP16 冻结底座显存(单矩阵 MiB)
fp16_mb = round(full_params * 2 / (1024 ** 2), 1)
nf4_mb = round(full_params * 0.5 / (1024 ** 2), 1)
print(full_params, lora_params, ratio_pct, fp16_mb, nf4_mb)
