# L10 Prompt 与结构化输出
# 模型吐出了合法 JSON，业务系统就能直接执行吗？

import json
raw = '{"action":"repair","device":"M2","days":3}'
ALLOWED_ACTIONS = {"query", "repair"}
USER_DEVICES = {"M1"}
data = json.loads(raw)
schema_ok = data.get("action") in ALLOWED_ACTIONS and isinstance(data.get("days"), int)
perm_ok = data.get("device") in USER_DEVICES
decision = "EXECUTE" if (schema_ok and perm_ok) else "REJECT"
print(schema_ok, perm_ok, decision)
