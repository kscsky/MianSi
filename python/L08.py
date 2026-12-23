# L08 Prefill 与 Decode 两阶段特征
# 为什么推理优化要区分 Prefill 和 Decode？什么是 PD 分离？

params_b = 8          # 8B 模型，FP16 约 16 GB
weight_gb = params_b * 2
bw_gbps = 2000        # 显存带宽 2 TB/s
# Decode 单请求理论最短每字延迟（只算读权重）
min_tpot_ms = round(weight_gb / bw_gbps * 1000, 1)
# 提高 batch_size 到 32，读一次权重服务 32 人
batch = 32
arith_intensity = batch  # FLOPs/byte 近似按 batch 线性上升
print(weight_gb, min_tpot_ms, arith_intensity)
