# 结构化输出 · 解析和授权
import json
raw = '{"label":"repair","device":"M2"}'
obj = json.loads(raw)
labels = {"repair","ask","unknown"}
valid = obj.get("label") in labels
owned = {"M1", "M3"}
ok = valid and obj.get("device") in owned
print(ok)
