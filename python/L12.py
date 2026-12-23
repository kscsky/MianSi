# L12 SFT 监督微调与数据配比
# 预训练完了为什么还要做 SFT？SFT 数据怎么洗、loss 怎么算？

tokens = ["<sys>", "<user>", "hi", "<asst>", "hello", "!"]
resp_start = tokens.index("<asst>") + 1
labels = [-100] * resp_start + tokens[resp_start:]
supervised = [t for t in labels if t != -100]
ratio = round(len(supervised) / len(tokens), 2)
print(labels, supervised, ratio)
