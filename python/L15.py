# L15 大模型幻觉原因与系统治理
# 大模型为什么会产生一本正经的幻觉？工程上怎么系统解决？

docs = {"D1": "退款需在7天内提交", "D2": "运费由平台承担"}
claims = [
    {"text": "7天内可退款", "cite": "D1", "num": "7天"},
    {"text": "支持30天无理由", "cite": "D9", "num": "30天"},
]
verified, blocked = [], []
for c in claims:
    src = docs.get(c["cite"])
    if src and c["num"] in src:
        verified.append(c["text"])
    else:
        blocked.append(c["text"])
print(verified, blocked)
