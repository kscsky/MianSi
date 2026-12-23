# 组合链 · 纯 Python 接口示意
def prompt(x):
    return "摘要：" + x.strip()
def fake_llm(msg):
    return {"text": msg + "改至周二"}
def parse(obj):
    return obj["text"].split("：")[-1]
x = " 会议 "
for step in [prompt, fake_llm, parse]:
    x = step(x)
print(x)
