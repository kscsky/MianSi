# 压缩校验 · 检查关键约束
required = {"不选周五","预算500"}
summary = {"周五发货","预算500"}
missing = required - summary
decision = "回查原文" if missing else "继续"
print(decision)
