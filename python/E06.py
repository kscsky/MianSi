# E06 降级策略、主备切换与容灾演练
# 大模型主服务挂了怎么办？怎么设计多层降级、主备切换与日常容灾演练？

def call_provider(name):
    if name == "primary":
        raise TimeoutError("primary 504")
    if name == "backup":
        return {"ok": True, "source": "backup"}
    return {"ok": True, "source": "rule_fallback"}
def invoke_with_fallback(chain):
    errors = []
    for node in chain:
        try:
            return call_provider(node), errors
        except Exception as e:
            errors.append(f"{node}:{type(e).__name__}")
    return {"ok": False}, errors
res, errs = invoke_with_fallback(["primary", "backup", "cache"])
degrade_level = "L1_BACKUP" if res["source"] == "backup" else "L2_RULE"
print(res, errs, degrade_level)
